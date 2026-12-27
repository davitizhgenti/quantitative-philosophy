from pathlib import Path
from matplotlib.patches import Rectangle
from models.ends.picture import draw as ends
from models.routes.model import BREAD, NEED, best_mix
from tools.canvas import INK, SOFT, colour, save

TITLE = "There are three ways to get them; you take the cheapest first"
SHOWN = {"Home": 48}       # home has no limit, so its box is cut off here

def boxes():
    """(route, left edge, width, in use?) for each route, cheapest first."""
    mix, x = best_mix(BREAD, NEED), 0
    for r in BREAD:
        w = SHOWN.get(r.name, r.most)
        yield r, x, w, mix[r.name] > 0
        x += w

def draw(ax, new):
    ends(ax, new=False)
    c = colour(new)
    for r, x, w, used in boxes():
        ax.add_patch(Rectangle((x + .5, 0), w - 1, r.price, facecolor=c if used else "white", alpha=.22 if used else 1, zorder=0))
        ax.add_patch(Rectangle((x + .5, 0), w - 1, r.price, fill=False, edgecolor=c, lw=2, ls="-" if used else (0, (4, 3))))
        ax.text(x + w / 2, .16, r.name.replace("Home", "Bake at home"), ha="center", color=INK, fontsize=10)
        if new:
            ax.text(x + w / 2, r.price + .06, f"{r.price:.2f}", ha="center", color=INK)
            ax.text(x + w / 2, r.price / 2, f"buy {r.most:.0f}" if used else "not used", ha="center", color=SOFT)

if __name__ == "__main__":
    save(draw, TITLE, Path(__file__).parent)
