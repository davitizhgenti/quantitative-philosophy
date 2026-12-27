"""ω is θ from the other side of the counter: how far a seller is from dropping a buyer."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Buyer:
    name: str
    pays: float
    most: float                     # the most it will take
    serving: float = 0.0            # what it costs to serve it, per loaf

    @property
    def margin(self): return self.pays - self.serving

def best_placing(buyers, supply):
    """Who gets how much. The seller serves the buyer that leaves it the most per loaf first, and nobody at a loss."""
    placed, left = {}, supply
    for b in sorted(buyers, key=lambda b: -b.margin):
        placed[b.name] = min(b.most, left) if b.margin > 0 else 0
        left -= placed[b.name]
    return placed

def floor(buyers, supply, name):
    """The margin at which the seller stops serving this buyer: what its loaves would earn elsewhere. 0 if they would be left over."""
    others = [b for b in buyers if b.name != name]
    placed = best_placing(others, supply)
    if sum(placed.values()) < supply: return 0.0
    return min(b.margin for b in others if placed[b.name] > 0)

def omega(buyers, supply, name):
    """Above 0: served. Below 0: not served. 0: about to be dropped. 1: the seller has nobody else for these loaves."""
    return 1 - floor(buyers, supply, name) / next(b.margin for b in buyers if b.name == name)

CAFE = Buyer("Café", 1.20, 100)
SHOP_A = [Buyer("You", 1.50, 60), CAFE], 60
SHOP_B = [Buyer("You", 1.80, 40), CAFE], 40
