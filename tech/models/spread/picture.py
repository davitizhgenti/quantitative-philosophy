from pathlib import Path
from models.spread.model import OTHER_WAYS, PRICE, spread
from tools.canvas import INK, OLD, SOFT, colour, save

TITLE = "Step back: eight buyers, eight switch prices, one price"
YOU = OTHER_WAYS[0]

def draw(ax, new):
    ax.plot([0, 8], [PRICE, PRICE], color=OLD, lw=2, zorder=1)
    if new: ax.text(8.05, PRICE, f"price\n{PRICE:.2f}", va="center", color=INK)
    for i, p in enumerate(spread(OTHER_WAYS)):
        c = colour(new and p != YOU)
        ax.plot([i + .12, i + .88], [p, p], color=c, lw=3, solid_capstyle="round", zorder=3)
        ax.annotate("", (i + .5, p), (i + .5, PRICE), zorder=2, arrowprops=dict(arrowstyle="-|>", color=c, lw=2, shrinkA=0, shrinkB=0, mutation_scale=9))
        if new:
            ax.text(i + .5, max(p, PRICE) + .05, f"{p:.2f}" + ("\nyou" if p == YOU else ""), ha="center", color=INK, fontsize=10, linespacing=1.2)
    if new:
        ax.text(2.5, .75, "these five buy", ha="center", color=SOFT); ax.text(6.5, .75, "these three don't", ha="center", color=SOFT)

if __name__ == "__main__":
    save(draw, TITLE, Path(__file__).parent, people=True)
