from pathlib import Path
from models.omega.model import SHOP_A, SHOP_B, floor, omega
from models.routes.picture import boxes
from models.switch_price.picture import draw as switch
from tools.canvas import INK, colour, save

TITLE = "The shop has a switch price too: ω is the gap below the price"

def draw(ax, new):
    switch(ax, new=False)
    for (r, x, w, _), shop in zip(boxes(), (SHOP_A, SHOP_B)):       # nobody sells you your own baking
        f, mid = floor(*shop, "You"), x + w / 2
        ax.plot([x + 3, x + w - 3], [f, f], color=colour(new), lw=3, solid_capstyle="round", zorder=3)
        ax.annotate("", (mid, f), (mid, r.price), zorder=4, arrowprops=dict(arrowstyle="-|>", color=colour(new), lw=2.5, shrinkA=0, shrinkB=0))
        if new:
            ax.text(mid, r.price + .05, f"ω = {omega(*shop, 'You'):.2f}", ha="center", color=INK, fontsize=13)
            ax.text(mid, f - .08, f"a café pays {f:.2f}", ha="center", va="top", color=INK, fontsize=10)

if __name__ == "__main__":
    save(draw, TITLE, Path(__file__).parent)
