from pathlib import Path
from matplotlib.patches import Circle, Ellipse, Rectangle
from models.existence.picture import draw as existence
from tools.canvas import INK, SOFT, colour, save

TITLE = "Any part of existence is a thing, and so is all of it"
GRAINS = [(12, 20), (17, 20), (22, 20), (14.5, 24.5), (19.5, 24.5), (17, 29), (33, 20), (40, 24), (47, 19), (44, 29), (35, 30), (52, 25)]
LINES = [((52, 25), 5, 6, "a grain", (59, 25)), ((17, 23), 20, 18, "a pile", (17, 35)), ((33.5, 26), 62, 36, "a beach", (33, 48))]

def draw(ax, new):
    existence(ax, new=False)
    for x, y in GRAINS: ax.add_patch(Circle((x, y), 1.6, facecolor="white", edgecolor=SOFT, lw=1))
    for at, w, h, name, (x, y) in LINES:
        ax.add_patch(Ellipse(at, w, h, fill=False, edgecolor=colour(new), lw=2))
        if new: ax.text(x, y, name, ha="center" if name != "a grain" else "center", va="center", color=INK, fontsize=10 if name == "a grain" else 11)
    ax.add_patch(Rectangle((1, 1), 98, 56, fill=False, edgecolor=colour(new), lw=2))
    if new: ax.text(4, 53, "existence", va="center", color=INK)
    ax.add_patch(Ellipse((84, 28), 16, 24, fill=False, edgecolor=colour(new), lw=2))
    if new: ax.text(84, 28, "you", ha="center", va="center", color=INK)

if __name__ == "__main__":
    save(draw, TITLE, Path(__file__).parent, frame=True)
