# Learn Heuristics

Give a coding agent a task. It writes a baseline, looks for recurring mistakes, changes the decision logic, and tests each revision. The result is a standalone program you can call without an LLM.

This is an independent implementation of the heuristic learning approach in Jiayi Weng’s [Beating Neural Nets with Code](https://trinkle23897.github.io/beating-neural-nets/). The [experiment guide](https://trinkle23897.github.io/beating-neural-nets/prompts/imagenet/6.3/revised/explore-policy/SKILL.md) inspired its use of counterexamples and controlled comparisons.

## Use the skill

The workflow is plain Markdown. It has no required runtime, model API, subagent, or client-specific command. Give the agent a task and ask for the program and the result.

> Use Learn Heuristics to assign jobs lasting [9, 8, 7, 6, 5, 4, 3, 2, 1] minutes to three identical workers. Minimize the finish time. Return a reusable solver and the assignment.

**Any coding assistant that accepts text** can use the instructions. Paste the body of [SKILL.md](skills/learn-heuristics/SKILL.md) from the heading through the delivery instructions, followed by your task. Alternatively, print that exact text from this checkout with `python3 tools/install.py --prompt`. If the agent cannot run code, it should return an unverified solution and checks you can run.

**Agents with native skill support** can load the [skill folder](skills/learn-heuristics/) using the [Agent Skills format](https://agentskills.io/specification). Copy it manually or use the optional Python 3.10+ installer. Pick one layout per client to avoid duplicate entries.

```sh
# Shared layout for clients that read .agents/skills
python3 tools/install.py --project /path/to/project

# For Claude Code
python3 tools/install.py --project /path/to/project --agent claude-code
```

The installer copies five files locally and refuses to replace an existing skill. For another layout, use `--skills-dir /path/to/skills`. You can also point an agent directly at `skills/learn-heuristics/SKILL.md` in this checkout.

| Client | Installer option | Project directory |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) and shared discovery | `codex` or `shared` | `.agents/skills/` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `claude-code` | `.claude/skills/` |
| [GitHub Copilot](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) | `copilot` | `.github/skills/` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `gemini-cli` | `.gemini/skills/` |
| [Cursor](https://cursor.com/docs/skills) | `cursor` | `.cursor/skills/` |
| [OpenCode](https://opencode.ai/docs/skills/) | `opencode` | `.opencode/skills/` |
| [Cline](https://docs.cline.bot/customization/skills) | `cline` | `.cline/skills/` |
| [Devin Local](https://docs.devin.ai/desktop/devin-local/customizations) | `devin` | `.devin/skills/` |
| [Windsurf legacy layout](https://docs.windsurf.com/windsurf/cascade/skills) | `windsurf` | `.windsurf/skills/` |
| [Grok](https://docs.grok.com/build/agents-window/skills) | `grok` | `.grok/skills/` |

The tests check every layout. Codex CLI also discovered the skill in a clean project. Other clients may have different activation settings. Use the plain-text instructions if discovery is unavailable.

## How the agent learns

Start with the project’s evaluator and a feasible baseline. Inspect a failure, change the rule, and compare on the same inputs. Stop at a verified bound or diminishing returns. The default budget is two short revisions. Keep test data separate until the solver is frozen. If evidence is missing, report the gap.

The core instructions cover the full workflow. Load the [experiment guide](skills/learn-heuristics/references/experiments.md) only when stuck. The [score helper](skills/learn-heuristics/references/scoring.md) accepts numeric results without executing policies. The optional [Python runner](tools/runner.md) runs reviewed local programs and exports the winner. It does not sandbox code.

A [three-worker example](examples/schedule.py) uses exact search for up to 12 jobs and switches to a greedy rule above that cutoff. For a task driven by historical data, try the following prompt.

> Use Learn Heuristics to select CI checks within 10 minutes. Use the first two months of last quarter for development and reserve the third for a final check. Maximize the fraction of failing builds detected. Never use a test outcome as a feature.

See [behavior and token measurements](docs/behavior.md) for the before-and-after comparison.

## Replay the CI example

Run from the repository root with Python 3.10+ and fresh output directories.

```sh
arena=tools/arena.py
task=examples/ci
python3 "$arena" dev "$task" runs/first --brief
python3 "$arena" dev "$task" runs/second --brief --parent runs/first --candidates "$task/revisions"
python3 "$arena" dev "$task" runs/third --brief --parent runs/second --candidates "$task/simplify"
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
