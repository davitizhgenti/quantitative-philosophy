"""A need can be met by several routes. The valuer takes the cheapest first."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Route:
    name: str
    price: float
    most: float = float("inf")      # the most it can supply
    fails: float = 0.0              # how often it fails, 0 to 1

    def cost(self, miss=0.0):
        """Price, plus how often it fails times what a missed unit is worth to the valuer now."""
        return self.price + self.fails * miss

def best_mix(routes, need, miss=0.0):
    """How much to take from each route, or None if together they can't meet the need."""
    mix, left = {}, need
    for r in sorted(routes, key=lambda r: r.cost(miss)):
        mix[r.name] = min(r.most, left)
        left -= mix[r.name]
    return None if left > 0 else mix

NEED = 100
BREAD = [Route("Shop A", 1.50, 60), Route("Shop B", 1.80, 40), Route("Home", 2.00)]
