from dataclasses import replace
from pathlib import Path
import numpy as np
from hypothesis import given, strategies as st
from scipy.optimize import linprog
from models.routes.model import BREAD, NEED, Route, best_mix
from models.routes.strategies import markets
from tools.js import ask, needs_node

PAGE = Path(__file__).parents[3] / "ideas/routes/risky_shop.slider.html"

def total(routes, mix):
    return sum(r.cost() * mix[r.name] for r in routes)

def test_bread():
    mix = best_mix(BREAD, NEED)
    assert mix == {"Shop A": 60, "Shop B": 40, "Home": 0}
    assert abs(total(BREAD, mix) - 162) < 1e-9

def test_trust_counts():
    """A cheap shop that often fails can lose to a dearer one that never does."""
    risky, safe = Route("risky", 1.50, fails=0.2), Route("safe", 1.80)
    assert best_mix([risky, safe], 10, miss=1)["risky"] == 10
    assert best_mix([risky, safe], 10, miss=3)["safe"] == 10

@given(markets(home=False))
def test_no_other_mix_is_cheaper(m):
    """Checked against a separate solver (linear programming)."""
    routes, need = m
    mix = best_mix(routes, need)
    lp = linprog([r.price for r in routes], A_eq=[np.ones(len(routes))], b_eq=[need], bounds=[(0, r.most) for r in routes])
    assert (mix is not None) == lp.success
    if mix:
        assert sum(mix.values()) == need and abs(total(routes, mix) - lp.fun) < 1e-6

@needs_node
def test_the_experiment_uses_the_same_rule():
    cases = [(f / 100, m / 7) for f in range(0, 51, 5) for m in range(1, 36, 4)]
    for (f, m), g in zip(cases, ask(PAGE, f"{[list(c) for c in cases]}.map(c => mix(...c).take)")):
        want = best_mix([replace(BREAD[0], fails=f), *BREAD[1:]], NEED, m)
        assert g == [want[r.name] for r in BREAD]
