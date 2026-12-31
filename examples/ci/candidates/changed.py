def solve(instance):
    """Prioritize checks in changed modules, preserving input order within groups."""
    order = sorted(instance["checks"], key=lambda c: not c["changed"])
    remaining = instance["budget"]
    chosen = []
    for check in order:
        if check["seconds"] <= remaining:
            chosen.append(check["id"])
            remaining -= check["seconds"]
    return chosen
