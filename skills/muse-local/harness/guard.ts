// Refuses what no project wants: a capture of the whole desktop shows other windows and private things.
import type { Api } from "./types";

const DESKTOP = /ImageGrab\.grab\(\s*\)|CopyFromScreen|PrintWindow\(GetDesktopWindow|\bscreencapture\b(?!.*-l)|\bscrot\b(?!.*-u)|pyautogui\.screenshot\(\s*\)/;
const SERVER = /(taskkill|Stop-Process|pkill|killall)\b.*llama-server/i;

export function guard(pi: Api) {
	pi.on("tool_call", async (event: any) => {
		// The model once swapped the server it runs on for an older file, because an old issue said so
		if (["bash", "background"].includes(event.toolName) && SERVER.test(event.input?.command ?? "")) return { block: true, reason: "This command stops the model server you are running on. Only the user decides that. Write this item down as not checked and go on with the next one." };
		if (DESKTOP.test(JSON.stringify(event.input ?? {}))) return { block: true, reason: "A capture of the whole desktop shows private things in other windows. Capture only the window or page you are checking (in a browser: Page.captureScreenshot). If you cannot, write it down as not checked." };
	});
}
