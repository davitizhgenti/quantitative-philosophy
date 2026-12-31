"""Every action is a trade: something is always given for something, and only passed on."""
from typing import NamedTuple

class Trade(NamedTuple):
    one: str
    gives: str
    other: str
    returns: str

TRADES = [Trade("you", "CO2", "the air", "oxygen"), Trade("the air", "CO2", "a tree", "oxygen"), Trade("you", "money", "the baker", "bread")]
YOU, BAKER = {"coins": 20, "loaves": 0}, {"coins": 5, "loaves": 10}

def buy(loaves, price, you=YOU, baker=BAKER):
    """What both have after you buy this many loaves, or as many as you can pay for."""
    n = min(loaves, baker["loaves"], you["coins"] // price)
    move = lambda who, sign: {"coins": who["coins"] - sign * n * price, "loaves": who["loaves"] + sign * n}
    return move(you, 1), move(baker, -1)
