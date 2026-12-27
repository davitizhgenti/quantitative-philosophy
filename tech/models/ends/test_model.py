from itertools import combinations
from pathlib import Path
from hypothesis import given, strategies as st
from models.ends.model import BREAD, valued
from tools.js import ask, needs_node

PAGE = Path(__file__).parents[3] / "ideas/ends/without_the_end.slider.html"

things = st.sampled_from("abcdef")
graphs = st.dictionaries(things, st.sets(things))

def test_bread():
    assert valued(BREAD, {"staying alive"}) == {"staying alive", "eating", "bread", "wheat"}      # sand leads nowhere

@given(graphs)
def test_without_an_end_nothing_is_valued(g):
    assert valued(g, set()) == set()

@given(graphs, st.sets(things), things)
def test_a_new_end_never_makes_anything_worthless(g, ends, extra):
    assert valued(g, ends) <= valued(g, ends | {extra})

@needs_node
def test_the_experiment_uses_the_same_rule():
    serves = {**BREAD, "staying alive": set()}
    sets = [set(c) for n in range(4) for c in combinations(serves, n)]
    got = ask(PAGE, f"{[sorted(s) for s in sets]}.map(valued)")
    assert [set(g) for g in got] == [valued(serves, s) for s in sets]
