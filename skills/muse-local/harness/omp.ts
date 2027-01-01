// omp has its own goal, and agent_end is its last event of a run
import harness from "./harness";

export default (pi: any) => harness(pi, { Type: pi.typebox.Type, goal: false, settled: "agent_end" });
