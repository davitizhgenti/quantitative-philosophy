from itertools import combinations
from pathlib import Path
from hypothesis import given, strategies as st
from models.things.model import WORLD, groups, is_thing
from tools.js import ask, needs_node

PAGE = Path(__file__).parents[1] / "experiments/pick_a_part.html"
parts = st.frozensets(st.sampled_from(sorted(WORLD)), min_size=1)

def test_the_examples():
    assert is_thing(frozenset({3})) and is_thing(frozenset({3, 9}))        # a grain, and two far apart
    assert not is_thing(frozenset({"a unicorn"}))                          # not in existence, so not a part of it
    assert is_thing(WORLD) and not is_thing(frozenset())                   # existence is a thing, and nothing isn't

@given(parts, parts)
def test_a_part_of_a_thing_is_a_thing(a, b):
    if a & b: assert is_thing(a & b)

@given(parts, parts)
def test_things_together_are_a_thing_and_never_more_than_existence(a, b):
    assert is_thing(a | b) and a | b <= WORLD

def test_counting_the_groups():
    for n in range(9): assert groups(n) == sum(1 for k in range(1, n + 1) for _ in combinations(range(n), k))

@needs_node
def test_the_experiment_says_the_same():
    assert ask(PAGE, "[...Array(13).keys()].map(n => [isThing(n), groups(n)])") == [[is_thing(frozenset(range(n))), groups(n)] for n in range(13)]
