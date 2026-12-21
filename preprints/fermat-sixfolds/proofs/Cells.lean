/-
  A conditional combinatorial step in Section 6 of paper.pdf.
  Lean 4.20.0, Init only. No Hodge-theoretic assumptions are formalized here.

  Clear all denominators by the same positive integer. A full letter
  contributes one nonzero signed weight to each of three tests. The
  hypotheses at the end identify the exact projection inputs still
  required from the paper.
-/
import Init

namespace Fermat420

structure Letter where
  n : Nat
  cell : Nat
  w105 : Int
  w140 : Int
  w60 : Int
  nz140 : w140 ≠ 0
  nz60 : w60 ≠ 0

-- Cell numbers 0,1,2 form the first row. No bound on cell is needed.
def cell (k : Nat) (x : Letter) : Prop := 420 ∣ x.n ∧ x.cell = k
instance (k : Nat) : DecidablePred (cell k) :=
  fun x => inferInstanceAs (Decidable (420 ∣ x.n ∧ x.cell = k))

def extra (d : Nat) (x : Letter) : Prop := d ∣ x.n ∧ ¬420 ∣ x.n
instance (d : Nat) : DecidablePred (extra d) :=
  fun x => inferInstanceAs (Decidable (d ∣ x.n ∧ ¬420 ∣ x.n))

def count (P : Letter → Prop) [DecidablePred P] : List Letter → Nat
  | [] => 0
  | x :: xs => (if P x then 1 else 0) + count P xs

def value (w : Letter → Int) (k : Nat) : List Letter → Int
  | [] => 0
  | x :: xs => (if cell k x then w x else 0) + value w k xs

theorem occupied (w : Letter → Int) (k : Nat) (xs : List Letter)
    (hv : value w k xs ≠ 0) : count (cell k) xs ≥ 1 := by
  induction xs with
  | nil => simp [value] at hv
  | cons x xs ih =>
    by_cases h : cell k x
    · simp [count, h]
    · simp [count, value, h] at hv ⊢
      exact ih hv

theorem zero_sum (w : Letter → Int) (k : Nat) (xs : List Letter)
    (hc : count (cell k) xs = 0) : value w k xs = 0 := by
  by_cases h : value w k xs = 0
  · exact h
  · have := occupied w k xs h
    omega

theorem single (w : Letter → Int) (nz : ∀ x, w x ≠ 0) (k : Nat) (xs : List Letter)
    (hc : count (cell k) xs = 1) : value w k xs ≠ 0 := by
  induction xs with
  | nil => simp [count] at hc
  | cons x xs ih =>
    by_cases h : cell k x
    · simp [count, h] at hc
      simp [value, h, zero_sum w k xs hc, nz x]
    · simp [count, value, h] at hc ⊢
      exact ih hc

private theorem oneCell (k : Nat) :
    (if k = 0 then 1 else 0) + (if k = 1 then 1 else 0) +
    (if k = 2 then 1 else 0) + (if k = 3 then 1 else 0) +
    (if k = 4 then 1 else 0) + (if k = 5 then 1 else 0) ≤ 1 := by
  by_cases a : k = 0
  · simp [a]
  by_cases b : k = 1
  · simp [b]
  by_cases c : k = 2
  · simp [c]
  by_cases d : k = 3
  · simp [d]
  by_cases e : k = 4
  · simp [e]
  by_cases f : k = 5
  · simp [f]
  simp [a,b,c,d,e,f]

private theorem oneExtra (n : Nat) (hn : ¬420 ∣ n) :
    (if 105 ∣ n then 1 else 0) + (if 140 ∣ n then 1 else 0) +
    (if 60 ∣ n then 1 else 0) ≤ 1 := by
  have a : 105 ∣ n → 140 ∣ n → False :=
    fun h g => hn (show 420 ∣ n from Nat.lcm_dvd h g)
  have b : 105 ∣ n → 60 ∣ n → False :=
    fun h g => hn (show 420 ∣ n from Nat.lcm_dvd h g)
  have c : 140 ∣ n → 60 ∣ n → False :=
    fun h g => hn (show 420 ∣ n from Nat.lcm_dvd h g)
  by_cases x : 105 ∣ n
  · simp [x, show ¬140 ∣ n from a x, show ¬60 ∣ n from b x]
  by_cases y : 140 ∣ n
  · simp [x, y, show ¬60 ∣ n from c y]
  by_cases z : 60 ∣ n <;> simp [x,y,z]

theorem disjoint (xs : List Letter) :
    count (cell 0) xs + count (cell 1) xs + count (cell 2) xs +
    count (cell 3) xs + count (cell 4) xs + count (cell 5) xs +
    count (extra 105) xs + count (extra 140) xs + count (extra 60) xs ≤ xs.length := by
  induction xs with
  | nil => simp [count]
  | cons x xs ih =>
    have bound :
        (if cell 0 x then 1 else 0) + (if cell 1 x then 1 else 0) +
        (if cell 2 x then 1 else 0) + (if cell 3 x then 1 else 0) +
        (if cell 4 x then 1 else 0) + (if cell 5 x then 1 else 0) +
        (if extra 105 x then 1 else 0) + (if extra 140 x then 1 else 0) +
        (if extra 60 x then 1 else 0) ≤ 1 := by
      by_cases hf : 420 ∣ x.n
      · simp only [cell, extra, hf, true_and, not_true, and_false, if_false]
        simpa only [Nat.add_zero] using oneCell x.cell
      · simp only [cell, extra, hf, false_and, not_false_eq_true, and_true, if_false]
        simpa only [Nat.zero_add] using oneExtra x.n hf
    simp only [count, List.length_cons]
    omega

-- For the missing primes 2,3,7, the operator on coefficient vectors is
-- precomposition by that prime (the action on letters used the inverse).
-- In row-major order, the entries below are the resulting signed indices.
-- Independent finite check of the three signed index lists. Index 0
-- means the first coordinate. The value ±(i+1) stores a sign and an
-- index so that the sign is visible even at index 0.
def signAt (p a : Nat) : Int := if 2 * (a % p) < p then 1 else -1
def indexAt (p a : Nat) := min (a % p) (p - a % p) - 1
def signedIndex (s k : Nat) : Int :=
  let a := if s = 7 then k+1 else k/3 + 1
  let b := k%3 + 1
  let sign := (if s = 3 then 1 else signAt 3 s) *
              (if s = 2 then 1 else signAt 4 s) * signAt 5 (s*a) *
              (if s = 7 then 1 else signAt 7 (s*b))
  let i := if s = 7 then indexAt 5 (s*a)
           else 3 * indexAt 5 (s*a) + indexAt 7 (s*b)
  sign * Int.ofNat (i+1)

theorem permutations :
    (List.range 6).map (signedIndex 2) = [-5,6,4,2,-3,-1] ∧
    (List.range 6).map (signedIndex 3) = [6,-4,5,-3,1,-2] ∧
    (List.range 2).map (signedIndex 7) = [-2,1] := by decide +kernel

def fixed105 (v : Nat → Int) : Prop :=
  v 0 = -v 4 ∧ v 1 = v 5 ∧ v 2 = v 3 ∧
  v 3 = v 1 ∧ v 4 = -v 2 ∧ v 5 = -v 0

def fixed140 (v : Nat → Int) : Prop :=
  v 0 = v 5 ∧ v 1 = -v 3 ∧ v 2 = v 4 ∧
  v 3 = -v 2 ∧ v 4 = v 0 ∧ v 5 = -v 1

def fixed60 (a b : Int) : Prop := a = -b ∧ b = a

def s105 (xs : List Letter) (k : Nat) := value Letter.w105 k xs
def s140 (xs : List Letter) (k : Nat) := value Letter.w140 k xs
def t (xs : List Letter) (k : Nat) := value Letter.w60 k xs
def firstRow (xs : List Letter) := t xs 0 + t xs 1 + t xs 2
def secondRow (xs : List Letter) := t xs 3 + t xs 4 + t xs 5

-- These five inputs correspond to Lemma 6.1, the three equations (17)
-- when no nonfull term contributes, and the row test at order 420.
theorem at_least_nine (xs : List Letter)
    (rect : ∀ k, k < 6 → s105 xs k ≠ 0)
    (h105 : count (extra 105) xs = 0 → fixed105 (s105 xs))
    (h140 : count (extra 140) xs = 0 → fixed140 (s140 xs))
    (h60 : count (extra 60) xs = 0 → fixed60 (firstRow xs) (secondRow xs))
    (rows : t xs 0 = t xs 1 ∧ t xs 1 = t xs 2) :
    9 ≤ xs.length := by
  have c0 := occupied Letter.w105 0 xs (rect 0 (by decide))
  have c1 := occupied Letter.w105 1 xs (rect 1 (by decide))
  have c2 := occupied Letter.w105 2 xs (rect 2 (by decide))
  have c3 := occupied Letter.w105 3 xs (rect 3 (by decide))
  have c4 := occupied Letter.w105 4 xs (rect 4 (by decide))
  have c5 := occupied Letter.w105 5 xs (rect 5 (by decide))
  have bound := disjoint xs
  by_cases plenty : 9 ≤ xs.length
  · exact plenty
  have one : count (cell 0) xs = 1 ∨ count (cell 1) xs = 1 ∨ count (cell 2) xs = 1 := by
    omega
  have a : count (extra 105) xs ≠ 0 := by
    intro h
    have f := h105 h
    unfold fixed105 at f
    have := rect 0 (by decide)
    omega
  have b : count (extra 140) xs ≠ 0 := by
    intro h
    have f := h140 h
    unfold fixed140 s140 at f
    have nz := fun k => single Letter.w140 Letter.nz140 k xs
    rcases one with h0 | h1 | h2
    · have := nz 0 h0
      omega
    · have := nz 1 h1
      omega
    · have := nz 2 h2
      omega
  have c : count (extra 60) xs ≠ 0 := by
    intro h
    have f := h60 h
    unfold fixed60 firstRow at f
    unfold t at f rows
    have nz := fun k => single Letter.w60 Letter.nz60 k xs
    rcases one with h0 | h1 | h2
    · have := nz 0 h0
      omega
    · have := nz 1 h1
      omega
    · have := nz 2 h2
      omega
  omega

#print axioms at_least_nine

end Fermat420
