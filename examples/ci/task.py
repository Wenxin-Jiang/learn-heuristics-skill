"""Maximize CI regression detection within a serial runtime budget.

Each synthetic commit contains one detectable regression. Mean score estimates
the probability of catching it, conditional on a regression being present.
A policy receives only budget (seconds) and checks. Return a list of check IDs.
"""

from random import Random

GOAL = "max"
_SEEDS = {"dev": range(200), "test": range(1000, 1200)}


def cases(split):
    """Yield a case ID, public input and evaluator-only detecting check IDs."""
    if split not in _SEEDS:
        raise ValueError("split must be 'dev' or 'test'")
    for seed in _SEEDS[split]:
        rng = Random(seed)
        modules = list(range(rng.randint(5, 9)))
        rng.shuffle(modules)
        changed = modules[:2]
        affected = rng.choice(changed if rng.random() < 0.75 else modules[2:])
        order = modules * 4
        rng.shuffle(order)
        checks = [
            {"id": i, "seconds": rng.randint(1, 10), "module": m, "changed": m in changed}
            for i, m in enumerate(order)
        ]
        budget = sum(c["seconds"] for c in checks) // 5
        # Longer checks in the affected module have a higher chance of detection.
        probes = [c for c in checks if c["module"] == affected]
        hits = [c["id"] for c in probes if rng.random() < 0.15 + 0.05 * c["seconds"]]
        if not hits:
            hits.append(rng.choice(probes)["id"])
        yield f"{split}-{seed}", {"budget": budget, "checks": checks}, hits


def score(instance, prediction, truth):
    """Award one point for catching the regression, even if several checks find it."""
    costs = {c["id"]: c["seconds"] for c in instance["checks"]}
    if not isinstance(prediction, list):
        raise ValueError("expected a list of check IDs")
    if any(type(i) is not int or i not in costs for i in prediction):
        raise ValueError("invalid check ID")
    if len(set(prediction)) != len(prediction):
        raise ValueError("duplicate check")
    if sum(costs[i] for i in prediction) > instance["budget"]:
        raise ValueError("budget exceeded")
    return int(not set(truth).isdisjoint(prediction))
