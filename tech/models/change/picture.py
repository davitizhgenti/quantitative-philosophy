from pathlib import Path
from matplotlib.patches import Rectangle
from models.change.model import later
from models.existence.picture import draw as existence
from tools.canvas import INK, OLD, SOFT, colour, save

TITLE = "Each moment follows from the one before"
GLIDER, SIZE, CELL = frozenset({(1, 0), (2, 1), (0, 2), (1, 2), (2, 2)}), 5, 5

def draw(ax, new):
    existence(ax, new=False)
    for n, left in enumerate((7, 37.5, 68)):
        now = later(GLIDER, n); before = later(GLIDER, n - 1) if n else now
        for x in range(SIZE):
            for y in range(SIZE):
                face = "white" if (x, y) not in now else colour(new) if (x, y) not in before else OLD
                ax.add_patch(Rectangle((left + x * CELL, 41 - y * CELL), CELL, CELL, facecolor=face, edgecolor=OLD, lw=1))
        if not new: continue
        ax.text(left + 12.5, 14, ("now", "a moment later", "and later")[n], ha="center", color=INK)
        if n: ax.annotate("", (left - .8, 33.5), (left - 4.7, 33.5), arrowprops=dict(arrowstyle="-|>", color=SOFT, shrinkA=0, shrinkB=0))
    if new: ax.text(50, 7, "In colour: what just appeared, because of what was around it", ha="center", color=SOFT)

if __name__ == "__main__":
    save(draw, TITLE, Path(__file__).parent, frame=True)
