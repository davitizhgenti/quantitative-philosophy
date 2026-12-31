from pathlib import Path
from matplotlib.patches import Rectangle
from models.existence.model import is_in
from tools.canvas import INK, OLD, SOFT, colour, save

TITLE = "Everything there is, in one whole"
PLACES = {"a rock": (13, 44), "the number 7": (40, 47), "yesterday": (58, 36), "last night's dream": (22, 29), "me": (46, 22), "the idea of a unicorn": (22, 11), "a unicorn": (86, 11)}

def draw(ax, new):
    ax.add_patch(Rectangle((1, 1), 69 if new else 98, 56, fill=False, edgecolor=colour(new), lw=2.5))
    if not new: return
    for thing, (x, y) in PLACES.items():
        inside = is_in(thing)
        ax.text(x, y, thing, ha="center", va="center", color=INK if inside else SOFT, bbox=None if inside else dict(boxstyle="square,pad=.6", facecolor="white", edgecolor=OLD, ls="--"))
    ax.text(86, 4, "not there", ha="center", color=SOFT)

if __name__ == "__main__":
    save(draw, TITLE, Path(__file__).parent, frame=True)
