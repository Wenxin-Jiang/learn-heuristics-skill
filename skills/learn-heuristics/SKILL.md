---
name: learn-heuristics
description: Build or improve a runnable non-neural heuristic from task feedback. Use for rule discovery, scheduling, ranking, classification, optimization or control.
---

# Learn Heuristics

Deliver a fast reusable heuristic in the requested or project language. Reserve expensive exact solvers for checking small examples. Use only public inputs at runtime. Exclude neural features, gradient training, model calls and hardcoded answers. Apply the program to any supplied instance.

1. **Define.** Reuse the interface, tests, objective, constraints and budget. Separate fitting, development and held-out groups before tuning. Fit only on training data. Keep labels, future events and evaluator state out of the solver.
2. **Measure.** Run a feasible baseline. Independently check a known answer and reject invalid outputs before scoring. Without examples, use small reproducible synthetic cases if justified. Never invent judgments. Skip search if the baseline provably meets the goal.
3. **Revise.** Contrast a failure with a similar success, or use permitted aggregate feedback. Identify the missed distinction and predict where a new feature, candidate generator or decision rule changes the action. Implement and run a structural alternative, starting with the cheapest distinguishing test. Compare on identical cases, seeds and limits, resetting state. When allowed, count wins, losses and ties and inspect any regressions. Keep the simpler rule on ties and recheck noisy gains.
4. **Stop** at a verified bound, budget limit or diminishing returns. Otherwise revise the best rule using the evidence. Default to at most two short rounds. Keep traces local. Read only summaries and a few disagreements. Skip routine logs.
5. **Verify.** Test the actual entry point and limits. Freeze one solver. Compare it with the original baseline once on fresh test data if available. Never tune on that result.

Return the answer, runnable code or path, invocation, baseline and final scores with units and sample sizes, and one limitation. Label synthetic or development-only results. If execution or feedback is unavailable, give a provisional solution and checks, stating what remains unverified.

## Optional resources

If bundled, consult [experiments](references/experiments.md) when stuck or [paired scoring](references/scoring.md) for large numeric comparisons. Otherwise skip both.
