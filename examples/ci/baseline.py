def solve(instance):
    """Scan checks in input order, skipping any that no longer fit."""
    remaining = instance["budget"]
    chosen = []
    for check in instance["checks"]:
        if check["seconds"] <= remaining:
            chosen.append(check["id"])
            remaining -= check["seconds"]
    return chosen
