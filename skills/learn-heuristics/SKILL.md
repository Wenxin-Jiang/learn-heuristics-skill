---
name: learn-heuristics
description: Turn a task description, examples, simulator, or existing solver into an executable non-neural heuristic. Use for heuristic learning, automatic rule discovery, building a cheap deterministic policy, or improving a ranking, scheduling, classification, optimization, or control rule from feedback. Write, run, revise, and apply the program.
---

# Learn Heuristics

Act as the developer of the policy. Spend reasoning and model calls on improving its source code. Deliver a program that makes new decisions without a model call. When the user provides an instance, solve it with that program in the same turn.

## Start from the task

1. Identify the public inputs, valid outputs, forbidden information, objective and direction, and hard limits on time, memory, or actions. Reuse the user's evaluator, data splits, tests, language and interfaces. Infer routine choices. Ask only when an ambiguity would change the answer and no reasonable assumption is safe.
2. Write the smallest executable evaluator and a simple feasible baseline. Check a hand-scored example and an invalid output. Reject violations before scoring. Keep evaluation separate from candidate code. Use the project’s test harness or write a small, task-specific one. Review new code before running it in the authorized development environment. Use [paired scoring](references/scoring.md) for per-case metrics.
3. Separate fitting, development and a final check before editing. Split by source, group, episode or time to avoid near-duplicates. Fit any statistics on training data only. Use identical development inputs, seeds and resource limits across policies. Never feed hidden labels, future events, case IDs or evaluator state to a policy.
4. If given just a task, build a small reproducible simulator or generate valid instances when the rules permit. Use exact solutions on tiny instances, invariants, and edge cases where possible. Label synthetic results. If correctness depends on missing human judgments, supply a runnable provisional rule and example decisions, identify the missing feedback, and leave quality unmeasured. Never invent labels to establish performance.

## Learn by editing code

Use two short feedback rounds by default. Scale to the user's budget, stop early at a verified bound, and reserve time to test the final artifact.

1. **Observe.** Run the baseline. Replay a recurring failure and a similar success. Trace the observable feature, decision and outcome. Identify the first point where the rule treats two meaningfully different situations alike. If feedback is aggregate only, use permitted local rollouts or controlled aggregate comparisons. Keep protected traces private.
2. **Branch.** Propose distinct changes in what the program observes, what options it constructs, or how it decides. For each, record a concrete input where the action should differ and a result that would disprove the idea. Prefer a cheap trial that distinguishes explanations. Test at least one structural alternative even if a parameter tweak helps. If only thresholds or weights changed in two successive rounds, stop tuning and test an assumption common to all candidates. If using parallel workers, give them the same incumbent, permitted data and budget, and keep their revisions separate until scoring.
3. **Implement.** Write and execute candidates. Use ordinary code, search, analytical models, or non-neural statistics fitted without gradient descent. Exclude pretrained neural features, neural training, runtime LLMs, hardcoded case answers and environment shortcuts. Store only permissible learned state. See [experiments by task](references/experiments.md) for examples and failure probes.
4. **Compare.** Score against the incumbent on the same cases. Count improvements, regressions and shared failures. Inspect actual actions on disagreement cases. Keep development traces separate from a concise experiment log of hypothesis, change, evidence and decision. Keep the simpler solution on a tie. With noisy or tiny gains, test paired fresh development seeds or retain the incumbent.
5. **Revise.** Use that evidence to change the next program. Start each new round from the best supported source. When candidates make the same mistakes, try a new observation or candidate generator. When fixes appear complementary, run both alone, together and neither. After a win try deleting unnecessary logic and recheck affected cases. Stop at the budget, a verified target or diminishing returns.

## Freeze and deliver

- Freeze one implementation, any learned state, the evaluator, and the recipe. Check the actual deployment interface and limits, reset state between independent cases, and run regression tests. Never tune against final results.
- If an authorized fresh test exists, compare only the frozen policy and original baseline once. Report unsuccessful or inconclusive results honestly. Withhold a failing solution from deployment. Use new data for any later round. Without a fresh check, label all scores as development only.
- Return the requested result first, then runnable source, minimal invocation, and a brief explanation of the rule. Include baseline versus selected score with units and split sizes, hard-constraint checks, one known failure mode and any important assumptions. For future iterations record one reusable experimental lesson and its limits in the task log. Keep this skill unchanged.
