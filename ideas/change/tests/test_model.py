from pathlib import Path
from hypothesis import given, settings, strategies as st
from models.change.model import HIGH, START, WIDE, later, step
from tools.js import ask, needs_node

PAGE = Path(__file__).parents[1] / "experiments/one_cause.html"
cells = st.tuples(st.integers(0, WIDE - 1), st.integers(0, HIGH - 1))
worlds, moments = st.frozensets(cells, max_size=60), st.integers(0, 12)

def test_known_shapes():
    block, line = frozenset({(4, 4), (5, 4), (4, 5), (5, 5)}), frozenset({(4, 5), (5, 5), (6, 5)})
    assert step(block) == block                                            # nothing around it makes it change
    assert step(line) == {(5, 4), (5, 5), (5, 6)} and later(line, 2) == line

@given(worlds, moments, moments)
def test_the_same_causes_have_the_same_effects(world, a, b):
    assert later(world, a + b) == later(later(world, a), b)                # it matters how things are now, not how they came to be

@given(worlds, cells)
def test_an_effect_starts_next_to_its_cause(world, cell):
    x, y = cell
    near = {((x + a) % WIDE, (y + b) % HIGH) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    assert step(world) ^ step(world ^ {cell}) <= near

def test_nothing_comes_from_nothing():
    assert later(frozenset(), 10) == frozenset()

@needs_node
def test_the_experiment_does_the_same():
    show = lambda w: sorted(y * WIDE + x for x, y in w)
    changed = START ^ {(12, 6)}
    got = ask(PAGE, "[START, flip(START, 12 + 6 * WIDE)].map(w => [0, 1, 7, 40].map(n => later(w, n)))")
    assert got == [[show(later(w, n)) for n in (0, 1, 7, 40)] for w in (START, changed)]
