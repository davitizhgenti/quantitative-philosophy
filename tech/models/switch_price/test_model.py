from dataclasses import replace
from pathlib import Path
from math import inf, isinf
from hypothesis import given, strategies as st
from models.routes.model import BREAD, NEED, Route, best_mix
from models.routes.strategies import markets
from models.switch_price.model import switch_price
from tools.js import ask, needs_node

PAGE = Path(__file__).parents[3] / "ideas/switch_price/leaving.slider.html"

def at(routes, name, price):
    return [replace(r, price=price) if r.name == name else r for r in routes]

def test_bread():
    assert [switch_price(BREAD, NEED, r.name) for r in BREAD] == [2.00, 2.00, 1.80]

def test_nothing_can_replace_it():
    assert switch_price([Route("only", 5)], 10, "only") == inf

@given(markets(), st.data())
def test_used_below_and_not_above(m, data):
    """The defining property: just below p* the route is used, just above it is not."""
    routes, need = m
    name = data.draw(st.sampled_from([r.name for r in routes]))
    p = switch_price(routes, need, name)
    if isinf(p):
        assert best_mix(at(routes, name, 10**6), need)[name] > 0
    else:
        assert best_mix(at(routes, name, p - 0.5), need)[name] > 0
        assert best_mix(at(routes, name, p + 0.5), need)[name] == 0

@given(markets(), st.integers(1, 50))
def test_own_price_does_not_move_it(m, price):
    routes, need = m
    assert switch_price(routes, need, "r0") == switch_price(at(routes, "r0", price), need, "r0")

@given(markets(), st.integers(1, 20))
def test_a_dearer_rival_never_lowers_it(m, rise):
    routes, need = m
    dearer = at(routes, "r1", routes[1].price + rise)
    assert switch_price(dearer, need, "r0") >= switch_price(routes, need, "r0")

@needs_node
def test_the_experiment_uses_the_same_rule():
    cases = [(round(1.02 + .05 * i, 2), most) for i in range(30) for most in range(0, 121, 10)]      # .02: never exactly at a tie
    for (price, most), (n, p) in zip(cases, ask(PAGE, f"{[list(c) for c in cases]}.map(c => [bought(...c), pstar(c[1])])")):
        routes = [replace(BREAD[0], price=price), replace(BREAD[1], most=most), BREAD[2]]
        assert n == best_mix(routes, NEED)["Shop A"] and p == switch_price(routes, NEED, "Shop A")
