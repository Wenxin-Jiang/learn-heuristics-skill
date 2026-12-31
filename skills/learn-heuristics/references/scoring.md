# Paired scoring

The agent creates the task-specific program and evaluator. The optional standard-library helper reads only numeric results on standard input. Use it for objectives aggregated by the arithmetic mean. For a single global metric or restricted feedback, use the authorized evaluator directly.

## Make a small experiment

1. Write a baseline and a candidate with the same public interface, such as `solve(instance)`. Keep the evaluator independent. Check one known answer and ensure malformed or infeasible results fail. Use bounded trials in a local, authorized environment.
2. For each development case, call both policies on fresh copies of its public input. Validate outputs before scoring with evaluator-only truth. Reset state between cases. Record a row even on failure. Use a nonempty string ID, the incumbent score as `before`, and the new score as `after`. Represent an invalid candidate result as `null`. Fix invalid baseline behavior before comparing.
3. Check that IDs and row counts cover the entire planned split. Keep predictions and explanations in a separate local trace when permitted. Keep the distribution fixed while comparing alternatives.

Example JSON Lines for a completion time in minutes

```jsonl
{"id":"batch-a","before":23,"after":19}
{"id":"batch-b","before":18,"after":19}
{"id":"batch-c","before":14,"after":14}
```

Use the path to this skill's `scripts/compare.py`. Run `python3 "$COMPARE" min < paired.jsonl` for lower-is-better metrics, or replace `min` with `max` for higher-is-better metrics. The sample yields a mean improvement of one minute with one win, one loss and one tie. A positive gain favors the new candidate in either direction. An invalid entry rejects the comparison. Never drop inconvenient rows.

## Decide and freeze

Inspect regressions before adopting a candidate. Use independent paired development batches for noisy results. Freeze the best supported source as a standalone program, retest the exact delivered entry point, then compare it to the original baseline on reserved data once. Report sample size and whether evaluation was synthetic. Keep the development and final numbers separate.
