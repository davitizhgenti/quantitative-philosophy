"""The switch price p*: take a route away, and ask what the dearest unit you'd then buy costs."""
from models.routes.model import best_mix

def switch_price(routes, need, name, miss=0.0):
    """The cost at which the valuer stops using the route, or starts to. Infinite if nothing can replace it."""
    others = [r for r in routes if r.name != name]
    mix = best_mix(others, need, miss)
    if mix is None:
        return float("inf")
    return max(r.cost(miss) for r in others if mix[r.name] > 0)
