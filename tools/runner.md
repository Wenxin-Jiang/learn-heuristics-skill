# Small Python tasks

Use `tools/arena.py` from the repository root. It compares programs you write and exports the winning source. It needs Python 3.10+ and the standard library. Use only reviewed local code. Subprocesses have a time limit but retain filesystem and network permissions. For untrusted code use a separate sandbox. For sensitive labels, aggregate-only feedback, large data or strict isolation, use a dedicated evaluator.

## Build a task directory yourself

Create `task.py`, `baseline.py`, and one standalone file per candidate in `candidates/`. Keep logs and runs outside the candidate directory. Save the exact sources for each round. This minimal interface illustrates a target value prediction problem.

```python
# task.py
import math

GOAL = "min"  # or "max"

def cases(split):
    for i in {"dev": [1, 3, 5], "test": [2, 4, 6]}[split]:
        yield str(i), {"length": i}, 2 * i + 1

def score(instance, prediction, truth):
    if type(prediction) not in (float, int) or not math.isfinite(prediction):
        raise ValueError("invalid prediction")
    return abs(prediction - truth)
```

```python
# baseline.py
def solve(instance):
    return instance["length"]
```

```python
# candidates/double.py
def solve(instance):
    return 2 * instance["length"]
```

- Use stable unique string IDs, JSON public inputs with string object keys, and evaluator-only truth. Generate the requested split lazily. Use finite JSON outputs. Return a finite numeric score after checking constraints. Higher mean wins for `max`, lower for `min`. For other objectives use a native evaluator.
- Write pure, deterministic `solve(instance)` functions. No stdin, logging to stdout, cross-case state, external files or local imports. The runner passes each policy a batch of public inputs only, in a fresh interpreter. It does not enforce purity. Use a separate training script if needed and embed the resulting small tables, or use the project's deployment format.
- For the first baseline run leave `candidates/` empty. Inspect the development traces before writing alternatives. Keep external data and development order fixed.

## Run the loop

Set `ARENA` to the absolute script path, and replace `task` and the run directories as appropriate.

```sh
python3 "$ARENA" dev task runs/seed
# Write the first alternatives, then compare them.
python3 "$ARENA" dev task runs/r1 --parent runs/seed
# Inspect failures. Write revised candidates and run them.
python3 "$ARENA" dev task runs/r2 --parent runs/r1
python3 "$ARENA" solve runs/r2/policy.py < input.json
# Only after final selection, when a fresh test split exists.
python3 "$ARENA" audit task runs/r2
```

Use `--brief` to keep tool output small. In development it prints the winner’s score, the incumbent mean, paired counts and how many candidates were rejected. If the incumbent wins, the comparison against itself has zero gain. Read `round.json` locally to diagnose rejected candidates. Only inspect specific disagreements in `traces.jsonl`. All saved files are identical in either output mode.

Each development run needs a new output directory. Pass `--candidates path/to/revisions` to compare a separate folder of new programs against the parent. It saves `policy.py`, `round.json` and `traces.jsonl`. Compare traces by ID. Positive gain always means improvement. Invalid candidates lose the round. Exact ties favor the incumbent, then filename order. The script selects by mean alone. Apply any stricter stability or deployment criteria before choosing which round to freeze. Set `--timeout` in seconds per policy batch, default 15.

Audit checks source digests and rejects exact dev/test ID or input overlap. It reserves `audit.json` even if scoring fails. It cannot detect near-duplicates, external data changes, or reuse of the test set from another directory. Track these yourself. A negative gain is a failed improvement. Never use the audit to pick a runner-up. Keep all raw traces local unless sharing is authorized.

Import the exported file and call `solve(instance)` directly for deployment. It needs neither this skill nor the evaluation script.
