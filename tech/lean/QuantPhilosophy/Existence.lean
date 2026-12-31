/-!
# Everything there is

What follows from the axioms of the Existence page. Each axiom is written as an assumption of the theorem that
uses it, so the proofs show what follows from the axioms, not that the axioms are true.
-/
namespace QP

/-- A collection of things: for each thing, whether it is in the collection. -/
abbrev Collection (T : Type) := T → Prop

/-- Axiom 2: a collection is the whole when whatever exists is in it, and whatever doesn't, isn't. -/
def IsWhole {T : Type} (Exists_ whole : Collection T) : Prop := ∀ x, whole x ↔ Exists_ x

/-- I exist (axiom 1), so I am in the whole (axiom 2), so it is not empty: existence exists. -/
theorem existence_exists {T : Type} (Exists_ whole : Collection T) (me : T)
    (axiom1 : Exists_ me) (axiom2 : IsWhole Exists_ whole) : ∃ x, whole x :=
  ⟨me, (axiom2 me).mpr axiom1⟩

/-- There is only one whole: two would have the same things in them, so they are the same. -/
theorem only_one_whole {T : Type} (Exists_ a b : Collection T)
    (ha : IsWhole Exists_ a) (hb : IsWhole Exists_ b) : a = b :=
  funext fun x => propext ((ha x).trans (hb x).symm)

/-- However things are matched to collections of things, some collection is left out. So collections can't all
be members among the others. The whole is a part of itself, as every collection is, but that doesn't make it one of its own members. This is Cantor's theorem. -/
theorem not_every_collection_is_a_member {T : Type} (code : T → Collection T) :
    ∃ S : Collection T, ∀ t, code t ≠ S :=
  ⟨fun t => ¬ code t t, fun t h => iff_not_self (Iff.of_eq (congrFun h t))⟩

end QP
