from hypothesis import given, strategies as st
from ideas.ends.model import BREAD, valued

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
