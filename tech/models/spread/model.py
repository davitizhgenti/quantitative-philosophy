"""Buyers differ, so a market is a spread of switch prices, not one number."""
from models.routes.model import Route
from models.switch_price.model import switch_price

def spread(other_ways):
    """Each buyer's switch price for the shop, highest first. other_ways: what the next best way costs each buyer."""
    return sorted((switch_price([Route("shop", 0), Route("other", c)], 1, "shop") for c in other_ways), reverse=True)

def buying(switch_prices, price):
    """How many buy at this price: everyone whose switch price is above it."""
    return sum(p > price for p in switch_prices)

PRICE = 1.50
OTHER_WAYS = [2.00, 1.10, 1.70, 2.40, 1.30, 1.90, 1.45, 2.20]       # yours is the first
