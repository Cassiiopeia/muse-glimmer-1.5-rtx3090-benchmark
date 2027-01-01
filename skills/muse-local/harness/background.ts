// Keeps shell commands from blocking the conversation: long ones go through the `background` tool, which wakes the
// agent when they end. Waiting on purpose is refused.
import { spawn } from "node:child_process";
import { createWriteStream, mkdirSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import type { Api, Options } from "./types";

const BASH_LIMIT = 60; // seconds a command may hold the conversation
const SLEEP_LIMIT = 15; // seconds
const USE_BACKGROUND = "the `background` tool. You are told when it ends, so do not wait or poll: do something else.";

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
		if (sleeps(event.input.command) > SLEEP_LIMIT) return { block: true, reason: `A command that waits longer than ${SLEEP_LIMIT} seconds blocks the conversation. To wait for something, use ${USE_BACKGROUND}` };
		event.input.timeout = Math.min(event.input.timeout || BASH_LIMIT, BASH_LIMIT);
	});
	pi.on("tool_result", async (event: any) => {
		const said = event.content.map((c: any) => (c.type === "text" ? c.text : "")).join("");
		if (event.toolName === "bash" && event.isError && /timed out/i.test(said)) return { content: [...event.content, { type: "text", text: `Cut off after ${BASH_LIMIT} seconds. For anything long, use ${USE_BACKGROUND}` }] };
	});

	// Jobs that end while the agent is busy become one message: ten separate ones cost ten turns (seen 2027-01-02)
	const ended: string[] = [];
	let unread = false;
	const tell = (ctx: any) => {
		if (unread || !ended.length) return;
		const text = `${ended.splice(0).join("\n\n")}\n\nLook at this result and go on with what you were doing.`;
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
					ended.push(`[background] ${params.name} ended: ${late ? "stopped at its time limit" : how}, ${Date.now() - began}ms. Log: ${log}\n${tail}`);
					tell(ctx);
				});
			};
			// "exit", not "close": a started program that keeps the pipe open must not hold this back
			child.on("exit", (code) => setTimeout(() => end(`exit ${code}`), 200));
			child.on("error", (error) => end(error.message));
			return { content: [{ type: "text", text: `${params.name} is running in the background. You are told when it ends. Log: ${log}. Do not wait: do something else. If nothing is left, write what you have done so far and end your turn.` }], details: {} };
		},
	});
	pi.on("session_shutdown", async () => {
		jobs.clear();
		ended.length = 0;
		unread = false;
	});
}
