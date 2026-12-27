from pathlib import Path
from ideas.routes.model import BREAD, NEED
from ideas.routes.picture import boxes
from ideas.switch_price.model import switch_price
from ideas.switch_price.picture import draw as switch
from ideas.theta.model import theta
from tools.canvas import INK, colour, save

TITLE = "θ is the gap between the price and the switch price"

def draw(ax, new):
    switch(ax, new=False)
    for r, x, w, _ in boxes():
        p, mid = switch_price(BREAD, NEED, r.name), x + w / 2
        ax.annotate("", (mid, p), (mid, r.price), zorder=4, arrowprops=dict(arrowstyle="-|>", color=colour(new), lw=2.5, shrinkA=0, shrinkB=0))
        if new:
            ax.text(mid, max(p, r.price) + .08, f"θ = {theta(BREAD, NEED, r.name):.2f}".replace("-", "−"), ha="center", color=INK, fontsize=13)

if __name__ == "__main__":
    save(draw, TITLE, Path(__file__).parent)
