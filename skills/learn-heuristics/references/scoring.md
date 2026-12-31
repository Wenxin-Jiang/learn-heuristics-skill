# Paired means

Prefer the native evaluator for other metrics or restricted feedback. For each case, validate both outputs on the same input. Compute the mean improvement and count wins, losses and ties. Positive gain favors the new rule. Keep invalid cases in the comparison and reject infeasible candidates.

With Python, run the optional helper relative to the skill directory.

```sh
python3 scripts/compare.py min --expected 2 --brief < pairs.jsonl
```

Use `max` for higher scores. Supply the planned count and one row per unique case.

```jsonl
{"id":"a","before":23,"after":19}
{"id":"b","before":18,"after":19}
```

This example saves 1.5 units on average. Use `null` for an invalid candidate. Check IDs against the planned split. The helper checks counts and duplicates, not membership. Omit `--brief` for all rejected IDs.
