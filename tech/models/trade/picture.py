from pathlib import Path
from models.existence.picture import draw as existence
from models.trade.model import TRADES
from tools.canvas import INK, SOFT, colour, save

TITLE = "Something is always given for something"
PLACES = {"you": (14, 44), "the air": (50, 44), "a tree": (86, 44), "the baker": (14, 11)}

def draw(ax, new):
    existence(ax, new=False)
    def arrow(a, b): ax.annotate("", b, a, arrowprops=dict(arrowstyle="-|>,head_width=.35,head_length=.7", color=colour(new), lw=2.5, shrinkA=0, shrinkB=0))
    for t in TRADES:
        (x, y), (u, v) = PLACES[t.one], PLACES[t.other]
        if y == v:
            arrow((x + 9, y + 2.5), (u - 9, y + 2.5)); arrow((u - 9, y - 2.5), (x + 9, y - 2.5))
            words = [((x + u) / 2, y + 6, t.gives, "center"), ((x + u) / 2, y - 6, t.returns, "center")]
        else:
            arrow((x - 2.5, y - 5), (x - 2.5, v + 5)); arrow((x + 2.5, v + 5), (x + 2.5, y - 5))
            words = [(x - 4.5, (y + v) / 2, t.gives, "right"), (x + 4.5, (y + v) / 2, t.returns, "left")]
        if new:
            for a, b, word, side in words: ax.text(a, b, word, ha=side, va="center", color=SOFT)
    for name, (x, y) in PLACES.items(): ax.text(x, y, name, ha="center", va="center", color=INK, fontsize=12)

if __name__ == "__main__":
    save(draw, TITLE, Path(__file__).parent, frame=True)
