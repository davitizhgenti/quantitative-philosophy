from pathlib import Path
from matplotlib.patches import Rectangle
from models.chains.model import reaches_you, shops
from models.routes.picture import boxes
from models.switch_price.picture import draw as switch
from tools.canvas import INK, colour, save

TITLE = "Flour rises by 0.50, but only 0.20 reaches you"
RISE = 0.50

def draw(ax, new):
    switch(ax, new=False)
    (a, x, w, _), after = next(boxes()), shops(RISE)[0].price
    ax.add_patch(Rectangle((x + .5, a.price), w - 1, after - a.price, facecolor=colour(new), alpha=.35, lw=0))
    ax.add_patch(Rectangle((x + .5, a.price), w - 1, RISE, fill=False, edgecolor=colour(new), lw=1.5, ls=(0, (2, 3)), zorder=2))
    if new:
        ax.text(x + w / 2, (a.price + after) / 2, f"bread + {after - a.price:.2f}", ha="center", va="center", color=INK)
        ax.text(x + w / 2, after + .15, "stopped: Shop A changed mills", ha="center", va="center", color=INK, fontsize=10)
        ax.text(x + w / 2, .8, f"you pay {reaches_you(RISE):.0f} more a week", ha="center", color=INK)

if __name__ == "__main__":
    save(draw, TITLE, Path(__file__).parent)
