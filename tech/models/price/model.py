"""A price lies between the buyers' switch prices and the sellers' floors."""

def price_range(switch_prices, floors):
    """(trades, lowest, highest): the prices at which as many want to buy as to sell. None if no trade helps both sides.
    One loaf each. The best-placed buyers and sellers trade first."""
    buyers, sellers = sorted(switch_prices, reverse=True), sorted(floors)
    n = sum(p > f for p, f in zip(buyers, sellers))
    if n == 0: return None
    lowest = max([sellers[n - 1], *buyers[n:n + 1]])        # dearer than the last seller's floor, too dear for the next buyer
    highest = min([buyers[n - 1], *sellers[n:n + 1]])       # below the last buyer's switch price, too cheap for the next seller
    return n, lowest, highest

FLOORS = [1.20, 0.80, 1.80, 0.95, 1.35, 2.00, 1.10, 1.60]   # Shop A's is the first
