/-
Note XIII. The arithmetic of the strict-exchange argument and the
threshold rule. Lean 4.20, Init only. Use additive valuations with
denominators cleared. No model of the Hodge lattices is postulated here.

The valued field arguments, the Cramer estimates and the production of
the inputs to these lemmas are in the paper. Variables for valuations of
zero coefficients can instead be taken to be a sufficiently large lower
bound when only a strict lower bound is used.
-/
import Init
set_option autoImplicit false
namespace Valuations

/-- If v(z-z') > min(v(z),v(z')), the two valuations agree.
The hypothesis records the conclusion of the strong triangle inequality
when the two input valuations differ. -/
theorem close_pair (x y z : Int) (h : x ≠ y → z = min x y)
    (e : Int) (he : 0 ≤ e) (b : min x y + e < z) :
    x = y ∧ x + e < z := by
  by_cases H : x = y
  · subst y
    omega
  · have := h H
    omega

/-- Compare coefficients of (a-c)A = a f_a0 - c f_c0 on A.
The two bounds involve opposite weights. -/
theorem cramer (a c u v x y d e : Int)
    (wu : e < u) (wv : e < v)
    (left : v < x) (right : u < y)
    (ultra : min (a+x) (c+y) ≤ d) :
    min a c + e < d := by
  omega

/-- A single dominant summand determines the valuation, even if the
others cancel among themselves. -/
def plusVal (a b c : Int) : Prop :=
  min a b ≤ c ∧ (a ≠ b → c = min a b)

theorem leading (a b c : Int) (sum : plusVal a b c) (h : a < b) :
    c = a := by
  have := sum.2 (by omega)
  omega

/-- The three translated coefficients of H in the unit normalization.
Here h2, h1, h0 are their valuations. g and t are the two Cramer
coefficient valuations and d = v(a-b). -/
theorem coefficients (e g t d h2 h1 h0 s : Int)
    (he : 0 ≤ e) (hg : e < g) (ht : e < t) (hd : e < d)
    (c2 : plusVal 0 s (h2-e)) (hs : min g t ≤ s)
    (c1 : min d (min g t) ≤ h1-e)
    (c0 : g+d ≤ h0-e) :
    h2 = e ∧ 2*e < h1 ∧ 3*e < h0 := by
  have := leading 0 s (h2-e) c2 (by omega)
  omega

/-- From H to the pin polynomial at a translated origin. Only the
quadratic coefficient requires a noncancellation equality. -/
theorem translated (e h2 h1 h0 a2 a1 p2 p1 p0 : Int)
    (b : h2 = e ∧ 2*e < h1 ∧ 3*e < h0)
    (ja : e < a2) (jb : 2*e < a1)
    (q : plusVal h2 a2 p2) (l : min h1 a1 ≤ p1) (c : h0 = p0) :
    p2 = e ∧ 2*e < p1 ∧ 3*e < p0 := by
  have := leading h2 a2 p2 q (by omega)
  omega

/-- Recover the unique outlying pin using only Vieta and unequal
valuation sums. x,y,z are the three ordered valuations of the translated
pins. If x < y there is a unique smallest summand in the sum of roots.
If y < z there is a unique smallest product in the linear coefficient.
This argument works in residue characteristic two and with negative
initial pin valuations. -/
theorem one_pin (e x y z v2 v1 v0 : Int)
    (xy : x ≤ y) (yz : y ≤ z)
    (coeff : v2 = e ∧ 2*e < v1 ∧ 3*e < v0)
    (sum : x ≤ v2) (sole : x < y → v2 = x)
    (pair : y < z → v1 = x+y) (product : v0 = x+y+z) :
    x = e ∧ e < y ∧ e < z := by
  by_cases h : x < y
  · have := sole h
    omega
  · by_cases j : y < z
    · have := pair j
      omega
    · omega

/-- The test in coordinates of the original slopes. -/
theorem recover (a n k q b c l0 l1 l2 : Int)
    (qa : q = 3*a) (hk : 0 ≤ k)
    (pins : l0-a = k ∧ k < l1-a ∧ k < l2-a)
    (ab : a+k < b) (ac : a+k < c) :
    0 ≤ l0-a ∧ l0 < min l1 l2 ∧ l0 < min b c ∧
      n+q+(l0-a) = n+2*a+l0 := by
  omega

/-- Column sums on crossing a translated wall. -/
theorem lower_change (a x h w : Int) (wall : a = x-h) :
    w+x-h = w+a := by omega

theorem upper_change (a x y h w : Int) (wall : a = y+h) :
    w+x-h = w-a+x+y := by omega

def entry (b t h : Int) : Int := b - max 0 (h-t)

theorem step (b t h : Int) :
    entry b t h - entry b t (h+1) = if t ≤ h then 1 else 0 := by
  unfold entry
  split <;> omega

def total (h : Int) : List (Int × Int) → Int
  | [] => 0
  | (b,t)::xs => entry b t h + total h xs

def count (h : Int) : List (Int × Int) → Int
  | [] => 0
  | (_,t)::xs => (if t ≤ h then 1 else 0) + count h xs

theorem ratio (h : Int) (xs : List (Int × Int)) :
    total h xs - total (h+1) xs = count h xs := by
  induction xs with
  | nil => simp [total, count]
  | cons a xs ih =>
    rcases a with ⟨b,t⟩
    simp only [total,count]
    have := step b t h
    omega

theorem bound (h : Int) (xs : List (Int × Int)) :
    0 ≤ count h xs ∧ count h xs ≤ xs.length := by
  induction xs with
  | nil => simp [count]
  | cons a xs ih =>
    rcases a with ⟨b,t⟩
    simp only [count,List.length_cons]
    split <;> omega

def film : List (Int × Int) := [(5,2),(6,2),(6,3),(7,3),(6,4)]

theorem film_index :
    (List.range 8).map (fun h : Nat => 27 + total (Int.ofNat h) film) = [57,57,57,55,51,46,41,36] ∧
    (7:Nat) ^ (count 4 film).toNat = 16807 := by decide

#print axioms close_pair
#print axioms cramer
#print axioms leading
#print axioms coefficients
#print axioms translated
#print axioms one_pin
#print axioms recover
#print axioms lower_change
#print axioms upper_change
#print axioms step
#print axioms ratio
#print axioms bound
#print axioms film_index
end Valuations

