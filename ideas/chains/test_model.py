import pytest
from hypothesis import given, strategies as st
from ideas.chains.model import MILLS, reaches_you, shops
from ideas.routes.model import BREAD, NEED, Route
from ideas.switch_price.model import switch_price

rises = st.floats(0, 3)
ONE_MILL = [MILLS[0], Route("Mill 2", 99)]               # Shop A has nowhere else to go

def test_bread():
    assert shops(0) == BREAD
    assert reaches_you(0.10) == pytest.approx(6)         # 60 loaves, 0.10 each
    assert reaches_you(0.50) == pytest.approx(12)        # stopped at 0.20: Shop A switched mills

def test_if_the_shop_cannot_switch_you_do():
    stop = switch_price(BREAD, NEED, "Shop A") - BREAD[0].price
    assert reaches_you(stop, ONE_MILL) == pytest.approx(60 * 0.50)
    assert reaches_you(stop + 1, ONE_MILL) == pytest.approx(60 * 0.50)

@given(rises)
def test_it_passes_on_in_full_until_someone_switches(rise):
    stop = switch_price(MILLS, 1, "Mill 1") - MILLS[0].price
    assert reaches_you(rise) == pytest.approx(60 * min(rise, stop))

@given(rises, rises, st.floats(1, 5))
def test_never_more_than_flow_times_change_and_never_falling(a, b, second_mill):
    mills = [MILLS[0], Route("Mill 2", second_mill)]
    low, high = sorted((a, b))
    assert -1e-9 <= reaches_you(low, mills) <= 60 * low + 1e-9
    assert reaches_you(low, mills) <= reaches_you(high, mills) + 1e-9
