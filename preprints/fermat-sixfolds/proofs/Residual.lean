/-
  The last finite contradictions in several arguments of Sections 5 and 9.1.
  Lean 4.20.0, Init only. These are implications from the stated arithmetic
  hypotheses, not a derivation of those hypotheses from a balanced word.
-/
import Init

namespace Residual

-- In equation (15) at 13, take the three cycles of multiplication by 5.
-- Each is in the form a,b,-a,-b. A change means a nonzero coordinate
-- of the difference on the left.
def changes (a b : Int) : Nat :=
  (if a = b then 0 else 1) + (if b = -a then 0 else 1) +
  (if -a = -b then 0 else 1) + (if -b = a then 0 else 1)

theorem cycles13 :
    (List.range 4).map (fun i => 5^i % 13) = [1,5,12,8] ∧
    (List.range 4).map (fun i => 2*5^i % 13) = [2,10,11,3] ∧
    (List.range 4).map (fun i => 4*5^i % 13) = [4,7,9,6] := by decide +kernel

theorem twoChanges (a b : Int) (h : a ≠ 0) : 2 ≤ changes a b := by
  unfold changes
  split <;> split <;> split <;> split <;> omega

theorem impossible13 (a b c d e f : Int) (ha : a ≠ 0) (hc : c ≠ 0) (he : e ≠ 0)
    (support : changes a b + changes c d + changes e f ≤ 4) : False := by
  have := twoChanges a b ha
  have := twoChanges c d hc
  have := twoChanges e f he
  omega

-- At 7 the order-three orbit is {1,2,4}. Three doubled odd integers
-- cannot have sum zero.
theorem impossible7 (a b c x y z : Int) (h : a + b + c = 0)
    (ha : a = 4*x+2) (hb : b = 4*y+2) (hc : c = 4*z+2) : False := by omega

-- At 23 normalize the starting position of the sole H contribution
-- to index 0 in the 3-cycle. Multiplication by 2 is a shift by seven.
theorem cycle23 :
    (List.range 11).map (fun i => 3^i % 23) =
      [1,3,9,4,12,13,16,2,6,18,8] ∧ 3^11 % 23 = 1 := by decide +kernel

def sum11 (d : Nat → Int) :=
  d 0 + d 1 + d 2 + d 3 + d 4 + d 5 + d 6 + d 7 + d 8 + d 9 + d 10

def jumps23 (d : Nat → Int) (atZero atSeven : Int) : Prop :=
  d 10 - d 0 = atZero ∧ d 0 = d 1 ∧ d 1 = d 2 ∧ d 2 = d 3 ∧
  d 3 = d 4 ∧ d 4 = d 5 ∧ d 5 = d 6 ∧ d 6 - d 7 = atSeven ∧
  d 7 = d 8 ∧ d 8 = d 9 ∧ d 9 = d 10

theorem impossible23_noH (d : Nat → Int) (h : jumps23 d 0 0)
    (nonzero : d 0 ≠ 0) (small : -3 ≤ sum11 d ∧ sum11 d ≤ 3) : False := by
  unfold jumps23 at h
  unfold sum11 at small
  omega

theorem impossible23_one (d : Nat → Int) (a : Int) (nz : a ≠ 0)
    (h : jumps23 d (2*a) 0) : False := by
  unfold jumps23 at h
  omega

theorem impossible23_two (d : Nat → Int) (a : Int) (sign : a = 1 ∨ a = -1)
    (h : jumps23 d (2*a) (-2*a)) (small : sum11 d = 1 ∨ sum11 d = -1) :
    False := by
  unfold jumps23 at h
  unfold sum11 at small
  omega

-- The product of a sign and its inverse is immaterial for the intervals
-- at 17. Number the positive interval by 0,...,7. Every positive position
-- would have a positive partner six steps away in one of the two directions.
theorem step17 : 3^6 % 17 = 15 ∧ 3^8 % 17 = 16 := by decide +kernel

theorem impossible17 (partner : ∀ i : Nat, i < 8 →
    (i+6) % 16 < 8 ∨ (i+10) % 16 < 8) : False := by
  have := partner 2 (by decide)
  omega

-- The sign-changing powers used to exclude a nonzero invariant vector.
theorem signPowers :
    2^5 % 11 = 10 ∧ 2^6 % 13 = 12 ∧ 3^9 % 19 = 18 ∧
    3^14 % 29 = 28 ∧ 3^15 % 31 = 30 := by decide +kernel

#print axioms impossible13
#print axioms impossible23_two

end Residual
