from pathlib import Path
from tools.canvas import INK, SOFT, colour, save

TITLE = "You need 100 loaves a week to stay alive"

def draw(ax, new):
    ax.plot([100, 100], [0, 2.38], color=colour(new), lw=2, ls=(0, (4, 3)), zorder=1)
    if new:
        ax.annotate("", (100, .22), (0, .22), arrowprops=dict(arrowstyle="<->", color=colour(new), lw=2))
        ax.text(50, .3, "what you need", ha="center", color=INK)
        ax.text(50, 1.35, "Bread has no value of its own.\nIt has value because you need it to live.", ha="center", color=SOFT)

if __name__ == "__main__":
    save(draw, TITLE, Path(__file__).parent)
