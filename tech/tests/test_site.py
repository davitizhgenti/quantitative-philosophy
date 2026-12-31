"""The ideas really become a website, with everything attached."""
import re, shutil
import pytest
from tools.ideas import ROOT, falls, load, parts
from tools.site import build, tex

IDEAS = load()

@pytest.fixture
def copy(tmp_path):
    skip = shutil.ignore_patterns("__pycache__", ".venv", ".lake", "pdf", "texcache")
    for x in ("ideas", "tech"): shutil.copytree(ROOT / x, tmp_path / x, ignore=skip)
    return tmp_path

def site(root):
    """The pages by name: index, decisions and one for each idea."""
    return {f.stem: f.read_text() for f in build(root).glob("*.html")}

def test_every_idea_is_there_in_full(copy):
    pages = site(copy)
    assert set(pages) == {i.folder for i in IDEAS} | {"index", "decisions"}
    assert re.findall(r'rowgroup">(.*?)</th>', pages["index"]) == [p for p, _ in parts(IDEAS)]
    for i in IDEAS:
        s, folder = pages[i.folder], {x.label: x.folder for x in IDEAS}
        rests, used = (re.findall(r'href="(.*?).html"', re.search(rf"{h}</th><td>(.*?)</td>", s)[1]) for h in ("Rests on", "Used by"))
        assert set(rests) == {folder[u] for u in i.uses} and used == [x.folder for x in IDEAS if i.label in x.uses]
        assert [(int(n), v) for n, v in re.findall(r'<tr><td>(\d+)</td>.*?class="stand">(.*?)</td>', s, re.S)] == i.tests
        assert re.findall(r'<iframe src="experiments/(.*?)"', s) == [f"{i.folder}/{e}" for e in i.experiments]
        assert re.findall(r'<th scope="row">(Axiom \d+|So)</th>', s) == [f"Axiom {n}" for n, _ in enumerate(i.axioms, 1)] + ["So"] * len(i.follows)

def test_you_can_walk_through_the_ideas(copy):
    order = [i.folder for i in IDEAS]
    for name, text in site(copy).items():
        side = re.search(r'<div class="side">(.*?)</div>', text, re.S)[1]
        assert re.findall(r'<li><a href="(.*?).html"', side) == order
        assert re.findall(r'href="(.*?).html" aria-current', side) == ([name] if name in order else [])
        if name in order:
            n = order.index(name)
            assert re.findall(r'href="(.*?).html"', re.search(r'<p class="turn">(.*?)</p>', text, re.S)[1]) == order[max(n - 1, 0):n] + order[n + 1:n + 2]

def test_the_map_shows_what_rests_on_what(copy):
    for svg in re.findall(r"<svg.*?</svg>", site(copy)["index"], re.S):
        assert set(re.findall(r'href="(.*?).html"', svg)) == {i.folder for i in IDEAS}
        assert svg.count('class="edge"') == sum(len(i.uses) for i in IDEAS)

def test_no_link_is_broken_and_nothing_is_loaded_from_elsewhere(copy):
    out = build(copy)
    for f in [*out.rglob("*.html"), *(copy / "ideas").rglob("*.html")]:          # an experiment also opens on its own, from its folder
        for link in re.findall(r'(?:xlink:href|href|src)="([^"]*)"', f.read_text()):
            to = (f.parent / link).resolve()
            assert to.is_file() and to.is_relative_to(out.resolve()), f"{f.name}: {link}"
    for url in re.findall(r"url\((.*?)\)", (out / "style.css").read_text()): assert (out / url).exists(), url

def test_a_file_dropped_into_experiments_shows_up(copy):
    shutil.copy(copy / "tech/build/pictures/theta.svg", copy / "ideas/theta/experiments/bread_week.svg")
    s = site(copy)["theta"]
    assert 'src="experiments/theta/bread_week.svg"' in s and ">bread week</a>" in s

def test_a_longer_text_can_be_added(copy):
    f = copy / "ideas/theta/theta.tex"
    f.write_text(f.read_text().replace(r"\end{idea}", "\\essay{First $\\theta$.\n\nThen bread.}\n\\end{idea}"))
    s = site(copy)["theta"]
    assert "<p>First <math" in s and "<p>Then bread.</p>" in s

def test_a_rejected_idea_shakes_the_ones_above_it(copy):
    f = copy / "ideas/routes/routes.tex"
    f.write_text(f.read_text().replace(r"\standing{agreed}", r"\standing{rejected}"))
    pages = site(copy)
    says = {i.label: re.search(r'Standing</th><td><span class="([\w-]+)"', pages[i.folder])[1] for i in IDEAS}
    assert says["routes"] == "rejected" and {x for x, s in says.items() if s == "needs-rethinking"} == falls(IDEAS, "routes")

def test_the_tex_it_understands():
    assert tex(r"``50\%'' \textbf{a} \& <b") == "“50%” <b>a</b> &amp; &lt;b"
    assert tex("\\begin{itemize}\n\\item one\n\\item two\n\\end{itemize}") == "<ul><li>one</li><li>two</li></ul>"
    with pytest.raises(SystemExit): tex(r"\unknown{x}")

def test_a_mistyped_command_is_caught(copy):
    f = copy / "ideas/theta/theta.tex"
    f.write_text(f.read_text().replace(r"\example", r"\exmaple"))
    with pytest.raises(SystemExit, match="exmaple"): build(copy)

def test_the_stylesheet_closes_every_bracket():
    for rule in (ROOT / "tech/look/style.css").read_text().splitlines(): assert rule.count("(") == rule.count(")"), rule

def test_a_part_that_is_not_published_leaves_no_trace(copy):
    f = copy / "ideas/theory.tex"
    f.write_text(f.read_text().replace(" % not published", "").replace(r"\section{Markets}", r"\section{Markets} % not published"))
    held, out = [i for i in IDEAS if i.part == "Markets"], build(copy, for_public=True)
    files = {x.relative_to(out).as_posix() for x in out.rglob("*")}
    assert held and "theta.html" in files and not any(i.folder in x.split("/")[-1].split(".")[0].split() or f"experiments/{i.folder}" in x for i in held for x in files)
    for page in out.glob("*.html"):
        text = page.read_text()
        assert "Markets" not in text and not any(f'"{i.folder}.html"' in text or f", {i.title.lower()}.</b>" in text for i in held), page.name
    for link in re.findall(r'href="([^"#]*)"', (out / "index.html").read_text()): assert (out / link).exists(), link
