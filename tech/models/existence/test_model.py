from pathlib import Path
from hypothesis import given, strategies as st
from models.existence.model import ASKED, WHOLE, believe, is_in
from tools.js import ask, needs_node

PAGE = Path(__file__).parents[3] / "ideas/existence/is_it_in.slider.html"

wholes = st.frozensets(st.text())

def test_the_example():
    assert is_in("the idea of a unicorn") and not is_in("a unicorn")
    assert is_in("me")                                          # so the whole isn't empty

@given(st.text(), wholes)
def test_yes_or_no_and_nothing_between(thing, whole):
    assert is_in(thing, whole) is True or is_in(thing, whole) is False

@given(st.text(), wholes)
def test_believing_adds_the_belief_and_never_the_thing(thing, whole):
    after = believe(thing, whole)
    assert is_in(f"the belief in {thing}", after)
    assert is_in(thing, after) == is_in(thing, whole)
    assert whole <= after

@needs_node
def test_the_experiment_gives_the_same_answers():
    whole = WHOLE
    for thing in ASKED: whole = believe(thing, whole)
    before, after, beliefs = ask(PAGE, "[ASKED.map(x => isIn(x, false)), ASKED.map(x => isIn(x, true)), ASKED.map(x => isIn('the belief in ' + x, true))]")
    assert before == [is_in(x) for x in ASKED]
    assert after == [is_in(x, whole) for x in ASKED]
    assert beliefs == [is_in(f"the belief in {x}", whole) for x in ASKED]
