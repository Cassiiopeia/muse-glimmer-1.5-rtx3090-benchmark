import { Type } from "typebox";
import harness from "./harness";

export default (pi: any) => harness(pi, { Type, goal: true, settled: "agent_settled" });
