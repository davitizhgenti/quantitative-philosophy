"""A thing is any part of existence, up to all of it. Here existence is a small world of twelve grains."""

WORLD = frozenset(range(12))

def is_thing(part, world=WORLD): return bool(part) and part <= world     # some of it or all of it, but not nothing

def groups(grains):
    """How many different groups you can pick from this many grains: any one, any two, ... or all of them."""
    return 2 ** grains - 1
