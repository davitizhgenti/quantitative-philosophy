"""The ideas really become one page, with everything attached."""
import re, shutil
import pytest
from tools.ideas import ROOT, falls, load, parts
from tools.page import build, tex

IDEAS = load()

@pytest.fixture
def copy(tmp_path):
    skip = shutil.ignore_patterns("__pycache__", ".venv", ".lake", "pdf", "texcache")
    for x in ("ideas", "tech"): shutil.copytree(ROOT / x, tmp_path / x, ignore=skip)
    return tmp_path

def page(root):
    build(root)
    return (root / "index.html").read_text()

def section(text, label): return re.search(rf'<section class="idea" id="{label}">(.*?)</section>', text, re.S)[1]

def test_every_idea_is_there_in_full(copy):
    text = page(copy)
    assert re.findall(r'<section class="idea" id="(.*?)">', text) == [i.label for i in IDEAS] + ["decisions"]
    assert re.findall(r'rowgroup">(.*?)</th>', text) == [p for p, _ in parts(IDEAS)]
    for i in IDEAS:
        s = section(text, i.label)
        rests, used = (re.findall(r'href="#(.*?)"', re.search(rf"{h}</th><td>(.*?)</td>", s)[1]) for h in ("Rests on", "Used by"))
        assert set(rests) == set(i.uses) and used == [x.label for x in IDEAS if i.label in x.uses]
        assert [(int(n), v) for n, v in re.findall(r'<tr><td>(\d+)</td>.*?class="stand">(.*?)</td>', s, re.S)] == i.tests
        assert re.findall(r'<iframe src="ideas/\w+/experiments/(.*?)"', s) == i.experiments
        assert re.findall(r'<th scope="row">(Axiom \d+|So)</th>', s) == [f"Axiom {n}" for n, _ in enumerate(i.axioms, 1)] + ["So"] * len(i.follows)

def test_the_map_shows_what_rests_on_what(copy):
    for svg in re.findall(r"<svg.*?</svg>", page(copy), re.S):
        assert set(re.findall(r'href="#(.*?)"', svg)) == {i.label for i in IDEAS}
        assert svg.count('class="edge"') == sum(len(i.uses) for i in IDEAS)

def test_no_link_is_broken_and_nothing_is_loaded_from_elsewhere(copy):
    text = page(copy)
    files = [(copy, text), *((f.parent, f.read_text()) for f in (copy / "ideas").rglob("*.html"))]
    for here, t in files:
        for link in re.findall(r'(?:xlink:href|href|src)="([^"]*)"', t):
            assert f'id="{link[1:]}"' in t if link[0] == "#" else (here / link).exists(), link

def test_a_file_dropped_into_experiments_shows_up(copy):
    shutil.copy(copy / "tech/build/pictures/theta.svg", copy / "ideas/theta/experiments/bread_week.svg")
    s = section(page(copy), "theta")
    assert 'src="ideas/theta/experiments/bread_week.svg"' in s and ">bread week</a>" in s

def test_a_longer_text_can_be_added(copy):
    f = copy / "ideas/theta/theta.tex"
    f.write_text(f.read_text().replace(r"\end{idea}", "\\essay{First $\\theta$.\n\nThen bread.}\n\\end{idea}"))
    s = section(page(copy), "theta")
    assert "<p>First <math" in s and "<p>Then bread.</p>" in s

def test_a_rejected_idea_shakes_the_ones_above_it(copy):
    f = copy / "ideas/routes/routes.tex"
    f.write_text(f.read_text().replace(r"\standing{agreed}", r"\standing{rejected}"))
    text = page(copy)
    says = {i.label: re.search(r'Standing</th><td><span class="([\w-]+)"', section(text, i.label))[1] for i in IDEAS}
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
