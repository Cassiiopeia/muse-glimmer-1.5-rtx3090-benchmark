// A real /goal: keeps the agent working until it proves the goal is done. For pi, which has none; omp brings its own.
// A project may put its own finish check at tools/goal_check.py (prints OK, or what is left).
import { execFile } from "node:child_process";
import { existsSync } from "node:fs";
import { join } from "node:path";
import { jobs } from "./background";
import type { Api, Ctx, Options } from "./types";

const MAX_TURNS = 300; // automatic continuations for one goal
const MAX_IDLE = 3; // continuations in a row without any tool call
const MAX_ERRORS = 6; // failed answers in a row
const MAX_NUDGES = 2; // without a goal: answers that broke off

type State = { text: string; status: "on" | "wait" | "done" | "off"; turns: number };

export function goal(pi: Api, { Type }: Options) {
	let now: State | undefined;
	let tools = 0;
	let idle = 0;
	let errors = 0;
	let nudges = 0;
	let sentBack = 0; // goal_done calls refused because something was not checked
	let timer: ReturnType<typeof setTimeout> | undefined;

	const save = (ctx: Ctx) => {
		if (now) pi.appendEntry("goal", { ...now });
		show(ctx);
	};
	const show = (ctx: Ctx) => {
		const mark = { on: "진행 중", wait: "답 기다림", done: "끝남", off: "꺼짐" };
		ctx.ui.setStatus("goal", now ? `골 ${mark[now.status]} (${now.turns}) ${now.text.slice(0, 40)}` : undefined);
	};
	const later = (ctx: Ctx, ms: number, text: string) => {
		clearTimeout(timer);
		timer = setTimeout(() => {
			if (ctx.isIdle() && !ctx.hasPendingMessages()) pi.sendUserMessage(text);
		}, ms);
	};

	pi.on("session_start", async (_event, ctx) => {
		now = undefined;
		for (const entry of ctx.sessionManager.getBranch() as any[]) if (entry.type === "custom" && entry.customType === "goal") now = { ...entry.data };
		show(ctx);
	});
	pi.on("session_shutdown", async () => clearTimeout(timer));

	pi.registerCommand("goal", {
		description: "끝날 때까지 계속 일하게 한다. /goal <할 일>, /goal (상태), /goal stop, /goal resume",
		handler: async (args, ctx) => {
			const text = args.trim();
			if (!text || text === "show") {
				ctx.ui.notify(now ? `골: ${now.text}\n상태: ${now.status}, 저절로 이어 간 횟수: ${now.turns}` : "골이 없어요. /goal <할 일>", "info");
				return;
			}
			if (["stop", "off", "clear", "drop"].includes(text)) {
				clearTimeout(timer);
				if (now) now.status = "off";
				save(ctx);
				ctx.ui.notify("골을 껐어요", "info");
				return;
			}
			idle = errors = sentBack = 0;
			if (text === "resume") {
				if (!now) return ctx.ui.notify("이어 갈 골이 없어요", "warning");
				now.status = "on";
			} else now = { text: text.replace(/^set\s+/, ""), status: "on", turns: 0 };
			save(ctx);
			pi.sendUserMessage(
				`골: ${now.text}\n\n이 골이 끝날 때까지 스스로 계속한다. 먼저 한두 줄로 무엇을 할지 말하고 바로 시작해라. 정말 끝났으면 goal_done 을 부르고, 사용자만 정할 수 있는 것에 막혔을 때만 goal_wait 를 부른다.`,
				ctx.isIdle() ? undefined : { deliverAs: "steer" },
			);
		},
	});

	pi.registerTool({
		name: "goal_done",
		label: "Goal done",
		description: "Call only when the whole /goal is finished and you checked it by running it. Give the evidence.",
		parameters: Type.Object({
			evidence: Type.String({ description: "Commands you ran and what they printed, one line per finished item" }),
			not_checked: Type.Optional(Type.String({ description: "Anything you did not check. Leave out if nothing" })),
		}),
		async execute(_id, params, signal, _onUpdate, ctx) {
			const reply = (text: string) => ({ content: [{ type: "text" as const, text }], details: {} });
			if (!now || now.status === "off") return reply("켜진 골이 없다.");
			if (params.evidence.trim().length < 20) return reply("증거가 없다. 실제로 돌린 명령과 나온 결과를 적어 다시 불러라.");
			const open = params.not_checked?.trim() && !/^(없음|none|no)\.?$/i.test(params.not_checked.trim()) ? params.not_checked.trim() : "";
			// Once back to check it; if it still cannot be checked here, it is finished with that written down
			if (open && !sentBack++) return reply(`아직 끝이 아니다. 확인하지 않은 것부터 확인해라: ${open}\n여기서 확인할 수 없는 것이면 억지로 기다리지 말고, 이슈에 "미확인: 까닭" 을 적은 뒤 goal_done 을 다시 불러라.`);
			const check = join(ctx.cwd, "tools", "goal_check.py");
			if (/task|이슈|리뷰|전부|모두|issue|review/i.test(now.text) && existsSync(check)) {
				const out = await new Promise<string>((done) =>
					execFile("python", ["-X", "utf8", check], { cwd: ctx.cwd, timeout: 60_000, signal }, (error, stdout, stderr) => done(error && !stdout ? `확인을 못 돌림: ${stderr || error.message}` : stdout)),
				);
				if (!/^OK/m.test(out)) return reply(`아직 끝이 아니다. goal_check 에 남은 것이 있다. 맨 위부터 계속해라.\n${out.slice(0, 1500)}`);
			}
			now.status = "done";
			save(ctx);
			ctx.ui.notify("골이 끝났어요", "info");
			return reply(`골을 끝냈다. 사용자에게 된 것과 증거를 짧게 말해라.${open ? ` 미확인도 꼭 말해라: ${open}` : ""}`);
		},
	});

	pi.registerTool({
		name: "goal_wait",
		label: "Goal waits for the user",
		description: "Call only when a decision or action that only the user can give blocks everything that is left.",
		parameters: Type.Object({ question: Type.String({ description: "The one thing you need from the user" }) }),
		async execute(_id, params, _signal, _onUpdate, ctx) {
			if (now?.status === "on") {
				now.status = "wait";
				save(ctx);
			}
			return { content: [{ type: "text", text: `사용자에게 이것만 물어라: ${params.question}` }], details: {} };
		},
	});

	// A real message from the user wakes a waiting goal and stops a planned continuation.
	pi.on("input", async (event, ctx) => {
		if (event.source === "extension") return;
		clearTimeout(timer);
		idle = errors = nudges = 0;
		if (now?.status === "wait") {
			now.status = "on";
			save(ctx);
		}
	});
	pi.on("tool_execution_start", async () => {
		tools++;
	});

	pi.on(pi.settled, async (event, ctx) => {
		const used = tools;
		tools = 0;
		if ((event as any).aborted) return; // the user or another guard stopped it; the next run continues the goal
		const last = (ctx.sessionManager.getBranch() as any[]).filter((e) => e.type === "message" && e.message.role === "assistant").pop()?.message;
		const spoke = last?.content?.some((c: any) => c.type === "text" && c.text.trim());
		const failed = last?.stopReason === "error";
		const broken = failed || last?.stopReason === "length" || !spoke;

		if (now?.status !== "on") {
			if (!broken || nudges >= MAX_NUDGES) return;
			nudges++;
			later(ctx, failed ? 2000 * nudges : 50, "답이 도중에 끊겼다. 끊긴 곳부터 이어서 끝내고, 된 것과 안 된 것을 글로 적어라.");
			return;
		}
		if (failed) {
			if (++errors > MAX_ERRORS) return pause(ctx, "답이 잇달아 실패해서 골을 멈췄어요. Muse가 켜져 있는지 보고 /goal resume");
			later(ctx, 2000 * errors, "방금 답이 오류로 끊겼다. 하던 일을 이어서 해라.");
			return;
		}
		errors = 0;
		if (jobs.size) return; // its end wakes the agent
		idle = used ? 0 : idle + 1;
		if (idle >= MAX_IDLE) return pause(ctx, "일은 안 하고 말만 세 번 이어져서 골을 멈췄어요. /goal resume 로 이어 가요");
		if (now.turns >= MAX_TURNS) return pause(ctx, `${MAX_TURNS}번 이어 갔는데 안 끝나서 멈췄어요. /goal resume`);
		now.turns++;
		save(ctx);
		later(ctx, 50, `골이 아직 안 끝났다: ${now.text}\n남은 것 하나를 골라 지금 도구로 계속해라. 설명만 하고 끝내지 마라. 모두 끝났고 직접 확인했으면 goal_done 을 불러라.`);
	});

	function pause(ctx: Ctx, why: string) {
		if (now) now.status = "wait";
		save(ctx);
		ctx.ui.notify(why, "warning");
	}
}
