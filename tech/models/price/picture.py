from pathlib import Path
from models.price.model import FLOORS, price_range
from models.spread.model import OTHER_WAYS, spread
from models.spread.picture import draw as buyers
from tools.canvas import INK, SOFT, colour, save

TITLE = "The price has to fall between the two sides"

def draw(ax, new):
    n, low, high = price_range(spread(OTHER_WAYS), FLOORS)
    ax.axhspan(low, high, xmax=8 / 9, color=colour(new), alpha=.18, lw=0, zorder=0)
    buyers(ax, new=False)
    for i, f in enumerate(sorted(FLOORS)):
        ax.plot([i + .12, i + .88], [f, f], color=colour(new), lw=3, ls=(0, (1.6, .9)), zorder=3)
    if new:
        ax.text(8.05, low - .03, f"{low:.2f}", va="center", color=INK); ax.text(8.05, high + .03, f"{high:.2f}", va="center", color=INK)
        ax.text(.1, .62, "dashed: the lowest each seller would take", color=INK, fontsize=10)
        ax.text(.1, 2.5, "grey: the most each buyer would pay", color=SOFT, fontsize=10, va="bottom")
        ax.text(2.5, .2, "five trades help both sides", ha="center", color=SOFT); ax.text(6.5, .2, "here none would", ha="center", color=SOFT)

if __name__ == "__main__":
    save(draw, TITLE, Path(__file__).parent, people=True)
