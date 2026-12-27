"""The TeX really becomes web pages, with everything attached."""
import re, shutil
import pytest
from tools.ideas import ROOT, falls, load, parts
from tools.pages import build

IDEAS = load()

def pages(root):
    build(root)
    return {f.name: f.read_text() for f in [root / "index.html", *(root / "ideas").rglob("*.html")] if ".slider." not in f.name}

def copy_to(folder):
    skip = shutil.ignore_patterns("__pycache__", ".venv", ".lake", "pdf")
    for x in ("ideas", "tech"): shutil.copytree(ROOT / x, folder / x, ignore=skip)
    return folder

@pytest.fixture
def copy(tmp_path): return copy_to(tmp_path)

@pytest.fixture(scope="module")
def site(tmp_path_factory):
    root = copy_to(tmp_path_factory.mktemp("site"))
    return root, pages(root)

def test_every_idea_has_a_full_page(site):
    out, web = site
    for i in IDEAS:
        page = web[f"{i.folder}.html"]
        rests, used = (re.search(rf"{h}</th><td>(.*?)</td>", page)[1] for h in ("Rests on", "Used by"))
        folder = {x.label: x.folder for x in IDEAS}
        assert re.findall(r'href="[./\w]*/(\w+)\.html"', rests) == [folder[u] for u in folder if u in i.uses]
        assert re.findall(r'href="[./\w]*/(\w+)\.html"', used) == [x.folder for x in IDEAS if i.label in x.uses]
        assert (out / f"tech/build/files/{i.folder}.svg").exists()
        assert [(int(n), v) for n, v in re.findall(r'<tr><td>(\d+)</td>.*?class="stand">(.*?)</td>', page, re.S)] == i.tests
        assert re.findall(r'<th scope="row">(Axiom \d+|So)</th>', page) == [f"Axiom {n}" for n, _ in enumerate(i.axioms, 1)] + ["So"] * len(i.follows)
        for e in i.experiments: assert (ROOT / "ideas" / i.folder / e).read_text().strip() in page

def test_the_map_shows_what_rests_on_what(site):
    front = site[1]["index.html"]
    for svg in re.findall(r"<svg.*?</svg>", front, re.S):
        assert set(re.findall(r'href="[./\w]*/(\w+)\.html"', svg)) == {i.folder for i in IDEAS}
        assert svg.count('class="edge"') == sum(len(i.uses) for i in IDEAS)

def test_the_front_page_lists_the_parts_in_order(site):
    assert re.findall(r'rowgroup">(.*?)</th>', site[1]["index.html"]) == [p for p, _ in parts(IDEAS)]

def test_no_link_is_broken_and_nothing_is_loaded_from_elsewhere(site):
    out, web = site
    for name, page in web.items():
        here = next(f for f in [out / "index.html", *(out / "ideas").rglob(name)] if f.name == name).parent
        assert "<x-" not in page and "\\(" not in page, name
        for link in re.findall(r'(?:href|src)="([^"]*)"', page):
            assert not link.startswith("http") and (here / link).exists(), f"{name}: {link}"

def test_more_text_and_a_picture_can_be_attached(copy):
    card = copy / "ideas/theta/theta.tex"
    shutil.copy(copy / "tech/build/pictures/theta.svg", copy / "ideas/theta/bread.svg")
    card.write_text(card.read_text().replace(r"\end{idea}", "\\experiment{theta}{bread.svg}{Bread}{A picture.}\nA longer thought about $\\theta$ and bread.\n\\end{idea}"))
    page = pages(copy)["theta.html"]
    assert "A longer thought about" in page and 'src="bread.svg"' in page

def test_a_rejected_idea_shakes_the_ones_above_it(copy):
    card = copy / "ideas/routes/routes.tex"
    card.write_text(card.read_text().replace(r"\standing{agreed}", r"\standing{rejected}"))
    web, shaken = pages(copy), falls(IDEAS, "routes")
    says = {i.label: re.search(r'Standing</th><td><span class="([\w-]+)"', web[f"{i.folder}.html"])[1] for i in IDEAS}
    assert says["routes"] == "rejected" and {x for x, s in says.items() if s == "needs-rethinking"} == shaken
