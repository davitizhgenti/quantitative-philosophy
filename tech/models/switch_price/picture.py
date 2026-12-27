from pathlib import Path
from models.routes.model import BREAD, NEED
from models.routes.picture import boxes, draw as routes
from models.switch_price.model import switch_price
from tools.canvas import INK, colour, save

TITLE = "Each way has a price at which you'd switch"

def draw(ax, new):
    routes(ax, new=False)
    for r, x, w, used in boxes():
        p = switch_price(BREAD, NEED, r.name)
        ax.plot([x + 3, x + w - 3], [p, p], color=colour(new), lw=3, solid_capstyle="round", zorder=3)
        if new:
            up = p > r.price
            ax.text(x + w / 2, p + (.06 if up else -.08), f"{'leave' if used else 'start'} at {p:.2f}", ha="center", va="bottom" if up else "top", color=INK)

if __name__ == "__main__":
    save(draw, TITLE, Path(__file__).parent)
