def solve(instance):
    """Prefer modules checked fewer times, then apply the existing weighted order."""
    pool = list(instance["checks"])
    budget = instance["budget"]
    seen = {}
    chosen = []

    def priority(c):
        return seen.get(c["module"], 0), c["seconds"] / (4 if c["changed"] else 1)

    while pool:
        check = min(pool, key=priority)
        pool.remove(check)
        if check["seconds"] <= budget:
            chosen.append(check["id"])
            budget -= check["seconds"]
            module = check["module"]
            seen[module] = seen.get(module, 0) + 1
    return chosen
