import random
from dataclasses import replace
from pathlib import Path
import pytest
from hypothesis import given, strategies as st
from models.routes.model import BREAD, NEED, Route, best_mix
from models.routes.strategies import markets
from models.theta.model import theta
from tools.js import ask, needs_node

def test_bread():
    assert [round(theta(BREAD, NEED, r.name), 2) for r in BREAD] == [0.25, 0.10, -0.11]

def test_nothing_can_replace_it():
    assert theta([Route("only", 5)], 10, "only") == 1

@given(markets())
def test_the_sign_says_whether_it_is_used(m):
    routes, need = m
    mix = best_mix(routes, need)
    for r in routes:
        t = theta(routes, need, r.name)
        assert t <= 1
        if t > 0: assert mix[r.name] > 0
        if t < 0: assert mix[r.name] == 0

@given(markets(), st.integers(2, 1000))
def test_the_currency_does_not_matter(m, rate):
    routes, need = m
    other = [replace(r, price=r.price * rate) for r in routes]
    for r in routes:
        assert theta(routes, need, r.name) == pytest.approx(theta(other, need, r.name))

@needs_node
def test_the_sliders_compute_the_same_numbers():
    rng, cases = random.Random(0), []
    for _ in range(300):
        routes = [Route("a", rng.randint(1, 60), 60), Route("b", rng.randint(1, 60), 40), Route("home", rng.randint(1, 60))]
        cases.append(([r.price for r in routes], [theta(routes, NEED, r.name) for r in routes]))
    got = ask(Path(__file__).parents[3] / "ideas/theta/prices.slider.html", f"{[c[0] for c in cases]}.map(p => thetas(p).map(x => x.theta))")
    for g, (_, want) in zip(got, cases): assert g == pytest.approx(want)
