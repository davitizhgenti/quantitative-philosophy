"""θ = 1 - price / p*: how far the buyer is from switching."""
from models.switch_price.model import switch_price

def theta(routes, need, name, miss=0.0):
    """Above 0: in use. Below 0: not in use. 0: about to switch. 1: no price would make the valuer leave."""
    cost = next(r.cost(miss) for r in routes if r.name == name)
    return 1 - cost / switch_price(routes, need, name, miss)
