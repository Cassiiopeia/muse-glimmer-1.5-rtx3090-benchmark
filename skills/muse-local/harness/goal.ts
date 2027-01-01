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
		const mark = { on: "running", wait: "waiting for you", done: "done", off: "off" };
		ctx.ui.setStatus("goal", now ? `Goal ${mark[now.status]} (${now.turns}) ${now.text.slice(0, 40)}` : undefined);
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
		description: "Keep working until it is done. /goal <job>, /goal (status), /goal stop, /goal resume",
		handler: async (args, ctx) => {
			const text = args.trim();
			if (!text || text === "show") {
				ctx.ui.notify(now ? `Goal: ${now.text}\nStatus: ${now.status}, continued by itself: ${now.turns} times` : "No goal yet. /goal <job>", "info");
				return;
			}
			if (["stop", "off", "clear", "drop"].includes(text)) {
				clearTimeout(timer);
				if (now) now.status = "off";
				save(ctx);
				ctx.ui.notify("Goal turned off", "info");
				return;
			}
			idle = errors = sentBack = 0;
			if (text === "resume") {
				if (!now) return ctx.ui.notify("No goal to resume", "warning");
				now.status = "on";
			} else now = { text: text.replace(/^set\s+/, ""), status: "on", turns: 0 };
			save(ctx);
			pi.sendUserMessage(
				`Goal: ${now.text}\n\nKeep going by yourself until this goal is finished. First say in one or two lines, in the user's language, what you will do, then start at once. Call goal_done when it is really finished, and goal_wait only when something that only the user can decide blocks you.`,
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
			if (!now || now.status === "off") return reply("No goal is on.");
			if (params.evidence.trim().length < 20) return reply("No evidence. Call it again with the commands you really ran and what they printed.");
			const open = params.not_checked?.trim() && !/^(none|no|nothing|n\/a)\.?$/i.test(params.not_checked.trim()) ? params.not_checked.trim() : "";
			// Once back to check it; if it still cannot be checked here, it is finished with that written down
			if (open && !sentBack++) return reply(`Not finished yet. First check what you have not checked: ${open}\nIf it cannot be checked here, do not wait for it: write "not checked: <reason>" in the issue or report and call goal_done again.`);
			const check = join(ctx.cwd, "tools", "goal_check.py");
			if (existsSync(check)) {
				const out = await new Promise<string>((done) =>
					execFile("python", ["-X", "utf8", check], { cwd: ctx.cwd, timeout: 60_000, signal }, (error, stdout, stderr) => done(error && !stdout ? `The check could not run: ${stderr || error.message}` : stdout)),
				);
				if (!/^OK/m.test(out)) return reply(`Not finished yet. goal_check still lists open items. Go on from the top one.\n${out.slice(0, 1500)}`);
			}
			now.status = "done";
			save(ctx);
			ctx.ui.notify("Goal finished", "info");
			return reply(`Goal finished. Tell the user shortly, in their language, what works and the evidence.${open ? ` Also say what was not checked: ${open}` : ""}`);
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
			return { content: [{ type: "text", text: `Ask the user only this, in their language: ${params.question}` }], details: {} };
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
			later(ctx, failed ? 2000 * nudges : 50, "Your answer broke off. Continue from there, finish it, and write what works and what does not.");
			return;
		}
		if (failed) {
			if (++errors > MAX_ERRORS) return pause(ctx, "Goal paused: several answers failed in a row. Check that the model server is up, then /goal resume");
			later(ctx, 2000 * errors, "Your last answer ended with an error. Go on with what you were doing.");
			return;
		}
		errors = 0;
		if (jobs.size) return; // its end wakes the agent
		idle = used ? 0 : idle + 1;
		if (idle >= MAX_IDLE) return pause(ctx, "Goal paused: three replies in a row without doing anything. /goal resume to go on");
		if (now.turns >= MAX_TURNS) return pause(ctx, `Goal paused: not finished after ${MAX_TURNS} continuations. /goal resume`);
		now.turns++;
		save(ctx);
		later(ctx, 50, `The goal is not finished yet: ${now.text}\nPick one thing that is left and go on with a tool now. Do not stop at an explanation. If everything is finished and you checked it yourself, call goal_done.`);
	});

	function pause(ctx: Ctx, why: string) {
		if (now) now.status = "wait";
		save(ctx);
		ctx.ui.notify(why, "warning");
	}
}
