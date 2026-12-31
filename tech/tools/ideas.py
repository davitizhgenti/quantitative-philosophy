"""Reads the cards and keeps the theory small and honest.

  python -m tools.ideas check            check every rule
  python -m tools.ideas detach theta     what would fall if this idea went (changes nothing)
"""
import re, sys
from typing import Literal
import networkx as nx
from pydantic import BaseModel, Field
from tools.look import ROOT

COMMANDS = set("begin end label kind standing uses lean say axiom follows drawing example why objection dropif essay item textbf emph".split())
MAX_IDEAS, MAX_WORDS, MAX_USES = 10, 150, 3
VERDICTS = ("passed", "failed", "failed narrowly", "inconclusive", "not run")

class Idea(BaseModel):
    label: str
    title: str
    part: str = ""                                       # the \section of theory.tex it stands in
    kind: Literal["axioms", "assumption", "definition", "derived", "bet"]
    standing: Literal["agreed", "proposed", "rejected"]
    date: str = Field(pattern=r"^\d{4}-\d\d-\d\d$")
    uses: list[str] = Field(max_length=MAX_USES)
    lean: list[str]
    say: str = Field(min_length=1)
    parts: dict[str, str]
    axioms: list[str] = []
    follows: list[str] = []
    essay: str = ""                                      # a longer text, as long as you like
    words: int = Field(le=MAX_WORDS)
    experiments: list[str] = []
    tests: list[tuple[int, Literal[VERDICTS]]] = []      # what the world said: (number, verdict)

    @property
    def folder(self): return self.label.replace("-", "_")

def argument(tex, command, nth=1):
    """The nth {argument} of \\command, braces balanced, or None."""
    m = re.search(rf"\\{command}(?=\{{)", tex)
    if not m: return None
    i = m.end()
    for _ in range(nth):
        depth, start = 0, i
        while True:
            depth += {"{": 1, "}": -1}.get(tex[i], 0); i += 1
            if depth == 0: break
    return tex[start + 1:i - 1]

def every(tex, command):
    """The {argument} of each \\command, in order."""
    return [argument(tex[m.start():], command) for m in re.finditer(rf"\\{command}(?=\{{)", tex)]

def names(text): return [x.strip() for x in (text or "").split(",") if x.strip()]

def parse(tex):
    tex = re.sub(r"(?<!\\)%.*", "", tex)
    parts = {p: argument(tex, p) or "" for p in ("example", "why", "objection", "dropif")}
    say, axioms, follows = argument(tex, "say") or "", every(tex, "axiom"), every(tex, "follows")
    return Idea(label=argument(tex, "label") or "", title=re.search(r"\\begin\{idea\}\[(.*?)\]", tex)[1], kind=argument(tex, "kind"),
                standing=argument(tex, "standing"), date=argument(tex, "standing", 2), uses=names(argument(tex, "uses")),
                lean=names(argument(tex, "lean")), say=say, parts=parts, axioms=axioms, follows=follows,
                words=len(" ".join([say, *axioms, *follows, *parts.values()]).split()),
                essay=argument(tex, "essay") or "")

def public(root=ROOT):
    """theory.tex as the public sees it: without the parts marked "% not published", and without the decisions about them."""
    text, folders = (root / "ideas/theory.tex").read_text(), r"\\input\{(\w+)/\w+\.tex\}"
    held = re.findall(r"^\\section\{[^}]*\} *% not published\n(?:.*\n)*?(?=\n)", text, re.M)
    names = [f.replace("_", " ") for h in held for f in re.findall(folders, h)]
    for h in held: text = text.replace(h, "")
    decisions = (root / "ideas/decisions.tex").read_text()
    for n in names: decisions = re.sub(rf"^\\item \\textbf\{{[\d-]+, {n}\.\}}.*\n", "", decisions, flags=re.M)
    return text.replace("\\input{decisions.tex}", decisions)

def load(root=ROOT, text=None):
    """The ideas in theory.tex, or in the text you give, in reading order."""
    ideas, part = [], ""
    for section, folder in re.findall(r"^\\section\{(.*?)\}|^\\input\{(\w+)/\w+\.tex\}", text or (root / "ideas/theory.tex").read_text(), re.M):
        if section: part = section
        else: ideas.append(parse((root / "ideas" / folder / f"{folder}.tex").read_text()).model_copy(update={"part": part}))
    for i in ideas:
        rows = re.findall(r"^\\test\{(\d+)\}\{(.*?)\}", (root / "ideas" / i.folder / "tests/world.tex").read_text(), re.M)
        for n, verdict in rows:
            if verdict not in VERDICTS: raise ValueError(f"{i.label}: test {n} says '{verdict}', which is not one of {VERDICTS}")
        i.tests = [(int(n), v) for n, v in rows]
        i.experiments = sorted(f.name for f in (root / "ideas" / i.folder / "experiments").glob("*.*"))
    return ideas

def parts(ideas):
    """[(part, [(number, idea), ...]), ...] in reading order."""
    out = {}
    for n, i in enumerate(ideas, 1): out.setdefault(i.part, []).append((n, i))
    return list(out.items())

def tally(idea):
    """How its tests against the world went, in a few words."""
    run = [v for _, v in idea.tests if v != "not run"]
    return f"{run.count('passed')} of {len(run)} passed" if run else "none yet"

def graph(ideas):
    """An arrow from each idea to the ones that rest on it."""
    g = nx.DiGraph()
    g.add_nodes_from(i.label for i in ideas)
    g.add_edges_from((u, i.label) for i in ideas for u in i.uses)
    return g

def falls(ideas, label): return nx.descendants(graph(ideas), label)

def standings(ideas):
    """What you said about each idea, except that whatever rests on a rejected one needs rethinking."""
    shaken = set().union(*(falls(ideas, i.label) for i in ideas if i.standing == "rejected"))
    return {i.label: "needs rethinking" if i.label in shaken and i.standing != "rejected" else i.standing for i in ideas}

def problems(ideas, root=ROOT):
    out, seen = [], set()
    for part, some in parts(ideas):
        if len(some) > MAX_IDEAS: out.append(f"{part}: {len(some)} ideas; the limit for one part is {MAX_IDEAS}. Merge, replace or remove one.")
    for i in ideas:
        if i.label in seen: out.append(f"{i.label}: used twice")
        for u in i.uses:
            if u not in seen: out.append(f"{i.label}: rests on '{u}', which does not come before it")
        for name, text in i.parts.items():
            if not text.strip(): out.append(f"{i.label}: \\{name} is missing")
        if (i.kind == "axioms") != bool(i.axioms): out.append(f"{i.label}: kind 'axioms' and \\axiom lines go together")
        for f in (f"tech/models/{i.folder}/model.py", f"tech/models/{i.folder}/picture.py", f"ideas/{i.folder}/tests/test_model.py"):
            if not (root / f).exists(): out.append(f"{i.label}: no {f}")
        text = root / f"ideas/{i.folder}/{i.folder}.tex"
        used = set(re.findall(r"\\([a-zA-Z]+)", re.sub(r"\$.*?\$", "", text.read_text() if text.exists() else "")))
        if used - COMMANDS: out.append(f"{i.label}: unknown command {sorted(used - COMMANDS)}")
        if not i.experiments: out.append(f"{i.label}: no experiment")
        seen.add(i.label)
    if not nx.is_directed_acyclic_graph(graph(ideas)): out.append("the ideas go round in a circle")
    return out

def main(argv):
    ideas = load()
    match argv:
        case ["check"]:
            bad = problems(ideas)
            print("\n".join(bad) or f"{len(ideas)} ideas, all rules hold")
            return bool(bad)
        case ["detach", name]:
            label = name.replace("_", "-")
            if label not in {i.label for i in ideas}: print(f"no idea called {name}"); return 1
            gone = falls(ideas, label)
            print(f"Without '{label}' you would have to rethink: " + (", ".join(i.label for i in ideas if i.label in gone) or "nothing"))
            print("Untouched: " + (", ".join(i.label for i in ideas if i.label not in gone | {label}) or "nothing"))
        case ["lean"]: print("import QuantPhilosophy\n" + "\n".join(f"#check @{d}\n#print axioms {d}" for i in ideas for d in i.lean))
        case _: print(__doc__); return 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
