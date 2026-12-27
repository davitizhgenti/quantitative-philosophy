"""A change passes along a chain until some valuer switches route."""
from models.routes.model import BREAD, NEED, Route, best_mix

OVEN = 0.50                                              # Shop A's cost per loaf besides flour
MILLS = [Route("Mill 1", 1.00), Route("Mill 2", 1.20)]   # flour for one loaf

def flour(rise, mills=MILLS):
    """What flour costs Shop A when Mill 1 charges `rise` more. It buys from the cheaper mill."""
    first, *rest = mills
    return min(first.price + rise, *(m.price for m in rest))

def shops(rise, mills=MILLS):
    """The bread shops you face, if Shop A passes its cost of flour on."""
    a, *rest = BREAD
    return [Route(a.name, OVEN + flour(rise, mills), a.most), *rest]

def bill(routes, need=NEED):
    mix = best_mix(routes, need)
    return sum(r.price * mix[r.name] for r in routes)

def reaches_you(rise, mills=MILLS):
    """How much more your bread costs you a week when Mill 1 charges `rise` more."""
    return bill(shops(rise, mills)) - bill(shops(0, mills))
