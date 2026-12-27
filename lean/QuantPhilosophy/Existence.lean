/-!
# Everything there is

Two small steps about the whole. They show that the idea is consistent with itself, not that it is true.
-/
namespace QP

/-- A collection of things: for each thing, whether it is in the collection. -/
abbrev Collection (T : Type) := T → Prop

/-- The whole: the collection that contains every thing there is. -/
def Existence (T : Type) : Collection T := fun _ => True

/-- If I exist, the whole is not empty. -/
theorem existence_is_not_empty {T : Type} (me : T) : ∃ x, Existence T x := ⟨me, trivial⟩

/-- However things are matched to collections of things, some collection is left out. So collections can't all
be things among the others, which is why the whole is not an ordinary set. This is Cantor's theorem. -/
theorem not_every_collection_is_a_thing {T : Type} (code : T → Collection T) :
    ∃ S : Collection T, ∀ t, code t ≠ S :=
  ⟨fun t => ¬ code t t, fun t h => iff_not_self (Iff.of_eq (congrFun h t))⟩

end QP
