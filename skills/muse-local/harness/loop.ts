// Cuts a model off when it writes the same passage again and again, then tells it to go on.
import type { Api } from "./types";

const PIECE = 300; // characters that must come back word for word
const WINDOW = 12000; // how far back to look
const TIMES = 4;
const MAX_RETRIES = 2;

export function isLooping(text: string): boolean {
	if (text.length < PIECE * TIMES) return false;
	const recent = text.slice(-WINDOW);
	const piece = recent.slice(-PIECE);
	let count = 0;
	for (let at = recent.indexOf(piece); at !== -1; at = recent.indexOf(piece, at + PIECE)) count++;
	return count >= TIMES;
}

export function loopGuard(pi: Api) {
	let text = "";
	let checked = 0;
	let cut = false;
	let retries = 0;

	pi.on("message_start", async () => {
		text = "";
		checked = 0;
	});

	pi.on("message_update", async (event: any, ctx: any) => {
		const update = event.assistantMessageEvent as { type: string; delta?: string };
		if (cut || (update.type !== "text_delta" && update.type !== "thinking_delta")) return;
		text += update.delta ?? "";
		if (text.length - checked < 500) return;
		checked = text.length;
		if (!isLooping(text)) return;
		cut = true;
		ctx.ui.notify("loop-guard: cut off, it kept repeating itself", "warning");
		ctx.abort();
	});

	pi.on("turn_end", async () => {
		if (!cut) retries = 0;
	});

	pi.on(pi.settled, async (_event: any, ctx: any) => {
		if (!cut) return;
		cut = false;
		if (retries >= MAX_RETRIES) {
			ctx.ui.notify("loop-guard: stopped, it still repeated itself after two retries", "warning");
			return;
		}
		retries++;
		pi.sendUserMessage(
			"You were cut off for repeating the same passage. End that analysis there. Write your conclusion so far in one line, mark what you could not check as not checked, and do the next step with a tool.",
		);
	});
}
