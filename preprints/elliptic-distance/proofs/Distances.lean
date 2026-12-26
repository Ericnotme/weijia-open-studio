/-
  Note XI. Selected arithmetic steps for arbitrary integers.
  Lean 4.20.0, Init only. Symbols such as redSum denote sums already
  evaluated in the paper. Existence of the paths, the Hodge group,
  algebraicity and the determinant argument are outside this file.
-/
import Init
set_option autoImplicit false
namespace Distances

/-- Contribution of one edge in the descent through a balanced block. -/
theorem edge (red blue : Int) (hr : 0 < red)
    (h : blue ≤ red) :
    blue - red + 1 ≤ (if blue = 0 then 0 else 1) := by
  split <;> omega

/-- The coefficient bound obtained from the second evaluation. -/
theorem balanced (r h g M redSum redD blueD extra c : Int)
    (hp : blueD-redD ≤ M) (he : 0 ≤ extra)
    (hc : 0 ≤ c+(redSum-redD)+blueD) :
    r+h-g-M ≤ c + r + redSum + (h-g) + extra := by
  omega

/-- Recovering the positive part bound, one summand at a time. -/
theorem swap_step (d : Int) :
    max d (-d) + d = 2 * max 0 d := by
  omega

/-- At the blue node the two sums for the remaining red and blue
    labels cancel exactly. -/
theorem blue (r ij ik jk redI redJ blueJ : Int) :
    (ij+redJ+blueJ) - (r+redI+blueJ) + redI-redJ+ik-jk
    = -(r+jk-ij-ik) := by
  omega

/-- At the red node the terms indexed by the other red labels and
    the blue labels other than b cancel. -/
theorem red_expansion
    (r ij ik ia ab ib aj ak delta redA redI blueA : Int) :
    (ia+ab+redA+blueA) + (delta-r-redI-ib-blueA)
      + (redI-redA+ij+ik-aj-ak)
    = -r+ij+ik+delta+ia+ab-ib-aj-ak := by
  omega

/-- Bounds from the common-path inequalities for j and k. -/
theorem branch (aj ak ab jk U : Int)
    (h : min aj ak ≤ jk) (hj : aj ≤ ab+U) (hk : ak ≤ ab+U) :
    aj+ak-jk ≤ ab+U := by
  omega

/-- The estimate for the valuation of a red-node summand. -/
theorem red (r ij ik jk ia ab ib aj ak delta U : Int)
    (hU : 0 ≤ U) (hs : 2*max 0 (ib-ia)+2*U ≤ delta)
    (hb : aj+ak-jk ≤ ab+U) :
    -(r+jk-ik-ij) ≤ -r+ij+ik+delta+ia+ab-ib-aj-ak := by
  omega

/-- For the explicit family, subtract the common depth m*v(N)
    before bounding the sum of absolute differences. -/
theorem spacing (f ri rj sumI sumJ budget : Int)
    (hi : sumI ≤ f) (hj : sumJ ≤ f) (hd : budget ≤ sumI+sumJ)
    (gap : ri+2*f ≤ rj) :
    budget ≤ rj-ri := by
  omega

end Distances

#print axioms Distances.edge
#print axioms Distances.balanced
#print axioms Distances.swap_step
#print axioms Distances.blue
#print axioms Distances.red_expansion
#print axioms Distances.branch
#print axioms Distances.red
#print axioms Distances.spacing
