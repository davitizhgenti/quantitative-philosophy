"""Makes the website in tech/build/site from ideas/, with the templates in tech/look.

  python -m tools.site            make it once
  python -m tools.site --public   make the one that goes online, in tech/build/public, without the parts marked "% not published"
  python -m tools.site --watch    make it again whenever something in ideas/ changes
"""
import html, re, shutil, sys, time
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from latex2mathml.converter import convert
from markupsafe import Markup
from pygraphviz import AGraph
from tools.ideas import argument, load, parts, problems, public, standings, tally
from tools.look import ROOT, tokens

NAMES = {"example": "Example", "why": "Why believe it", "objection": "Best objection", "dropif": "Drop it if"}

def formula(tex):
    """TeX to MathML. The font's star is already raised, and a minus right after = belongs to its number."""
    m = convert(tex)
    m = re.sub(r"<msup>(<mi>.</mi>)<mo[^>]*>[^<]*</mo></msup>", r"<mrow>\1<mtext>*</mtext></mrow>", m) if "^*" in tex else m
    return re.sub(r"(<mo>(?:=|&#x0003D;)</mo>)<mo>", r'\1<mo form="prefix" lspace="0" rspace="0">', m)

def words(tex):
    """One stretch of text without formulas."""
    t = html.escape(re.sub(r"\\([%&_#$])", r"\1", tex), quote=False)
    t = re.sub(r"\\textbf\{(.*?)\}", r"<b>\1</b>", t); t = re.sub(r"\\emph\{(.*?)\}", r"<i>\1</i>", t)
    for a, b in (("``", "“"), ("''", "”"), ("`", "‘"), ("'", "’"), ("---", "—"), ("--", "–")): t = t.replace(a, b)
    if bad := re.search(r"\\\w+", t): raise SystemExit(f"The page doesn't know {bad[0]}, in: {tex.strip()[:80]}")
    return t

def tex(text):
    """The simple TeX the ideas use: formulas, bold, emphasis, quotes, lists and paragraphs."""
    line = lambda s: "".join(formula(x) if n % 2 else words(x) for n, x in enumerate(re.split(r"(?<!\\)\$", s.strip())))
    out = []
    for n, piece in enumerate(re.split(r"\\begin\{itemize\}(.*?)\\end\{itemize\}", text, flags=re.S)):
        if n % 2: out.append("<ul>" + "".join(f"<li>{line(x)}</li>" for x in piece.split(r"\item")[1:]) + "</ul>")
        else: out += [line(x) for x in re.split(r"\n\s*\n", piece) if x.strip()]
    return Markup(out[0] if len(out) == 1 else "".join(x if x.startswith("<ul>") else f"<p>{x}</p>" for x in out))

def draw_map(ideas, now, direction):
    """The ideas as boxes, with an arrow from each to those that rest on it. style.css gives it its look."""
    wide = direction == "LR"
    g = AGraph(directed=True, rankdir=direction, splines="ortho" if wide else "line", ranksep=".35" if wide else ".45", nodesep=".3", bgcolor="transparent")
    g.node_attr.update(shape="box", height=".42", width="1.5", fixedsize="true", margin="0", fontsize="14")
    g.edge_attr.update(arrowsize=".6")
    for n, i in enumerate(ideas, 1): g.add_node(i.label, label=f"{n}  {i.title}", URL=f"{i.folder}.html", tooltip=i.title, **{"class": now[i.label].replace(" ", "-")})
    for i in ideas:
        for u in i.uses: g.add_edge(u, i.label)
    svg = g.draw(format="svg", prog="dot").decode()
    return Markup(re.sub(r' (fill|stroke|font-family|font-size|id)="[^"]*"|<!--.*?-->|<title>.*?</title>', "", svg[svg.index("<svg"):], flags=re.S))

def experiment(file, address):
    """What an idea's page needs to show one of its experiments. An HTML file says its own name and description."""
    text = file.read_text() if file.suffix == ".html" else ""
    say = lambda pattern: html.unescape(m[1]) if (m := re.search(pattern, text)) else ""
    return dict(file=address, page=bool(text), name=say("<title>(.*?)</title>") or file.stem.replace("_", " "), what=say('<meta name="description" content="(.*?)">'))

def build(root=ROOT, for_public=False):
    text = public(root) if for_public else (root / "ideas/theory.tex").read_text().replace("\\input{decisions.tex}", (root / "ideas/decisions.tex").read_text())
    ideas = load(root, text); now = standings(ideas)
    if bad := problems(ideas, root): raise SystemExit("\n".join(bad))
    env = Environment(loader=FileSystemLoader(root / "tech/look"), autoescape=True, undefined=StrictUndefined, trim_blocks=True)
    env.filters["tex"] = tex
    pdf = root / f"tech/build/pdf/{'public' if for_public else 'theory'}.pdf"
    shared = dict(title=argument(text, "title"), parts=parts(ideas), now=now, pdf=pdf.exists())
    pages, copies = {}, {}                        # everything is made before the old site goes, so a mistake leaves it as it was
    def page(name, template, **k): pages[f"{name}.html"] = env.get_template(template).render(**shared, here=name, **k)
    page("index", "front.html", heading="", tally=tally, map_wide=draw_map(ideas, now, "LR"), map_tall=draw_map(ideas, now, "TB"))
    page("decisions", "text.html", heading="Decisions", text=text.split("\\section{Decisions}\n")[1].split("\\end{document}")[0])
    for n, i in enumerate(ideas):
        here = root / "ideas" / i.folder
        page(i.folder, "idea.html", heading=i.title, number=n + 1, i=i, ideas=ideas, names=NAMES, above=[x for x in ideas if i.label in x.uses],
             before=ideas[n - 1] if n else None, after=ideas[n + 1] if n + 1 < len(ideas) else None,
             checks=(here / "tests/test_model.py").read_text().count("\ndef test_"),
             world=[[argument(r, "test", k) for k in (1, 2, 3, 4)] for r in re.findall(r"^\\test\{.*$", (here / "tests/world.tex").read_text(), re.M)],
             experiments=[experiment(here / "experiments" / e, f"experiments/{i.folder}/{e}") for e in i.experiments])
        copies[f"{i.folder}.svg"] = root / f"tech/build/pictures/{i.folder}.svg"
        for e in i.experiments:
            name, file = f"experiments/{i.folder}/{e}", here / "experiments" / e
            if file.suffix == ".html": pages[name] = file.read_text().replace("../../../tech/build/site/", "../../")
            else: copies[name] = file
    pages["style.css"] = ":root { " + " ".join(f"--{k}: {v};" for k, v in tokens(root).items()) + " }\n" + (root / "tech/look/style.css").read_text()
    copies |= {"experiment.js": root / "tech/look/experiment.js"} | {f.name: f for f in (root / "tech/fonts").iterdir() if f.suffix != ".ttf"}
    if pdf.exists(): copies["theory.pdf"] = pdf
    out = root / f"tech/build/{'public' if for_public else 'site'}"
    shutil.rmtree(out, ignore_errors=True)
    for name in [*pages, *copies]: (out / name).parent.mkdir(parents=True, exist_ok=True)
    for name, text in pages.items(): (out / name).write_text(text)
    for name, file in copies.items(): shutil.copy(file, out / name)
    return out

def watch():
    seen = None
    while True:
        new = {f: f.stat().st_mtime for d in ("ideas", "tech/look") for f in (ROOT / d).rglob("*.*")}
        if new != seen:
            try: build(); print(time.strftime("%H:%M:%S"), "the website is up to date", flush=True)
            except (SystemExit, Exception) as e: print(time.strftime("%H:%M:%S"), "not updated:", e, flush=True)
            seen = new
        time.sleep(.5)

if __name__ == "__main__":
    watch() if "--watch" in sys.argv else build(for_public="--public" in sys.argv)
