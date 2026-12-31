def solve(instance):
    """Run the largest possible number of checks."""
    order = sorted(instance["checks"], key=lambda c: c["seconds"])
    remaining = instance["budget"]
    chosen = []
    for check in order:
        if check["seconds"] <= remaining:
            chosen.append(check["id"])
            remaining -= check["seconds"]
    return chosen
