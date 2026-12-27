"""The TeX really becomes web pages, with everything attached."""
import re, shutil, subprocess, sys
import pytest
from tools.ideas import ROOT, falls, load

def build(folder):
    exe = ROOT / ".venv/bin/plastex" if (ROOT / ".venv/bin/plastex").exists() else shutil.which("plastex")
    r = subprocess.run([sys.executable, exe, "-c", "plastex.cfg", "theory.tex"], cwd=folder, capture_output=True, text=True, env={"PYTHONPATH": ".", "PATH": "/usr/bin:/bin"})
    assert r.returncode == 0, r.stderr
    assert not re.search("ERROR|File not found|could not be resolved", r.stdout + r.stderr), r.stdout + r.stderr
    web = folder / "build/web"
    return (web / "index.html").read_text(), (web / "dep_graph_document.html").read_text()

@pytest.fixture
def copy(tmp_path):
    for x in ("ideas", "tools"): shutil.copytree(ROOT / x, tmp_path / x, ignore=shutil.ignore_patterns("__pycache__"))
    for x in ("theory.tex", "decisions.tex", "plastex.cfg", "cards.css"): shutil.copy(ROOT / x, tmp_path)
    return tmp_path

def test_page_and_map(copy):
    page, graph = build(copy)
    for i in load(): assert f'id="{i.label}"' in page and f"ideas/{i.folder}/picture.svg" in page
    dot = re.search(r"renderDot\(`(.*?)`\)", graph, re.S)[1].replace('"', "")
    assert set(re.findall(r"([\w-]+)\s*->\s*([\w-]+)", dot)) == {(u, i.label) for i in load() for u in i.uses}

def test_an_essay_can_be_attached(copy):
    card = copy / "ideas/theta/idea.tex"
    (copy / "ideas/theta/essay.tex").write_text("A longer thought about $\\theta$ and bread.\n")
    card.write_text(card.read_text().replace(r"\end{idea}", "\\essay{theta}\n\\end{idea}"))
    assert "A longer thought about" in build(copy)[0]

def test_a_rejected_idea_shakes_the_ones_above_it(copy):
    card = copy / "ideas/routes/idea.tex"
    card.write_text(card.read_text().replace(r"\standing{agreed}", r"\standing{rejected}"))
    page, _ = build(copy)
    assert page.count("standing-rejected") == 1 and page.count("standing-needs-rethinking") == len(falls(load(), "routes"))
