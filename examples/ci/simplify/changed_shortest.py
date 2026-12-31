def solve(instance):
    """Try changed modules first, using shorter checks first within each group."""
    remaining = instance["budget"]
    chosen = []
    for c in sorted(instance["checks"], key=lambda c: (not c["changed"], c["seconds"])):
        if c["seconds"] <= remaining:
            chosen.append(c["id"])
            remaining -= c["seconds"]
    return chosen
