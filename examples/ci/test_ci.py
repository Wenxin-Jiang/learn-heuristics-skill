import json
from pathlib import Path
import unittest

import baseline
from candidates import changed, shortest, weighted
from revisions import diverse, marginal
from simplify import changed_shortest
import task


class SelectionTests(unittest.TestCase):
    sample = json.loads(Path(__file__).with_name("sample.json").read_text())

    def test_sample_schedules(self):
        self.assertEqual(baseline.solve(self.sample), [0, 2, 4])
        self.assertEqual(shortest.solve(self.sample), [2, 4, 5, 6])
        self.assertEqual(changed.solve(self.sample), [1])
        self.assertEqual(weighted.solve(self.sample), [3, 2, 4, 5])

    def test_changed_modules_before_cheaper_unrelated_checks(self):
        case = {"budget": 5, "checks": [
            {"id": 1, "seconds": 1, "changed": False, "module": 0},
            {"id": 2, "seconds": 5, "changed": True, "module": 1},
        ]}
        self.assertEqual(weighted.solve(case), [1])
        self.assertEqual(changed_shortest.solve(case), [2])

    def test_count_a_regression_only_once(self):
        for prediction, expected in [([0, 4], 1), ([4], 1), ([1], 0), ([], 0)]:
            self.assertEqual(task.score(self.sample, prediction, [0, 4]), expected)

    def test_reject_invalid_schedules_even_if_a_check_detects_the_bug(self):
        for bad in (None, "0", [-1], [99], [True], [0.0], [[]], [4, 4], [0, 3]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                task.score(self.sample, bad, [0, 4])

    def test_dev_cases_and_policies(self):
        cases = list(task.cases("dev"))
        self.assertEqual(cases, list(task.cases("dev")))
        self.assertEqual(len({cid for cid, _, _ in cases}), 200)
        for cid, instance, truth in cases:
            self.assertIsInstance(cid, str)
            self.assertTrue(cid and truth)
            self.assertEqual(set(instance), {"checks", "budget"})
            for policy in (baseline, shortest, changed, weighted, diverse, marginal, changed_shortest):
                with self.subTest(case=cid, policy=policy.__name__):
                    prediction = policy.solve(json.loads(json.dumps(instance)))
                    self.assertEqual(json.loads(json.dumps(prediction)), prediction)
                    self.assertIn(task.score(instance, prediction, truth), (0, 1))


if __name__ == "__main__":
    unittest.main()
