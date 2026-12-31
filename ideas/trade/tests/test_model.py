from pathlib import Path
from hypothesis import given, strategies as st
from models.trade.model import BAKER, TRADES, YOU, buy
from tools.js import ask, needs_node

PAGE = Path(__file__).parents[1] / "experiments/buy_bread.html"
loaves, price = st.integers(0, 10), st.integers(1, 5)

def test_buying_three_loaves():
    assert buy(3, 2) == ({"coins": 14, "loaves": 3}, {"coins": 11, "loaves": 7})

def test_something_is_always_given_on_both_sides():
    assert all(t.gives and t.returns for t in TRADES)

@given(loaves, price)
def test_nothing_is_made_or_lost(n, p):
    you, baker = buy(n, p)
    for k in YOU: assert you[k] + baker[k] == YOU[k] + BAKER[k] and min(you[k], baker[k]) >= 0

@given(loaves, price)
def test_nobody_gets_without_giving(n, p):
    you, baker = buy(n, p)
    assert (you["loaves"] > YOU["loaves"]) == (you["coins"] < YOU["coins"]) == (baker["coins"] > BAKER["coins"])

@needs_node
def test_the_experiment_trades_the_same():
    cases = [[n, p] for n in range(11) for p in range(1, 6)]
    want = [[[x["coins"], x["loaves"]] for x in buy(*c)] for c in cases]
    assert ask(PAGE, f"{cases}.map(c => buy(...c))") == want
