"""The TeX really becomes web pages, with everything attached."""
import re, shutil
import pytest
from tools.ideas import ROOT, falls, load, parts
from tools.site import build

IDEAS = load()

def pages(root):
    build(root / "build/web", root)
    return {f.name: f.read_text() for f in (root / "build/web").glob("*.html")}

@pytest.fixture
def copy(tmp_path):
    for x in ("ideas", "tools", "site", "fonts", "docs"): shutil.copytree(ROOT / x, tmp_path / x, ignore=shutil.ignore_patterns("__pycache__"))
    for x in ("theory.tex", "decisions.tex", "plastex.cfg"): shutil.copy(ROOT / x, tmp_path)
    return tmp_path

@pytest.fixture(scope="module")
def site(tmp_path_factory):
    out = tmp_path_factory.mktemp("web") / "web"
    build(out)
    return out, {f.name: f.read_text() for f in out.glob("*.html")}

def test_every_idea_has_a_full_page(site):
    out, web = site
    for i in IDEAS:
        page = web[f"{i.folder}.html"]
        rests, used = (re.search(rf"{h}</th><td>(.*?)</td>", page)[1] for h in ("Rests on", "Used by"))
        folder = {x.label: x.folder for x in IDEAS}
        assert re.findall(r'href="(\w+)\.html"', rests) == [folder[u] for u in folder if u in i.uses]
        assert re.findall(r'href="(\w+)\.html"', used) == [x.folder for x in IDEAS if i.label in x.uses]
        assert (out / f"{i.folder}.svg").exists()
        assert [(int(n), v) for n, v in re.findall(r'<tr><td>(\d+)</td>.*?class="stand">(.*?)</td>', page, re.S)] == i.tests
        assert re.findall(r'<th scope="row">(Axiom \d+|So)</th>', page) == [f"Axiom {n}" for n, _ in enumerate(i.axioms, 1)] + ["So"] * len(i.follows)
        for e in i.experiments: assert (ROOT / "ideas" / i.folder / "experiments" / e).read_text().strip() in page

def test_the_map_shows_what_rests_on_what(site):
    front = site[1]["index.html"]
    for svg in re.findall(r"<svg.*?</svg>", front, re.S):
        assert set(re.findall(r'href="(\w+)\.html"', svg)) == {i.folder for i in IDEAS}
        assert svg.count('class="edge"') == sum(len(i.uses) for i in IDEAS)

def test_the_front_page_lists_the_parts_in_order(site):
    assert re.findall(r'rowgroup">(.*?)</th>', site[1]["index.html"]) == [p for p, _ in parts(IDEAS)]

def test_no_link_is_broken_and_nothing_is_loaded_from_elsewhere(site):
    out, web = site
    for name, page in web.items():
        assert "<x-" not in page and "\\(" not in page, name
        for link in re.findall(r'(?:href|src)="([^"]*)"', page):
            assert not link.startswith("http") and ((out / link).exists() or link == "theory.pdf"), f"{name}: {link}"

def test_an_essay_and_a_picture_can_be_attached(copy):
    card = copy / "ideas/theta/idea.tex"
    (copy / "ideas/theta/essay.tex").write_text("A longer thought about $\\theta$ and bread.\n")
    shutil.copy(copy / "ideas/theta/picture.svg", copy / "ideas/theta/experiments/bread.svg")
    card.write_text(card.read_text().replace(r"\end{idea}", "\\experiment{theta}{bread.svg}{Bread}{A picture.}\n\\essay{theta}\n\\end{idea}"))
    page = pages(copy)["theta.html"]
    assert "A longer thought about" in page and 'src="theta_bread.svg"' in page and (copy / "build/web/theta_bread.svg").exists()

def test_a_rejected_idea_shakes_the_ones_above_it(copy):
    card = copy / "ideas/routes/idea.tex"
    card.write_text(card.read_text().replace(r"\standing{agreed}", r"\standing{rejected}"))
    web, shaken = pages(copy), falls(IDEAS, "routes")
    says = {i.label: re.search(r'Standing</th><td><span class="([\w-]+)"', web[f"{i.folder}.html"])[1] for i in IDEAS}
    assert says["routes"] == "rejected" and {x for x, s in says.items() if s == "needs-rethinking"} == shaken
