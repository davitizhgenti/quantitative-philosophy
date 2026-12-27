"""Random bread markets for the tests. Whole numbers, so nothing hangs on rounding."""
from hypothesis import strategies as st
from models.routes.model import Route

@st.composite
def markets(draw, home=True):
    """2 to 5 shops with limits, a need, and (if home) one route without a limit, so the need can always be met."""
    n = draw(st.integers(2, 5))
    shops = [Route(f"r{i}", draw(st.integers(1, 50)), draw(st.integers(1, 60))) for i in range(n)]
    if home:
        shops.append(Route("home", draw(st.integers(1, 50))))
    return shops, draw(st.integers(1, 120))
