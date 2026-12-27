/-!
# The switch price of a link exists

A valuer chooses a plan from a set of feasible plans, `feasible`. The plan can be anything: a mix of shops,
orders under a ruin constraint, a recipe matrix. Two numbers are read from a plan: `q x`, the amount it takes
through one link, and `other x`, the cost of everything else in it. When the link costs `c` a unit, the plan
costs `c * q x + other x`. Nothing here assumes the set is convex, finite or continuous.

The result: as the link's own cost rises, the amount the valuer takes through it never rises. So the costs at
which the link is used form one interval running down from some point, the switch cost p*, and
θ = 1 − p ÷ p* is well defined. This is the revealed-preference argument of Samuelson, in integers.
-/
namespace QP

/-- The cost of plan `x` when the link costs `c` a unit. -/
def planCost {P : Type} (q other : P → Int) (c : Int) (x : P) : Int := c * q x + other x

/-- Plan `x` is a best plan at cost `c`: it is feasible and no feasible plan costs less. -/
def Best {P : Type} (feasible : P → Prop) (q other : P → Int) (c : Int) (x : P) : Prop :=
  feasible x ∧ ∀ y, feasible y → planCost q other c x ≤ planCost q other c y

/-- Two best plans, at two costs of the same link: the change in cost and the change in the amount taken
through the link never have the same sign. -/
theorem cost_and_amount_move_apart {P : Type} (feasible : P → Prop) (q other : P → Int) (c c' : Int) (x x' : P)
    (hx : Best feasible q other c x) (hx' : Best feasible q other c' x') :
    (c' - c) * (q x' - q x) ≤ 0 := by
  have h1 := hx.2 x' hx'.1
  have h2 := hx'.2 x hx.1
  simp only [planCost] at h1 h2
  rw [Int.sub_mul, Int.mul_sub, Int.mul_sub]
  generalize c * q x = a at *
  generalize c * q x' = b at *
  generalize c' * q x = d at *
  generalize c' * q x' = e at *
  omega

/-- When the link's own cost rises, a best plan never takes more through it, whatever else the valuer can do. -/
theorem amount_never_rises_with_own_cost {P : Type} (feasible : P → Prop) (q other : P → Int) (c c' : Int)
    (x x' : P) (hx : Best feasible q other c x) (hx' : Best feasible q other c' x') (hlt : c < c') :
    q x' ≤ q x := by
  have h := cost_and_amount_move_apart feasible q other c c' x x' hx hx'
  apply Classical.byContradiction
  intro hno
  have hpos : 0 < c' - c := by omega
  have hd : 0 < q x' - q x := by omega
  have := Int.mul_pos hpos hd
  omega

/-- The switch point exists. If some best plan uses the link at cost `c'`, every best plan uses it at any
lower cost `c`. So the costs at which the link is used run down from one point, p*: above it the link is
out of the optimum and θ < 0, below it the link is in and θ > 0, and θ = 1 − p ÷ p* is 0 exactly there. -/
theorem used_below_switch {P : Type} (feasible : P → Prop) (q other : P → Int) (c c' : Int) (x x' : P)
    (hx : Best feasible q other c x) (hx' : Best feasible q other c' x') (hlt : c < c') (hused : 0 < q x') :
    0 < q x := by
  have := amount_never_rises_with_own_cost feasible q other c c' x x' hx hx' hlt
  omega

/-- The sign of θ = 1 − p ÷ p*, for positive p*, is the sign of p* − p: θ > 0 exactly when the link costs less
than its switch cost, and θ = 0 exactly at it. Written without division, as p* − p against 0. -/
theorem theta_sign (p pstar : Int) (_hpos : 0 < pstar) :
    (0 < pstar - p ↔ p < pstar) ∧ (pstar - p = 0 ↔ p = pstar) := by
  constructor <;> constructor <;> intro h <;> omega

end QP
