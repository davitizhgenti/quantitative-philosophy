"""Cause and effect with nothing left to chance: Conway's Game of Life. A cell's next state follows from what is around it now."""
from collections import Counter

WIDE, HIGH = 24, 12
START = frozenset({(2, 1), (3, 2), (1, 3), (2, 3), (3, 3), (12, 5), (13, 5), (14, 5), (18, 7), (19, 7), (18, 8), (19, 8)})

def step(alive, wide=WIDE, high=HIGH):
    """One moment later. Three neighbours bring a cell to life, and two or three keep it alive. The edges join up."""
    near = Counter(((x + a) % wide, (y + b) % high) for x, y in alive for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b)
    return frozenset(c for c, n in near.items() if n == 3 or (n == 2 and c in alive))

def later(alive, moments):
    for _ in range(moments): alive = step(alive)
    return alive
