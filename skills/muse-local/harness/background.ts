// Keeps shell commands from blocking the conversation: long ones go through the `background` tool, which wakes the
// agent when they end. Waiting on purpose is refused.
import { spawn } from "node:child_process";
import { createWriteStream, mkdirSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import type { Api, Options } from "./types";

const BASH_LIMIT = 60; // seconds a command may hold the conversation
const SLEEP_LIMIT = 15; // seconds
const USE_BACKGROUND = "background 도구로 돌려라. 끝나면 저절로 알려 주므로 기다리거나 다시 확인하지 말고 다른 일을 해라.";

/** Jobs still running; goal.ts waits for them instead of pushing on. */
export const jobs = new Map<number, string>();

/** Seconds a command sleeps on purpose; a loop counts as many rounds as it says. */
export function sleeps(command: string): number {
	let total = 0;
	for (const m of command.matchAll(/(?:^|[\s;&|(])(?:sleep|Start-Sleep(?:\s+-(?:s|Seconds))?|timeout \/t)\s+(\d+(?:\.\d+)?)|time\.sleep\((\d+(?:\.\d+)?)\)/gi)) total += Number(m[1] ?? m[2]);
	const rounds = Number(command.match(/seq\s+(?:1\s+)?(\d+)/)?.[1] ?? command.match(/range\((\d+)\)/)?.[1] ?? 1);
	if (total && /while\s+(true|True|:|1)\b|\buntil\b/.test(command)) return Number.POSITIVE_INFINITY;
	return total * Math.max(1, rounds);
}

export function background(pi: Api, { Type }: Options) {
	pi.on("tool_call", async (event: any) => {
		if (event.toolName !== "bash") return;
		if (sleeps(event.input.command) > SLEEP_LIMIT) return { block: true, reason: `${SLEEP_LIMIT}초 넘게 기다리는 명령은 대화를 멈추게 한다. 기다릴 일이 있으면 ${USE_BACKGROUND}` };
		event.input.timeout = Math.min(event.input.timeout || BASH_LIMIT, BASH_LIMIT);
	});
	pi.on("tool_result", async (event: any) => {
		const said = event.content.map((c: any) => (c.type === "text" ? c.text : "")).join("");
		if (event.toolName === "bash" && event.isError && /timed out/i.test(said)) return { content: [...event.content, { type: "text", text: `${BASH_LIMIT}초를 넘겨 끊었다. 오래 걸리는 것은 ${USE_BACKGROUND}` }] };
	});

	// Jobs that end while the agent is busy become one message: ten separate ones cost ten turns (seen 2027-01-02)
	const ended: string[] = [];
	let unread = false;
	const tell = (ctx: any) => {
		if (unread || !ended.length) return;
		const text = `${ended.splice(0).join("\n\n")}\n\n이 결과를 보고 하던 일을 이어서 해라.`;
		unread = true;
		try {
			pi.sendUserMessage(text, ctx.isIdle() ? undefined : { deliverAs: "followUp" });
		} catch {
			unread = false; // the session was replaced or closed
		}
	};
	pi.on("message_start", async (event: any, ctx: any) => {
		if (event.message.role !== "user" || !JSON.stringify(event.message.content).includes("[background]")) return;
		unread = false;
		tell(ctx);
	});

	let count = 0;
	pi.registerTool({
		name: "background",
		label: "Background",
		description: "Run a long shell command (build, test, server, download, waiting) without holding the conversation. You are told when it ends. Never poll it.",
		promptSnippet: "Run a long command and be told when it ends",
		parameters: Type.Object({
			command: Type.String({ description: "bash command" }),
			name: Type.String({ description: "Short name of the job" }),
			limit_ms: Type.Optional(Type.Number({ description: "Stop it after this many ms. Default 1800000" })),
		}),
		async execute(_id: string, params: any, _signal: any, _onUpdate: any, ctx: any) {
			const id = ++count;
			const dir = join(tmpdir(), "pi-background");
			mkdirSync(dir, { recursive: true });
			const log = join(dir, `${process.pid}-${id}.log`);
			const out = createWriteStream(log);
			const shell = process.platform === "win32" ? "C:\\Program Files\\Git\\bin\\bash.exe" : "bash";
			const child = spawn(shell, ["-c", params.command], { cwd: ctx.cwd, stdio: ["ignore", "pipe", "pipe"], windowsHide: true });
			child.stdout.pipe(out, { end: false });
			child.stderr.pipe(out, { end: false });
			const began = Date.now();
			jobs.set(id, params.name);
			let late = false;
			const timer = setTimeout(() => {
				late = true;
				if (process.platform === "win32") spawn("taskkill", ["/PID", String(child.pid), "/T", "/F"], { windowsHide: true });
				else child.kill();
			}, params.limit_ms ?? 1_800_000);
			let told = false;
			const end = (how: string) => {
				if (told) return;
				told = true;
				clearTimeout(timer);
				jobs.delete(id);
				out.end(() => {
					const tail = readFileSync(log, "utf8").trim().split(/\r?\n/).slice(-15).join("\n").slice(-1500);
					ended.push(`[background] ${params.name} 끝남: ${late ? "시간이 넘어 끊음" : how}, ${Date.now() - began}ms. 로그: ${log}\n${tail}`);
					tell(ctx);
				});
			};
			// "exit", not "close": a started program that keeps the pipe open must not hold this back
			child.on("exit", (code) => setTimeout(() => end(`exit ${code}`), 200));
			child.on("error", (error) => end(error.message));
			return { content: [{ type: "text", text: `${params.name} 을 뒤에서 돌리기 시작했다. 끝나면 알려 준다. 로그: ${log}. 기다리지 말고 다른 일을 해라. 할 일이 없으면 지금까지 한 것을 적고 차례를 끝내라.` }], details: {} };
		},
	});
	pi.on("session_shutdown", async () => {
		jobs.clear();
		ended.length = 0;
		unread = false;
	});
}
