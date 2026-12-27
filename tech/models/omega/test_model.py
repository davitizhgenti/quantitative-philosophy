from dataclasses import replace
from pathlib import Path
import numpy as np, pytest
from hypothesis import given, strategies as st
from scipy.optimize import linprog
from models.omega.model import SHOP_A, SHOP_B, Buyer, best_placing, floor, omega
from tools.js import ask, needs_node

PAGE = Path(__file__).parents[3] / "ideas/omega/cafe.slider.html"

@st.composite
def bakers(draw):
    n = draw(st.integers(1, 5))
    return [Buyer(f"b{i}", draw(st.integers(1, 50)), draw(st.integers(1, 60))) for i in range(n)], draw(st.integers(1, 120))

def test_bread():
    assert omega(*SHOP_A, "You") == pytest.approx(0.20)
    assert omega(*SHOP_B, "You") == pytest.approx(1 / 3)
    assert omega(*SHOP_A, "Café") == pytest.approx(-0.25)        # the café would have to pay 1.50 to get Shop A's loaves

def test_nobody_else_wants_them():
    assert omega([Buyer("You", 1.50, 60)], 60, "You") == 1

def test_the_cost_of_serving_counts():
    far = [Buyer("You", 1.50, 60), Buyer("Far café", 1.60, 100, serving=0.30)]
    assert best_placing(far, 60)["You"] == 60

@given(bakers())
def test_no_other_placing_earns_more(m):
    buyers, supply = m
    lp = linprog([-b.margin for b in buyers], A_ub=[np.ones(len(buyers))], b_ub=[supply], bounds=[(0, b.most) for b in buyers])
    placed = best_placing(buyers, supply)
    assert sum(b.margin * placed[b.name] for b in buyers) == pytest.approx(-lp.fun)

@given(bakers())
def test_served_above_the_floor_and_not_below(m):
    buyers, supply = m
    f = floor(buyers, supply, "b0")
    at = lambda pays: best_placing([replace(b, pays=pays) if b.name == "b0" else b for b in buyers], supply)["b0"]
    assert at(f + 0.5) > 0
    assert f == 0 or at(f - 0.5) == 0

@given(bakers())
def test_the_sign_says_whether_it_is_served(m):
    buyers, supply = m
    for b in buyers:
        w, got = omega(buyers, supply, b.name), best_placing(buyers, supply)[b.name]
        assert w <= 1
        if w > 0: assert got > 0
        if w < 0: assert got == 0

@needs_node
def test_the_experiment_uses_the_same_formula():
    offers = [i / 20 for i in range(1, 49)]
    for c, g in zip(offers, ask(PAGE, f"{offers}.map(omegas)")):
        shops = [([buyers[0], replace(buyers[1], pays=c)], supply) for buyers, supply in (SHOP_A, SHOP_B)]
        assert g == pytest.approx([omega(*s, "You") for s in shops])
