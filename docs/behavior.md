# Behavior and context cost

The original instructions repeated evaluation rules in two guides. A scheduling trial loaded both, produced a separate experiment log and used three experiment batches. The revised skill keeps the decision loop in one file. It opens a guide only for a concrete need, limits routine revisions, and keeps case traces out of the conversation.

| Text measured with `o200k_base` | Original | Revised | Reduction |
| --- | ---: | ---: | ---: |
| Main skill, including frontmatter | 1,031 | 469 | 55% |
| Main skill and both guides | 2,079 | 885 | 57% |
| First CI round, normal vs. `--brief` stdout | 218 | 53 | 76% |

The standalone prompt is 391 tokens. Counts cover the specified text, excluding client wrappers, generated code, reasoning and other tool calls. Reading patterns and tokenizers vary. These measurements do not predict total session cost.

## What the trials showed

- **Scheduling.** Independent runs of the old and new instructions both scheduled jobs of lengths 9 through 1 on three workers in 15 units. This matches the lower bound. The new run consulted only the main file and used two experiment batches. On 500 additional synthetic cases, both generated programs made feasible assignments and matched each other's finish time on every case. Both averaged 261.296 units, compared with 261.7 for longest-job-first. This comparison covers one pair of generated programs.
- **Plain Markdown.** An early JavaScript project-selection trial used an exact solver whose memory grew with the budget. The revised prompt reserves expensive exact methods for checks. A fresh run used two greedy orders and a swap, spending 10 to obtain 18 value units on the sample. A separate TypeScript triage trial without execution or labels returned provisional decisions and left accuracy unmeasured.
- **Runner output.** Brief mode reports the selected policy, paired scores and rejection count. The full local reports and exported program were byte-identical with and without that flag on the CI example. The score helper also rejects incomplete batches when given the planned case count.

## Recheck the counts

For a checkout with history, compare [the original snapshot](https://github.com/Wenxin-Jiang/learn-heuristics-skill/commit/b8a14470e41c57e4a638ff03cef5a1674eb5bc73) with this revision. Use LF line endings and sum the three Markdown files separately. The following optional check uses Python with `tiktoken` and its `o200k_base` vocabulary available. Only the measurement needs that dependency.

```python
from pathlib import Path
import subprocess
import sys
import tempfile
import tiktoken

enc = tiktoken.get_encoding("o200k_base")
base = "b8a14470e41c57e4a638ff03cef5a1674eb5bc73"
folder = Path("skills/learn-heuristics")
paths = [folder / "SKILL.md", *sorted((folder / "references").glob("*.md"))]

def count(data):
    return len(enc.encode_ordinary(data.decode("utf-8").replace("\r\n", "\n")))

for rev in (base, "working copy"):
    sizes = [count(p.read_bytes() if rev == "working copy" else
                   subprocess.check_output(["git", "show", f"{rev}:{p.as_posix()}"]))
             for p in paths]
    print(rev, sizes[0], sum(sizes))
print("prompt", count(subprocess.check_output([sys.executable, "tools/install.py", "--prompt"])))
with tempfile.TemporaryDirectory() as tmp:
    for mode in ("full", "brief"):
        cmd = [sys.executable, "tools/arena.py", "dev", "examples/ci", str(Path(tmp) / mode)]
        print(mode, count(subprocess.check_output(cmd + (["--brief"] if mode == "brief" else []))))
```

For the scheduling comparison, generate 500 inputs from one Python `random.Random(52551)` stream. Case `i` starts at zero and contains `5 + i % 42` successive `randrange(1, 61)` draws. Check that exactly three workers receive all durations once before comparing maximum loads. The skill generates new source on each invocation, so later trials may choose different algorithms.
