"""The rules that keep the theory small and its ideas detachable."""
import ast, shutil, subprocess, sys
import networkx as nx, pytest
from tools.ideas import ROOT, falls, graph, load, parse, problems, readme, standings

IDEAS = load()
BY = {i.label: i for i in IDEAS}

def closure(label): return {label} | nx.ancestors(graph(IDEAS), label)

def test_the_rules_hold(): assert problems(IDEAS) == []

def test_the_readme_is_up_to_date(): assert (ROOT / "README.md").read_text() == readme(IDEAS)

@pytest.mark.parametrize("label", BY)
def test_code_imports_only_ideas_it_rests_on(label):
    allowed = {BY[x].folder for x in closure(label)}
    for f in (ROOT / "ideas" / BY[label].folder).glob("*.py"):
        for n in ast.walk(ast.parse(f.read_text())):
            for m in [n.module] if isinstance(n, ast.ImportFrom) else [a.name for a in n.names] if isinstance(n, ast.Import) else []:
                if m and m.startswith("ideas"): assert m.split(".")[1] in allowed, f"{f.name} imports {m}"

@pytest.mark.parametrize("label", BY)
def test_it_works_alone(label, tmp_path):
    """Copy the idea and only what it rests on to an empty folder; its tests pass and its picture draws there."""
    skip = shutil.ignore_patterns("__pycache__", "picture.svg", "picture.pdf")
    for x in closure(label): shutil.copytree(ROOT / "ideas" / BY[x].folder, tmp_path / "ideas" / BY[x].folder, ignore=skip)
    (tmp_path / "ideas/__init__.py").touch(); (tmp_path / "tools").mkdir(); (tmp_path / "tools/__init__.py").touch()
    shutil.copy(ROOT / "tools/canvas.py", tmp_path / "tools"); shutil.copy(ROOT / "pyproject.toml", tmp_path)
    folder = BY[label].folder
    for cmd in (["pytest", "-p", "no:cacheprovider", f"ideas/{folder}"], [f"ideas.{folder}.picture"]):
        r = subprocess.run([sys.executable, "-m", *cmd], cwd=tmp_path, capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr
    assert (tmp_path / "ideas" / folder / "picture.svg").exists()

@pytest.mark.parametrize("label", BY)
def test_rejecting_an_idea_flags_exactly_what_rests_on_it(label):
    now = standings([i.model_copy(update={"standing": "rejected"}) if i.label == label else i.model_copy(update={"standing": "agreed"}) for i in IDEAS])
    assert {x for x, s in now.items() if s == "needs rethinking"} == falls(IDEAS, label)
    assert now[label] == "rejected"

CARD = r"\begin{idea}[X]\label{x}\kind{bet}\standing{agreed}{2026-01-01}\uses{%s}\say{%s}\example{e}\why{w}\objection{o}\dropif{d}\end{idea}"

def test_a_card_that_is_too_long_is_refused():
    parse(CARD % ("a", "word " * 146))
    with pytest.raises(ValueError): parse(CARD % ("a", "word " * 147))

def test_a_card_resting_on_too_much_is_refused():
    with pytest.raises(ValueError): parse(CARD % ("a,b,c,d", "s"))

def test_circles_and_too_many_ideas_are_caught():
    x, y = parse(CARD % ("y", "s")), parse(CARD % ("x", "s")).model_copy(update={"label": "y"})
    assert any("circle" in p for p in problems([x, y]))
    assert any("limit" in p for p in problems([x] * 11))
