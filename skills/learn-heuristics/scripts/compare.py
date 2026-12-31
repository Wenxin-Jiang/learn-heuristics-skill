"""Summarize paired development or final scores from JSON Lines on stdin."""

import argparse
import json
import math
from statistics import fmean
import sys


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def compare(lines, goal, *, expected=None, brief=False):
    direction = {"min": -1, "max": 1}[goal]
    cases = set()
    gains, before, after = [], [], []
    invalid = []
    rejected = wins = losses = 0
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
            rejected += 1
            if not brief:
                invalid.append(key)
            continue
        if not finite(b):
            raise ValueError(f"line {i}: invalid candidate score")
        before.append(a)
        after.append(b)
        gain = direction * (b - a)
        if not finite(gain):
            raise ValueError(f"line {i}: non-finite gain")
        gains.append(gain)
        wins += gain > 0
        losses += gain < 0
    if not cases:
        raise ValueError("no cases")
    if expected is not None and len(cases) != expected:
        raise ValueError(f"expected {expected} cases, got {len(cases)}")
    if rejected:
        return {"n": len(cases), "rejected": rejected if brief else invalid}
    return {
        "n": len(cases), "before": fmean(before), "after": fmean(after),
        "gain": fmean(gains), "wins": wins, "losses": losses,
        "ties": len(cases) - wins - losses,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("goal", choices=["max", "min"])
    parser.add_argument("--expected", type=int, help="reject a partial or oversized batch")
    parser.add_argument("--brief", action="store_true", help="compact JSON and omit rejected IDs")
    args = parser.parse_args()
    try:
        report = compare(sys.stdin, args.goal, expected=args.expected, brief=args.brief)
        style = {"separators": (",", ":")} if args.brief else {"indent": 2}
        print(json.dumps(report, allow_nan=False, **style))
        if "rejected" in report:
            sys.exit(1)
    except (ValueError, OverflowError) as error:
        sys.exit(f"invalid scores: {error}")
