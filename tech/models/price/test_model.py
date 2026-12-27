from pathlib import Path
from hypothesis import given, strategies as st
from models.price.model import FLOORS, price_range
from models.spread.model import OTHER_WAYS, PRICE, buying, spread
from tools.js import ask, needs_node

many = st.lists(st.integers(1, 60), min_size=1, max_size=12)

def test_bread():
    n, low, high = price_range(spread(OTHER_WAYS), FLOORS)
    assert (n, low, high) == (5, 1.45, 1.60) and low < PRICE < high

def test_one_buyer_and_one_seller():
    assert price_range([2.00], [1.20]) == (1, 1.20, 2.00)       # you and Shop A: anywhere from 1.20 to 2.00
    assert price_range([1.00], [1.20]) is None

@given(many, many)
def test_inside_the_range_buyers_match_sellers_and_outside_they_do_not(ps, fs):
    r = price_range(ps, fs)
    selling = lambda price: sum(f < price for f in fs)
    if r is None:
        assert max(ps) <= min(fs)
        return
    n, low, high = r
    assert low <= high
    if low < high:
        mid = (low + high) / 2
        assert buying(ps, mid) == selling(mid) == n
    assert buying(ps, high + .5) < selling(high + .5) or buying(ps, high + .5) < n
    assert buying(ps, low - .5) > selling(low - .5) or selling(low - .5) < n

@given(many, many, st.integers(1, 20))
def test_if_every_buyer_values_it_more_the_range_never_falls(ps, fs, rise):
    before, after = price_range(ps, fs), price_range([p + rise for p in ps], fs)
    if before: assert after[1] >= before[1] and after[2] >= before[2]

@needs_node
def test_the_slider_counts_the_same():
    prices = [round(.5 + i * .05, 2) for i in range(45)]
    b, s, got = ask(Path(__file__).parents[3] / "ideas/price/price.slider.html", f"[BUYERS, SELLERS, {prices}.map(count)]")
    assert b == spread(OTHER_WAYS) and s == sorted(FLOORS)
    assert got == [[buying(b, p), sum(f < p for f in s)] for p in prices]
