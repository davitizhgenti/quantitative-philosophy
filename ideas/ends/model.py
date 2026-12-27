"""An end is valued for itself. Everything else is valued only if it leads to one."""

def valued(serves: dict[str, set[str]], ends: set[str]) -> set[str]:
    """serves[x] = the things x helps to get. Returns everything valued: the ends, and all that leads to them."""
    out = set(ends)
    while new := {x for x, goals in serves.items() if goals & out} - out:
        out |= new
    return out

BREAD = {"wheat": {"bread"}, "bread": {"eating"}, "eating": {"staying alive"}, "sand": set()}
