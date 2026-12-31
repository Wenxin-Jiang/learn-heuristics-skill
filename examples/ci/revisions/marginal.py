def solve(instance):
    """Trade off coverage and depth by discounting tests of the same module."""
    checks = instance["checks"]
    remaining = instance["budget"]
    residual = {}
    chosen = []

    def value(c):
        # Longer checks may catch more, but only count the benefit still available.
        reach = min(1, 0.2 + c["seconds"] / 20)
        weight = 6 if c["changed"] else 1
        return weight * residual.get(c["module"], 1) * reach / c["seconds"]

    while True:
        options = [c for c in checks if c["id"] not in chosen and c["seconds"] <= remaining]
        if not options:
            return chosen
        best = max(options, key=value)
        chosen.append(best["id"])
        remaining -= best["seconds"]
        module = best["module"]
        residual[module] = residual.get(module, 1) * max(0, 0.8 - best["seconds"] / 20)
