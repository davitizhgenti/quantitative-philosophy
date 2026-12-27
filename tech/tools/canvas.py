"""The one drawing all ideas share: loaves along the bottom, price up the side.
Most ideas show your week. The ones about a market (people=True) give each person a place instead, and the ones
about what there is (frame=True) have no loaves or prices yet.
Each idea draws what it rests on in grey, then adds its own layer in colour."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from tools.look import ROOT, tokens

LOOK = tokens()
NEW, OLD, INK, SOFT = LOOK["accent"], LOOK["line"], LOOK["text"], LOOK["muted"]
font_manager.fontManager.addfont(ROOT / "tech/fonts/FiraGO-400.ttf")
plt.rcParams.update({"font.family": "FiraGO", "font.size": 11, "svg.hashsalt": "ideas", "svg.fonttype": "path"})

def blank(people=False, frame=False):
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    if frame:
        ax.set(xlim=(0, 100), ylim=(0, 58)); ax.axis("off")
        return fig, ax
    ax.set(xlim=(0, 152), ylim=(0, 2.5), xticks=[0, 60, 100], yticks=[0, .5, 1, 1.5, 2])
    if people: ax.set(xlim=(0, 9), ylim=(0, 2.75), xticks=[])
    ax.set_xlabel("one place for each buyer and seller" if people else "loaves a week", color=SOFT); ax.set_ylabel("price of a loaf", color=SOFT)
    ax.tick_params(colors=SOFT, length=0)
    for side in ("top", "right"): ax.spines[side].set_visible(False)
    for side in ("left", "bottom"): ax.spines[side].set_color(OLD)
    return fig, ax

def colour(new): return NEW if new else OLD

def save(draw, title, here, people=False, frame=False):
    """Write the drawing as SVG for the pages and as PDF for print, into tech/build/pictures."""
    out = ROOT / "tech/build/pictures"; out.mkdir(parents=True, exist_ok=True)
    fig, ax = blank(people, frame)
    draw(ax, new=True)
    ax.set_title(title, loc="left", color=INK, fontsize=13, pad=12)
    fig.tight_layout()
    fig.savefig(out / f"{here.name}.svg", metadata={"Date": None})
    fig.savefig(out / f"{here.name}.pdf", metadata={"CreationDate": None})
    plt.close(fig)
