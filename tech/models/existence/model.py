"""Everything there is belongs to one whole. A thing is in it or it isn't."""

WHOLE = frozenset({"me", "a rock", "the number 7", "yesterday", "last night's dream", "the price of bread", "the idea of a unicorn"})
ASKED = ["a rock", "the number 7", "yesterday", "last night's dream", "the price of bread", "the idea of a unicorn", "a unicorn", "a frog in this cake"]

def is_in(thing, whole=WHOLE): return thing in whole

def believe(thing, whole=WHOLE):
    """The whole once someone believes in the thing: one belief more, and nothing else."""
    return whole | {f"the belief in {thing}"}
