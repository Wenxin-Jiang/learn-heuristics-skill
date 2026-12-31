# When progress stalls

Pick one probe that could change your next edit.

| Observation | Probe |
| --- | --- |
| Different rankings yield the same action | Replay one disagreement through filters, rounding and tie breaks. |
| Reordering keeps failing | Check if the desired option was generated. Change generation if absent, scoring otherwise. |
| Only thresholds changed twice | Find a case all variants miss. Change the representation or test a different algorithm. |
| Two fixes interfere | Test neither, each separately and both on the same cases. Count unique repairs and regressions. |
| Results change at deployment | Vary one factor, such as precision, timing or input scale. |

For scheduling, compare marginal benefit after each choice with a fixed order. For classification, inspect confusable labels and use out-of-fold predictions for reranking. For control, replay the first divergent action from matched starts. For planning, compare a cheap rule with bounded search on tiny instances.

Respect aggregate-only feedback. Use permitted simulations or paired aggregate scores. After a win, remove redundant logic and rerun affected cases within budget.
