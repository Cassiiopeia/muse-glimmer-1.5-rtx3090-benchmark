// The user speaks while the agent works. Without this the model keeps calling tools and never answers:
// a tool call is refused until the model has written something back to the user.
import type { Api } from "./types";

const MAX_REFUSALS = 2; // for one message of the user, so a stubborn model is not stuck forever
const key = (text: string) => text.replace(/<paseo-message[\s\S]*$/, "").replace(/\s+/g, " ").trim().slice(0, 200);

export function answerFirst(pi: Api) {
	let queued: string[] = []; // said by the user, not yet seen by the model
	let owed: string[] = []; // seen by the model, no written answer yet
	let refusals = 0;
	let spoke = false; // the current assistant message has text

	pi.on("input", async (event: any) => {
		if (event.source === "extension" || !key(event.text) || event.text.startsWith("/")) return;
		queued.push(key(event.text));
	});
	pi.on("message_start", async (event: any) => {
		if (event.message.role === "assistant") spoke = false;
		if (event.message.role !== "user") return;
		const content = event.message.content;
		const text = key(typeof content === "string" ? content : content.map((c: any) => (c.type === "text" ? c.text : "")).join(" "));
		const at = queued.indexOf(text);
		if (at < 0) return;
		queued.splice(at, 1);
		owed.push(text);
		refusals = 0;
	});
	pi.on("message_update", async (event: any) => {
		const update = event.assistantMessageEvent as { type: string; delta?: string };
		if (update.type === "text_delta" && update.delta?.trim()) spoke = true;
	});
	pi.on("message_end", async (event: any) => {
		if (event.message.role === "assistant" && spoke) owed = [];
	});
	pi.on("tool_call", async (event: any) => {
		// A refused edit is easily taken for a done one (seen 2027-01-02: "fixed", then built the old file), so edits always run
		if (!owed.length || spoke || refusals >= MAX_REFUSALS || ["edit", "write"].includes(event.toolName)) return;
		refusals++;
		return { block: true, reason: `The user said something and you have not answered in writing yet: "${owed.join(" / ").slice(-300)}"\nThis tool did NOT run. First write one or two lines of answer in the user's language, then call this same tool again in the same reply.` };
	});
	pi.on("session_start", async () => {
		queued = [];
		owed = [];
	});
}
