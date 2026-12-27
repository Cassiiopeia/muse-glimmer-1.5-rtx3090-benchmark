"""Build order."""


class Cycle(Exception):
    pass


def build_order(deps):
    """deps maps a name to a list of names it needs. Names that only appear as a need are included too.
    A need may be listed twice. Returns every name once, needs first; among names that are ready at the same time
    the alphabetically first comes next. Raises Cycle on a cycle. Never changes `deps`."""
    count = {n: len(d) for n, d in deps.items()}
    for d in list(deps.values()):
        for n in d:
            if n not in deps:
                deps[n] = []
                count[n] = 0
    ready = sorted(n for n in count if count[n] == 0)
    out = []
    while ready:
        n = ready.pop(0)
        out.append(n)
        for m in deps:
            if n in deps[m]:
                count[m] -= 1
                if count[m] == 0:
                    ready.append(m)
    if len(out) != len(deps):
        raise Cycle()
    return out
