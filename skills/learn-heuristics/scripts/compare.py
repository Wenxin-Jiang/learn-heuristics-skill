"""Summarize paired development or final scores from JSON Lines on stdin."""

import argparse
import json
import math
from statistics import fmean
import sys


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def compare(lines, goal):
    direction = {"min": -1, "max": 1}[goal]
    cases = set()
    gains, before, after = [], [], []
    invalid = []
    for i, line in enumerate(lines, 1):
        row = json.loads(line)
        if not isinstance(row, dict) or set(row) != {"id", "before", "after"}:
            raise ValueError(f"line {i}: expected id, before, after")
        key, a, b = row["id"], row["before"], row["after"]
        if not isinstance(key, str) or not key or key in cases:
            raise ValueError(f"line {i}: missing or duplicate case ID")
        cases.add(key)
        if not finite(a):
            raise ValueError(f"line {i}: invalid baseline score")
        if b is None:
            invalid.append(key)
            continue
        if not finite(b):
            raise ValueError(f"line {i}: invalid candidate score")
        before.append(a)
        after.append(b)
        gains.append(direction * (b - a))
    if not cases:
        raise ValueError("no cases")
    if invalid:
        return {"n": len(cases), "rejected": invalid}
    return {
        "n": len(cases), "before": fmean(before), "after": fmean(after),
        "gain": fmean(gains), "wins": sum(v > 0 for v in gains),
        "losses": sum(v < 0 for v in gains), "ties": gains.count(0),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("goal", choices=["max", "min"])
    args = parser.parse_args()
    try:
        report = compare(sys.stdin, args.goal)
        print(json.dumps(report, allow_nan=False, indent=2))
        if "rejected" in report:
            sys.exit(1)
    except (ValueError, OverflowError) as error:
        sys.exit(f"invalid scores: {error}")
