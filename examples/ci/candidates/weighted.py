def solve(instance):
    """Rank by seconds per unit of priority, giving changed modules fourfold weight."""
    def priority_cost(check):
        return check["seconds"] / (4 if check["changed"] else 1)

    remaining = instance["budget"]
    chosen = []
    for check in sorted(instance["checks"], key=priority_cost):
        if check["seconds"] <= remaining:
            chosen.append(check["id"])
            remaining -= check["seconds"]
    return chosen
