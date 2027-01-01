// Refuses what no project wants: a capture of the whole desktop shows other windows and private things.
import type { Api } from "./types";

const DESKTOP = /ImageGrab\.grab\(\s*\)|CopyFromScreen|PrintWindow\(GetDesktopWindow|\bscreencapture\b(?!.*-l)|\bscrot\b(?!.*-u)|pyautogui\.screenshot\(\s*\)/;
const SERVER = /(taskkill|Stop-Process|pkill|killall)\b.*llama-server/i;

export function guard(pi: Api) {
	pi.on("tool_call", async (event: any) => {
		// The model once swapped the server it runs on for an older file, because an old issue said so
		if (["bash", "background"].includes(event.toolName) && SERVER.test(event.input?.command ?? "")) return { block: true, reason: "네가 돌고 있는 모델 서버를 끄는 명령이다. 사용자만 정한다. 이 일은 미확인으로 적고 다음 일을 해라." };
		if (DESKTOP.test(JSON.stringify(event.input ?? {}))) return { block: true, reason: "바탕화면 전체를 찍으면 다른 창의 개인정보가 나온다. 확인할 창이나 페이지만 찍어라(브라우저는 Page.captureScreenshot). 그럴 수 없으면 미확인으로 적어라." };
	});
}
