/-
Note XII, Section 4.2.  A numeric version of the two scans, for arbitrary
numbers of demands and blocks. Supply counts are indexed by demand number.
A comparison certificate records the accumulated demand totals of blocks
ordered by first use. Derivation of such a certificate from an admissible
partition and the geometric application are arguments in the paper.
Lean 4.20.0, Init only.
-/
import Init
set_option autoImplicit false
namespace Scans

def inc (S : Nat → Int) : Prop := ∀ a b, a ≤ b → S a ≤ S b

/-- The correction for each opening is −2 for high and +2 for low. -/
def step (S : Nat → Int) (q : Int) (j g : Nat) : Nat :=
  (S (g+1) + q * (↑j+1)).toNat

/-- Stop when the accumulated capacity covers the demand. -/
def greedy (S : Nat → Int) (q : Int) (N : Nat) : Nat → Nat
  | 0 => 0
  | j+1 =>
      let g := greedy S q N j
      if N ≤ g then g else step S q j g

/-- The first j+1 comparison blocks must open by demand R j + 1.
The supplies that early bound their total demand capacity. -/
def comparison (S : Nat → Int) (q : Int) (R : Nat → Nat) (C : Nat) : Prop :=
  R 0 = 0 ∧ ∀ j, j < C → R (j+1) ≤ step S q j (R j)

theorem monotone_step {S : Nat → Int} (h : inc S) (q : Int) (j a b : Nat)
    (hab : a ≤ b) : step S q j a ≤ step S q j b := by
  have h' := h (a+1) (b+1) (by omega)
  unfold step
  omega

theorem dominates {S : Nat → Int} {q : Int} {C : Nat} {R : Nat → Nat}
    (h : inc S) (cert : comparison S q R C) (N j : Nat) (hj : j ≤ C) :
    N ≤ greedy S q N j ∨ R j ≤ greedy S q N j := by
  induction j with
  | zero => simp [greedy, cert.1]
  | succ j ih =>
    have ih' := ih (by omega)
    rw [greedy]
    split
    · exact Or.inl (by assumption)
    · exact Or.inr (Nat.le_trans (cert.2 j (by omega))
        (monotone_step h q j _ _ (by omega)))

theorem covers {S : Nat → Int} {q : Int} {N C : Nat} {R : Nat → Nat}
    (h : inc S) (cert : comparison S q R C) (done : N ≤ R C) :
    N ≤ greedy S q N C := by
  have := dominates h cert N C (by omega)
  omega

/-- With correction −2, a failed opening before the end would prevent
any later increase beyond the current capacity. -/
theorem stuck {S : Nat → Int} {N j : Nat} (h : inc S)
    (need : greedy S (-2) N j < N)
    (bad : greedy S (-2) N (j+1) ≤ greedy S (-2) N j)
    (l : Nat) (hj : j ≤ l) :
    greedy S (-2) N l ≤ greedy S (-2) N j := by
  let g := greedy S (-2) N j
  have b : step S (-2) j g ≤ g := by
    rw [greedy] at bad
    rw [if_neg (Nat.not_le_of_lt need)] at bad
    exact bad
  obtain ⟨a, rfl⟩ := Nat.exists_eq_add_of_le hj
  clear hj
  induction a with
  | zero => exact Nat.le_refl _
  | succ a ih =>
    rw [Nat.add_succ]
    have m := monotone_step h (-2) (j+a) _ _ ih
    have bound : step S (-2) (j+a) g ≤ g := by
      unfold step at b ⊢
      omega
    rw [greedy]
    split
    · exact ih
    · exact Nat.le_trans m bound

theorem high_progress {S : Nat → Int} {N C j : Nat} {R : Nat → Nat}
    (h : inc S) (cert : comparison S (-2) R C) (done : N ≤ R C)
    (hj : j < C) (need : greedy S (-2) N j < N) :
    greedy S (-2) N j < greedy S (-2) N (j+1) := by
  have finish := covers h cert done
  by_cases b : greedy S (-2) N (j+1) ≤ greedy S (-2) N j
  · have := stuck h need b C (by omega)
    omega
  · omega

theorem low_progress {S : Nat → Int} (h : inc S) (h0 : 0 ≤ S 1)
    (N j : Nat) (need : greedy S 2 N j < N) :
    greedy S 2 N j < greedy S 2 N (j+1) := by
  induction j with
  | zero =>
    simp only [greedy] at need ⊢
    rw [if_neg (Nat.not_le_of_lt need)]
    simp only [step, Nat.zero_add]
    omega
  | succ j ih =>
    have prev : greedy S 2 N j < N := by
      rw [greedy] at need
      split at need <;> omega
    have nxt : greedy S 2 N (j+1) = step S 2 j (greedy S 2 N j) := by
      rw [greedy, if_neg (Nat.not_le_of_lt prev)]
    have m := monotone_step h 2 (j+1) _ _ (Nat.le_of_lt (ih prev))
    have a : step S 2 j (greedy S 2 N j) < step S 2 (j+1) (greedy S 2 N j) := by
      have hz := h 1 (greedy S 2 N j + 1) (by omega)
      unfold step
      omega
    conv => rhs; rw [greedy, if_neg (Nat.not_le_of_lt need)]
    omega

#print axioms monotone_step
#print axioms dominates
#print axioms covers
#print axioms stuck
#print axioms high_progress
#print axioms low_progress
end Scans
