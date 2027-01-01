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
		ctx.ui.notify("loop-guard: 같은 말이 반복돼서 끊었습니다", "warning");
		ctx.abort();
	});

	pi.on("turn_end", async () => {
		if (!cut) retries = 0;
	});

	pi.on(pi.settled, async (_event: any, ctx: any) => {
		if (!cut) return;
		cut = false;
		if (retries >= MAX_RETRIES) {
			ctx.ui.notify("loop-guard: 두 번 다시 시켰는데도 반복해서 멈췄습니다", "warning");
			return;
		}
		retries++;
		pi.sendUserMessage(
			"같은 문장을 반복해서 자동으로 끊었다. 그 분석은 거기서 끝내라. 지금까지의 결론을 한 줄로 적고, 확인이 안 된 것은 '미확인'으로 두고 다음 할 일을 도구로 실행해라.",
		);
	});
}
