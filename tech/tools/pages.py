"""Turns the TeX into pages: plasTeX reads ideas/theory.tex, tech/look says how a page looks,
and pages/ gets one simple page per idea.

  python -m tools.pages
"""
import html, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from latex2mathml.converter import convert
from markupsafe import Markup
from pygraphviz import AGraph
from tools.ideas import ROOT, load, parts as by_part, standings, tally
from tools.look import tokens

PARTS = {"example": "Example", "why": "Why believe it", "objection": "Best objection", "dropif": "Drop it if"}

def formula(tex):
    """TeX to MathML. The font's star is already raised, and a minus right after = belongs to its number."""
    m = convert(tex)
    m = re.sub(r"<msup>(<mi>.</mi>)<mo[^>]*>[^<]*</mo></msup>", r"<mrow>\1<mtext>*</mtext></mrow>", m) if "^*" in tex else m
    return re.sub(r"(<mo>(?:=|&#x0003D;)</mo>)<mo>", r'\1<mo form="prefix" lspace="0" rspace="0">', m)

def read(root):
    """ideas/theory.tex as one piece of HTML, with our own <x-...> marks around its parts and the formulas made into MathML."""
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(sys.executable).parent / "plastex"
        r = subprocess.run([sys.executable, exe, "-c", root / "tech/plastex.cfg", "--kpsewhich", root / "tech/tools/kpsewhich", "--dir", tmp, "theory.tex"],
                           cwd=root / "ideas", capture_output=True, text=True, env={**os.environ, "PYTHONPATH": str(root / "tech")})
        (root / "ideas/theory.paux").unlink(missing_ok=True)
        log = r.stdout + r.stderr
        if r.returncode or re.search("ERROR|File not found|Traceback", log): raise SystemExit(log)
        text = (Path(tmp) / "index.html").read_text()
    return re.sub(r"\\\((.*?)\\\)", lambda m: formula(html.unescape(m[1])), text, flags=re.S)

def take(tag, text):
    """The first <tag> in text: (its attribute, its inside, text without it), or (None, "", text)."""
    m = re.search(rf'<{tag}(?: name="([^"]*)")?>(.*?)</{tag}>', text, re.S)
    return (m[1], m[2].strip(), text[:m.start()] + text[m.end():]) if m else (None, "", text)

def draw_map(ideas, now, direction):
    """The ideas as boxes, with an arrow from each to those that rest on it. style.css gives it its look."""
    g = AGraph(directed=True, rankdir=direction, splines="ortho" if direction == "LR" else "line", ranksep=".35" if direction == "LR" else ".45", nodesep=".3", bgcolor="transparent")
    g.node_attr.update(shape="box", height=".42", width="1.5", fixedsize="true", margin="0", fontsize="14")
    g.edge_attr.update(arrowsize=".6")
    for n, i in enumerate(ideas, 1): g.add_node(i.label, label=f"{n}  {i.title}", URL=f"{i.folder}.html", tooltip=i.title, **{"class": now[i.label].replace(" ", "-")})
    for i in ideas:
        for u in i.uses: g.add_edge(u, i.label)
    svg = g.draw(format="svg", prog="dot").decode()
    svg = svg[svg.index("<svg"):]
    return re.sub(r' (fill|stroke|font-family|font-size|id)="[^"]*"|<!--.*?-->|<title>.*?</title>', "", svg, flags=re.S)

def build(root=ROOT):
    out, tech = root / "pages", root / "tech"; files = out / "files"
    ideas = load(root); now = standings(ideas)
    env = Environment(loader=FileSystemLoader(tech / "look"), autoescape=True, undefined=StrictUndefined, trim_blocks=True)
    text = read(root)
    title = re.search(r"<title>(.*?)</title>", text)[1]
    page = lambda name, template, **k: (out / name).write_text(env.get_template(template).render(
        **{"title": title, "ideas": ideas, "by_part": by_part(ideas), "now": now, "heading": None, **k}))
    shutil.rmtree(files, ignore_errors=True); files.mkdir(parents=True)
    for old in out.glob("*.html"): old.unlink()
    says = {}
    for number, idea in enumerate(ideas, 1):
        body = re.search(rf'<x-idea name="{idea.label}">(.*?)</x-idea>', text, re.S)[1]
        _, say, body = take("x-say", body)
        says[idea.label], parts = Markup(say), {}
        while (got := take("x-part", body))[0]: parts[got[0]], body = Markup(got[1]), got[2]
        given, so = ([Markup(x.strip()) for x in re.findall(rf"<x-{t}>(.*?)</x-{t}>", body, re.S)] for t in ("axiom", "follows"))
        body = re.sub(r"<x-(axiom|follows)>.*?</x-\1>", "", body, flags=re.S)
        drawing, _, body = take("x-drawing", body)
        folder, tests, experiments = tech / "models" / idea.folder, [], []
        if drawing: shutil.copy(tech / f"build/pictures/{idea.folder}.svg", files)
        while (got := take("x-test", body))[0]:
            _, what, question = take("x-what", got[1]); body = got[2]
            tests.append((*got[0].split("|"), Markup(question), Markup(what)))
        while (got := take("x-experiment", body))[0]:
            _, what, name = take("x-what", got[1]); body = got[2]; file = folder / got[0]
            if file.suffix == ".html": shown = Markup(file.read_text())
            else:
                shown = Markup('<img class="drawing" src="files/{0}" alt="{1}" style="width:100%">').format(f"{idea.folder}_{file.name}", name)
                shutil.copy(file, files / f"{idea.folder}_{file.name}")
            experiments.append((Markup(name), Markup(what), shown))
        more = re.sub(r"<p>\s*</p>", "", body).strip()
        page(f"{idea.folder}.html", "idea.html", heading=idea.title, idea=idea, number=number, say=Markup(say), drawing=drawing, axioms=given, follows=so,
             tests=tests, experiments=experiments, checks=(folder / "test_model.py").read_text().count("\ndef test_"), parts=[(PARTS[p], parts[p]) for p in PARTS], more=Markup(more))
    page("index.html", "front.html", says=says, tally={i.label: tally(i) for i in ideas}, map=Markup("".join(f'<div class="{c}">{draw_map(ideas, now, d)}</div>' for c, d in (("wide", "LR"), ("tall", "TB")))))
    for name, inside in re.findall(r'<x-section name="([^"]*)">(.*?)</x-section>', text, re.S):
        if "<x-idea" not in inside: page(f"{name.lower()}.html", "text.html", heading=name, text=Markup(inside))
    colours = ":root { " + " ".join(f"--{k}: {v};" for k, v in tokens(root).items()) + " }\n"
    (files / "style.css").write_text(colours + (tech / "look/style.css").read_text())
    for f in (tech / "fonts").glob("*.woff2"): shutil.copy(f, files)

if __name__ == "__main__":
    build()
