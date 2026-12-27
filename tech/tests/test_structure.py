"""The rules that keep the theory small and its ideas detachable."""
import ast, re, shutil, subprocess, sys
import networkx as nx, pytest
from tools.ideas import ROOT, falls, graph, load, parse, parts, problems, standings
from tools.look import tokens

IDEAS = load()
TECH = ROOT / "tech"
BY = {i.label: i for i in IDEAS}

def closure(label): return {label} | nx.ancestors(graph(IDEAS), label)

def test_the_rules_hold(): assert problems(IDEAS) == []

@pytest.mark.parametrize("label", BY)
def test_code_imports_only_ideas_it_rests_on(label):
    allowed = {BY[x].folder for x in closure(label)}
    for f in [*(TECH / "models" / BY[label].folder).glob("*.py"), *(ROOT / "ideas" / BY[label].folder).rglob("*.py")]:
        for n in ast.walk(ast.parse(f.read_text())):
            for m in [n.module] if isinstance(n, ast.ImportFrom) else [a.name for a in n.names] if isinstance(n, ast.Import) else []:
                if m and m.startswith("models."): assert m.split(".")[1] in allowed, f"{f.name} imports {m}"

@pytest.mark.parametrize("label", BY)
def test_it_works_alone(label, tmp_path):
    """Copy the idea and only what it rests on to an empty folder; its tests pass and its picture draws there."""
    tech = tmp_path / "tech"
    skip = shutil.ignore_patterns("__pycache__")
    for x in closure(label): shutil.copytree(TECH / "models" / BY[x].folder, tech / "models" / BY[x].folder, ignore=skip)
    shutil.copytree(ROOT / "ideas" / BY[label].folder, tmp_path / "ideas" / BY[label].folder)
    (tech / "models/__init__.py").touch(); (tech / "tools").mkdir(); (tech / "tools/__init__.py").touch()
    for f in ("canvas.py", "look.py", "js.py"): shutil.copy(TECH / "tools" / f, tech / "tools")
    for d in ("docs", "fonts"): shutil.copytree(TECH / d, tech / d)
    shutil.copy(TECH / "pyproject.toml", tech)
    folder = BY[label].folder
    for cmd in (["pytest", "-p", "no:cacheprovider", f"../ideas/{folder}"], [f"models.{folder}.picture"]):
        r = subprocess.run([sys.executable, "-m", *cmd], cwd=tech, capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr
    assert (tech / f"build/pictures/{folder}.svg").exists()

@pytest.mark.parametrize("label", BY)
def test_rejecting_an_idea_flags_exactly_what_rests_on_it(label):
    now = standings([i.model_copy(update={"standing": "rejected"}) if i.label == label else i.model_copy(update={"standing": "agreed"}) for i in IDEAS])
    assert {x for x, s in now.items() if s == "needs rethinking"} == falls(IDEAS, label)
    assert now[label] == "rejected"

def test_every_idea_folder_has_the_same_three_things():
    for i in IDEAS: assert {f.name for f in (ROOT / "ideas" / i.folder).iterdir()} == {f"{i.folder}.tex", "experiments", "tests"}, i.label

def test_no_world_test_is_listed_twice():
    numbers = [n for i in IDEAS for n, _ in i.tests]
    assert len(numbers) == len(set(numbers))

def test_every_colour_comes_from_the_design():
    """Pages, sliders, drawings and print use only the colours in docs/design.md."""
    known = {c.lower() for c in tokens().values()} | {"#000000"}
    files = [ROOT / "index.html", *(TECH / "look").iterdir(), *(TECH / "tools").rglob("*.py"), *(TECH / "tools").glob("*.sty"), *(ROOT / "ideas").rglob("*.html"), *(TECH / "models").rglob("*.py"), *(TECH / "build/pictures").glob("*.svg")]
    for f in files: assert {c.lower() for c in re.findall(r"#[0-9a-fA-F]{6}\b", f.read_text())} <= known, f

def test_the_philosophy_folder_holds_only_the_ideas():
    assert {f.name for f in (ROOT / "ideas").iterdir()} == {i.folder for i in IDEAS} | {"theory.tex", "decisions.tex"}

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
    ten = [x.model_copy(update={"part": p}) for p in ("A", "B") for _ in range(10)]
    assert not any("limit" in p for p in problems(ten))              # ten in each part is fine

def test_every_idea_stands_in_a_part():
    assert all(i.part for i in IDEAS)
    assert [i for _, some in parts(IDEAS) for _, i in some] == IDEAS
