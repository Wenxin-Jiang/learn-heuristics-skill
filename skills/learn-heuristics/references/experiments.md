# Choosing a useful next experiment

Use this as a menu. Let observed errors decide what to run.

| Signal | Small experiment | Decision |
| --- | --- | --- |
| Different scores, identical final actions | Find an input that reverses the ranking. Trace filtering, rounding and tie breaks. | Fix the first step that erased the difference before tuning weights. |
| The top choice is wrong | Measure how often the desired option was ever generated, then check ranking only where it was available. | Improve generation for missing options or discrimination for ranking failures. |
| More information hurts | Compute the additional feature without reducing the existing budget, then test it in candidate generation and final scoring separately. | Distinguish a bad signal from displacement of a useful one. |
| Local improvements vanish together | Compare the four combinations of two changes on identical inputs. Count unique repairs and new errors. | Merge only if the joint decision keeps the benefits. |
| Local and deployed results disagree | Change one factor such as precision, input size, time limit or seed distribution. | Reproduce the reversal before spending another search round. |

## Transfer across tasks

- **Scheduling or allocation** — start with a feasible ordering. Compare marginal value per unit cost with a rule that recomputes value after each action. Check for redundant selections and starvation. On tiny cases use exhaustive search as a yardstick.
- **Classification** — contrast examples with similar feature values but different labels. Try a new representation, a count table with smoothing, or a direct least-squares solve. Train any reranker on out-of-fold predictions to avoid learning from in-sample certainty.
- **Control** — use a resettable policy over public observations, step number and allowed history. Compare a reactive rule with a short prediction of future state. Replay matched starting states, looking for the earliest wrong action. Evaluate with the real timing and observation limits in a simulator.
- **Planning** — use bounded search on training instances to identify decisions missed by a cheap policy. Summarize recurring contexts in a small lookup table. Check performance and cost with search disabled at runtime. When only aggregate external scores are allowed, keep training and trace analysis confined to permitted rollouts.

Keep a short experiment log. For example, record that two cheap tests covered the same module, predict that reducing repeated coverage will help under a short budget, then compare changes in detections and missed regressions on the same commits. A lesson about when to check redundancy may transfer. A particular module weight probably will not.

## Source

Adapted from Jiayi Weng’s [Beating Neural Nets with Code](https://trinkle23897.github.io/beating-neural-nets/) and its [revised experiment guide](https://trinkle23897.github.io/beating-neural-nets/prompts/imagenet/6.3/revised/explore-policy/SKILL.md). The paired score helper and the two-round default are local design choices. No web access is needed to use this workflow.
