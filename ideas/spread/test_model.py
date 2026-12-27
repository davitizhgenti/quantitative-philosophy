from hypothesis import given, strategies as st
from ideas.routes.model import Route, best_mix
from ideas.spread.model import OTHER_WAYS, PRICE, buying, spread

costs = st.lists(st.integers(1, 100), min_size=1, max_size=30)

def test_bread():
    s = spread(OTHER_WAYS)
    assert s == [2.40, 2.20, 2.00, 1.90, 1.70, 1.45, 1.30, 1.10]
    assert buying(s, PRICE) == 5

@given(costs, st.integers(0, 100))
def test_the_count_matches_what_each_buyer_chooses(ways, whole):
    price = whole + 0.5                                             # between whole numbers, so nobody is undecided
    chose = sum(best_mix([Route("shop", price), Route("other", c)], 1)["shop"] for c in ways)
    assert buying(spread(ways), price) == chose

@given(costs, st.integers(0, 100), st.integers(1, 20))
def test_a_rise_loses_exactly_the_buyers_it_passes(ways, price, rise):
    s = spread(ways)
    assert buying(s, price) - buying(s, price + rise) == sum(price < p <= price + rise for p in s)

def test_two_markets_with_one_average_can_react_differently():
    """Same average switch price, same price, same rise. Only the spread tells them apart."""
    tight, wide = [2.0] * 4, [1.4, 1.6, 2.4, 2.6]
    assert sum(tight) == sum(wide)
    assert [buying(tight, 1.3) - buying(tight, 1.7), buying(wide, 1.3) - buying(wide, 1.7)] == [0, 2]
