"""Schedule indivisible jobs, all ready at time zero, on three equal workers."""

def solve(jobs):
    """Return three lists of zero-based job indices for nonnegative durations.

    Search exactly through 12 jobs. Use longest-first greedy above that size.
    """
    order = sorted(range(len(jobs)), key=jobs.__getitem__, reverse=True)
    loads = [0, 0, 0]
    workers = [[], [], []]
    if len(order) > 12:
        for i in order:
            w = loads.index(min(loads))
            workers[w].append(i)
            loads[w] += jobs[i]
        return workers

    best = float("inf")
    answer = None

    def search(k):
        nonlocal best, answer
        if k == len(order):
            if max(loads) >= best:
                return
            best = max(loads)
            answer = [row.copy() for row in workers]
            return
        i = order[k]
        seen = set()
        for w in sorted(range(3), key=loads.__getitem__):
            if loads[w] in seen or loads[w] + jobs[i] >= best:
                continue
            seen.add(loads[w])
            workers[w].append(i)
            old = loads[w]
            loads[w] += jobs[i]
            search(k + 1)
            loads[w] = old
            workers[w].pop()

    search(0)
    return answer
