"""End-to-end checks for the arena CLI using tiny, temporary tasks."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ARENA = Path(__file__).resolve().parents[1] / "tools/arena.py"
TASK = """\
GOAL = 'min'

def cases(split):
    if split == 'dev':
        yield 'a', {'x': 1, 'y': 2}, 3
        yield 'b', {'x': 3, 'y': 4}, 7
    elif split == 'test':
        yield 'c', {'x': 4, 'y': 6}, 10

def score(instance, prediction, truth):
    if type(prediction) is not int:
        raise ValueError('expected integer')
    if prediction == -1:
        return float('-inf')
    if truth == 10:
        with open(LOGFILE, 'a') as log:
            print(prediction, file=log)
    error = abs(prediction - truth)
    return error if GOAL == 'min' else -error
"""


def policy(expression):
    return f"def solve(instance):\n    return {expression}\n".encode()


class ArenaTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.task = self.root / "task"
        self.runs = self.root / "runs"
        self.runs.mkdir()
        self.candidates = self.task / "candidates"
        self.candidates.mkdir(parents=True)
        self.log = self.root / "test-scores"
        self.source = TASK.replace("LOGFILE", repr(str(self.log)))
        self.spec = self.task / "task.py"
        self.spec.write_text(self.source)
        self.baseline = self.task / "baseline.py"
        self.baseline.write_bytes(policy("0"))
        self.challenger = self.candidates / "sum.py"
        self.challenger.write_bytes(policy("instance['x'] + instance['y']"))

    def cli(self, action, name, *options, success=True):
        run = self.runs / name
        result = subprocess.run(
            [sys.executable, ARENA, action, self.task, run, *options],
            cwd=self.root, capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        self.stdout = result.stdout
        return run

    def test_goals_and_artifacts(self):
        for goal in ("min", "max"):
            with self.subTest(goal=goal):
                self.spec.write_text(self.source.replace("'min'", repr(goal), 1))
                run = self.cli("dev", goal)
                self.assertEqual((run / "policy.py").read_bytes(), self.challenger.read_bytes())
                self.assertTrue(json.loads((run / "round.json").read_text()))
                traces = (run / "traces.jsonl").read_text().splitlines()
                self.assertTrue([json.loads(line) for line in traces])
                self.assertFalse(self.log.exists())

    def test_tie_keeps_parent_and_audit_compares_original_baseline_once(self):
        parent = self.cli("dev", "first")
        self.challenger.write_bytes(policy("sum(instance.values())"))
        run = self.cli("dev", "second", "--parent", parent)
        self.assertEqual((run / "policy.py").read_bytes(), (parent / "policy.py").read_bytes())
        self.assertFalse(self.log.exists())
        self.cli("audit", "second")
        self.assertCountEqual(self.log.read_text().splitlines(), ["0", "10"])
        audit = (run / "audit.json").read_bytes()
        self.assertTrue(json.loads(audit))
        self.cli("audit", "second", success=False)
        self.assertEqual((run / "audit.json").read_bytes(), audit)
        self.assertCountEqual(self.log.read_text().splitlines(), ["0", "10"])

    def test_invalid_and_slow_candidates_lose(self):
        self.challenger.write_bytes(policy("None if instance['x'] == 3 else 3"))
        (self.candidates / "crash.py").write_bytes(policy("1 / 0"))
        (self.candidates / "nonfinite.py").write_bytes(policy("-1"))
        (self.candidates / "slow.py").write_bytes(
            b"import time\ndef solve(instance):\n    time.sleep(3)\n    return sum(instance.values())\n"
        )
        run = self.cli("dev", "bad", "--timeout", "1")
        self.assertEqual((run / "policy.py").read_bytes(), self.baseline.read_bytes())

    def test_brief_preserves_winner_and_full_diagnostics(self):
        (self.candidates / "invalid.py").write_bytes(policy("None"))
        full = self.cli("dev", "full")
        verbose = self.stdout
        brief = self.cli("dev", "brief", "--brief")
        self.assertLess(len(self.stdout), len(verbose))
        self.assertEqual(json.loads(self.stdout), {
            "selected": "sum.py", "n": 2, "mean": 0, "gain": 5, "incumbent": 5,
            "wins": 2, "losses": 0, "ties": 0, "candidates": 2, "rejected": 1,
        })
        for name in ("policy.py", "round.json", "traces.jsonl"):
            self.assertEqual((brief / name).read_bytes(), (full / name).read_bytes())
        self.cli("audit", "brief", "--brief")
        self.assertEqual(json.loads(self.stdout), json.loads((brief / "audit.json").read_text()))

    def test_invalid_baseline_aborts(self):
        self.baseline.write_bytes(policy("None"))
        self.cli("dev", "broken", success=False)

    def test_audit_rejects_changed_policy_or_task(self):
        for name in ("policy", "task"):
            with self.subTest(name=name):
                run = self.cli("dev", name)
                target = self.spec if name == "task" else run / "policy.py"
                target.write_bytes(target.read_bytes() + b"# changed\n")
                self.cli("audit", name, success=False)
                self.assertFalse(self.log.exists())

    def test_audit_rejects_shared_id_or_input(self):
        for name, case in [
            ("id", "'a', {'x': 4, 'y': 6}"),
            ("input", "'c', {'y': 4, 'x': 3}"),
        ]:
            with self.subTest(name=name):
                self.spec.write_text(self.source.replace("'c', {'x': 4, 'y': 6}", case))
                self.cli("dev", name)
                self.cli("audit", name, success=False)
                self.assertFalse(self.log.exists())


if __name__ == "__main__":
    unittest.main()
