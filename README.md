# Learn Heuristics

Give a coding agent a task. It writes a baseline, looks for recurring mistakes, changes the decision logic, and tests each revision. The result is a standalone program you can call without an LLM.

This is an independent implementation of the heuristic learning approach in Jiayi Weng’s [Beating Neural Nets with Code](https://trinkle23897.github.io/beating-neural-nets/). The [experiment guide](https://trinkle23897.github.io/beating-neural-nets/prompts/imagenet/6.3/revised/explore-policy/SKILL.md) inspired its use of counterexamples and controlled comparisons.

## Use the skill

Point a coding agent at [SKILL.md](skills/learn-heuristics/SKILL.md), or copy the entire [learn-heuristics](skills/learn-heuristics/) folder into your agent’s skills directory. For a project using Codex, install from this checkout into a project that does not already have the skill.

```sh
mkdir -p /path/to/project/.agents/skills
cp -R skills/learn-heuristics /path/to/project/.agents/skills/
```

Try a task in plain language.

> Use $learn-heuristics to assign jobs lasting [8, 7, 6, 5, 5, 4, 3, 2, 2] minutes to three identical workers. Minimize the finish time. Return a reusable Python solver and the actual assignment.

A [sample solver](examples/schedule.py) from this prompt assigns 8 + 4 + 2, 7 + 5 + 2 and 6 + 5 + 3 minutes. All three finish in 14 minutes, the lower bound for 42 minutes of work. It searches exactly up to 12 jobs, then switches to a fast greedy rule that can miss the optimum.

Or start with an existing system.

> Use $learn-heuristics to choose CI checks within 10 minutes. Use last quarter’s build history for development and reserve the latest month for a final check. Maximize the fraction of failing builds detected. Never use a test outcome as a feature.

The agent writes the code and designs experiments. The skill includes a [data-only helper](skills/learn-heuristics/references/scoring.md) for comparing paired scores. The optional, repository-only [Python runner](tools/runner.md) compares those programs and saves the winner. It needs no API key or third-party packages. It accepts reviewed Python code and small JSON inputs. It does not sandbox code. Use the native evaluator for other languages, large datasets or environments with restricted feedback.

## Replay the CI example

Run from the repository root with Python 3.10+ and fresh output directories.

```sh
arena=tools/arena.py
task=examples/ci
python3 "$arena" dev "$task" runs/first
python3 "$arena" dev "$task" runs/second --parent runs/first --candidates "$task/revisions"
python3 "$arena" dev "$task" runs/third --parent runs/second --candidates "$task/simplify"
python3 "$arena" solve runs/third/policy.py < "$task/sample.json"
python3 "$arena" audit "$task" runs/third
```

The sample returns `[3, 2, 4, 5]`. The four checks take exactly six seconds. Import `solve` from the exported `policy.py` to use it independently. Each development directory also contains a score summary and per-case traces.

### What changed

Every simulated commit has a detectable regression. Checks run serially with a budget of one fifth of the full suite. The metric is the share of these regressions caught. Module changes predict the likely location of a regression in this simulation.

| Development policy | Detected out of 200 | Decision |
| --- | ---: | --- |
| Input order | 76 | Baseline |
| Shortest first | 90 | Ignores changed modules |
| Changed modules first | 130 | Ignores runtime within each group |
| Fourfold priority for changed modules | 135 | First winner |
| Spread checks across modules | 108 | Lost 35 catches while adding 8 |
| Discount repeated coverage | 132 | Lost 9 catches while adding 6 |
| Changed modules first, then shortest within each group | 137 | Selected, removes the priority multiplier |

The first winner missed 65 regressions. For 22 of them it had skipped the affected module entirely. More even coverage helped some cases but lost more than it gained. The final [nine-line policy](examples/ci/simplify/changed_shortest.py) kept the change signal and simplified the sort. Its small development lead over the weighted rule is inconclusive.

On **200 held-out simulated commits**, the frozen program detected **135 (67.5%)** and the original baseline detected **71 (35.5%)**. It gained 79 detections and lost 15. This example demonstrates the process. Real CI performance depends on the project’s history and test costs.

## Verify

```sh
python3 -m unittest discover -s tests -v
(cd examples/ci && python3 -m unittest -v test_ci)
```

The tests cover infeasible selections, crashes, timeouts, non-finite scores, tie handling, changed sources, split overlap and repeat audits. The runner checks exact input matches and case IDs. Group related cases yourself and reserve fresh data after an audit. Never choose another candidate using the same test results.

## Citation

If you use this skill or its evaluation tools in your research, cite the repository and include the commit hash you used for reproducibility.

```bibtex
@misc{jiang2026learnheuristics,
  author       = {Jiang, Wenxin},
  title        = {{Learn Heuristics}},
  year         = {2026},
  howpublished = {\url{https://github.com/Wenxin-Jiang/learn-heuristics-skill}},
  note         = {GitHub repository}
}
```

For the heuristic learning approach that inspired this skill, cite Jiayi Weng’s [original article](https://trinkle23897.github.io/beating-neural-nets/).

```bibtex
@misc{weng2026beating_neural_networks_with_code,
  title        = {{Beating Neural Nets with Code}},
  author       = {Weng, Jiayi},
  year         = {2026},
  month        = dec,
  howpublished = {\url{https://trinkle23897.github.io/beating-neural-nets/}},
  note         = {Blog post}
}
```
