"""Check score direction, rejected outcomes, and the example policy."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
COMPARE = ROOT / "skills/learn-heuristics/scripts/compare.py"


class CompareTests(unittest.TestCase):
    def run_cli(self, rows, goal="min", *options):
        data = "".join(json.dumps(row) + "\n" for row in rows)
        return subprocess.run([sys.executable, COMPARE, goal, *options], input=data,
                              capture_output=True, text=True, timeout=10)

    def test_direction(self):
        rows = [dict(id=str(i), before=3, after=y) for i, y in enumerate([1, 2, 3])]
        for goal, expected in [("min", (1, 2, 0, 1)), ("max", (-1, 0, 2, 1))]:
            result = self.run_cli(rows, goal)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(tuple(report[k] for k in ("gain", "wins", "losses", "ties")), expected)

    def test_invalid_result_rejects_entire_candidate(self):
        result = self.run_cli([dict(id="one", before=1, after=0),
                               dict(id="two", before=1, after=None)])
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), {"n": 2, "rejected": ["two"]})

    def test_brief_keeps_valid_results_and_checks_count(self):
        rows = [dict(id="a", before=23, after=19), dict(id="b", before=18, after=19)]
        brief = self.run_cli(rows, "min", "--brief", "--expected", "2")
        self.assertEqual(brief.returncode, 0, brief.stderr)
        self.assertEqual(len(brief.stdout.splitlines()), 1)
        self.assertEqual(json.loads(brief.stdout), json.loads(self.run_cli(rows).stdout))
        self.assertEqual(json.loads(brief.stdout)["gain"], 1.5)
        for n in (1, 3):
            result = self.run_cli(rows, "min", "--expected", str(n))
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("expected", result.stderr)

    def test_brief_rejections_are_bounded(self):
        rows = [dict(id=f"item-{i}", before=i, after=None) for i in range(1000)]
        result = self.run_cli(rows, "max", "--brief")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), {"n": 1000, "rejected": 1000})

    def test_invalid_data(self):
        row = dict(id="a", before=10, after=4)
        for rows in [[], [row, row], [dict(row, after=True)], [dict(row, before=None)],
                     [dict(row, after=float("nan"))], [{"id": "a"}]]:
            with self.subTest(rows=rows):
                self.assertNotEqual(self.run_cli(rows).returncode, 0)

    def test_standalone_schedule(self):
        jobs = [8, 7, 6, 5, 5, 4, 3, 2, 2]
        result = subprocess.run(
            [sys.executable, "-c", "from schedule import solve; import json, sys; "
             "print(json.dumps(solve(json.load(sys.stdin))))"],
            cwd=ROOT / "examples", input=json.dumps(jobs), text=True, capture_output=True,
            timeout=10, check=True,
        )
        workers = json.loads(result.stdout)
        self.assertEqual(sorted(i for w in workers for i in w), list(range(len(jobs))))
        self.assertEqual([sum(jobs[i] for i in w) for w in workers], [14, 14, 14])


if __name__ == "__main__":
    unittest.main()
