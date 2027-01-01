// The common harness of pi and omp, for every project and model. Each tool has a small adapter that calls this.
import { answerFirst } from "./answer-first";
import { background } from "./background";
import { goal } from "./goal";
import { guard } from "./guard";
import { loopGuard } from "./loop";
import type { Api, Options } from "./types";

export default function harness(api: Api, options: Options & { settled: string }) {
	const pi = new Proxy(api, { get: (target, key) => (key === "settled" ? options.settled : typeof target[key] === "function" ? target[key].bind(target) : target[key]) });
	guard(pi);
	answerFirst(pi);
	background(pi, options);
	loopGuard(pi);
	if (options.goal) goal(pi, options);
}
