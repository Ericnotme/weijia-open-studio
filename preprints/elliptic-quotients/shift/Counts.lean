/-
Arithmetic accompanying the appendix to Note XII.
These statements neither construct elliptic curves nor formalize
the cohomological comparison or the geometric generating sets.
-/
import Init
set_option autoImplicit false
set_option maxHeartbeats 5000000
set_option maxRecDepth 12000

namespace RingCounts

/-- At each codimension read the entries of the two rows. -/
def tally (f : Nat → Nat → Nat) : List (Nat × Nat) → Nat
  | [] => 0
  | (a,b) :: xs => f a b + tally f xs

def left (a _ : Nat) := a
def right (_ b : Nat) := b
def surplus (a b : Nat) := a-b
def deficit (a b : Nat) := b-a

theorem by_column (a b : Nat) :
    max a b = b + surplus a b ∧ max a b = a + deficit a b := by
  unfold surplus deficit
  omega

theorem whole_rows (t : List (Nat × Nat)) :
    tally max t = tally right t + tally surplus t ∧
    tally max t = tally left t + tally deficit t := by
  induction t with
  | nil => simp [tally]
  | cons x xs ih =>
    obtain ⟨a,b⟩ := x
    have h := by_column a b
    simp only [tally, left, right]
    omega

/-- The gap identity in Section 4. It uses both signs, regardless of
which row supplies the larger total number of generators. -/
theorem gap (t : List (Nat × Nat)) :
    tally max t - max (tally left t) (tally right t) =
    min (tally surplus t) (tally deficit t) := by
  have h := whole_rows t
  omega

theorem two_bounds (t : List (Nat × Nat)) (c : Nat)
    (hs : c ≤ tally surplus t) (hd : c ≤ tally deficit t) :
    c + max (tally left t) (tally right t) ≤ tally max t := by
  have h := whole_rows t
  omega

/-- Pascal's recurrence, with out-of-range entries zero. -/
def choose : Nat → Nat → Nat
  | _,0 => 1
  | 0,_+1 => 0
  | n+1,k+1 => choose n k + choose n (k+1)

def sumTo (f : Nat → Nat) : Nat → Nat
  | 0 => f 0
  | n+1 => sumTo f n + f (n+1)

def extra (m a : Nat) : Nat :=
  sumTo (fun i => if 1 ≤ i ∧ i ≤ a ∧ a < i + m - 2 then
                    choose (m-3) i else 0) (m-3)

def rank (M s m : Nat) : Nat :=
  if m = 1 then choose (2*M+1) 2
  else choose (2*M) (2*m) +
    sumTo (fun a => choose s a * choose (2*M-2-s) (2*m-2-a) * extra m a) (2*m-2)

def line (M s : Nat) := (List.range M).map (fun i => rank M s (i+1))

theorem cut_two : line 6 2 = [78,495,924,677,182,7] := by decide +kernel
theorem cut_three : line 6 3 = [78,495,924,663,198,8] := by decide +kernel

def exampleRows := (line 6 2).zip (line 6 3)

theorem example_counts :
    tally max exampleRows = 2380 ∧
    max (tally left exampleRows) (tally right exampleRows) = 2366 ∧
    tally surplus exampleRows = 14 ∧ tally deficit exampleRows = 17 := by
  rw [exampleRows, cut_two, cut_three]
  decide +kernel

theorem example_gap :
    tally max exampleRows - max (tally left exampleRows) (tally right exampleRows) = 14 := by
  rw [gap, example_counts.2.2.1, example_counts.2.2.2]
  decide +kernel

/-- Several numerical inequalities in the unrestricted z argument. -/
theorem gap_ranges (z a c : Int) (hz : z ≥ 30) (ha : 0 ≤ a) (ha' : a ≤ z)
    (hc : c ≤ 5) :
    let b := 7*z-7
    let q := 2*z+8
    b-q+1 ≥ 2*q ∧ q-a-c ≥ z+3 ∧ 2*(2*z+7) ≤ b ∧ 4*z-3 ≥ 3*(z+1) ∧
    (2*a ≤ z → a+1 ≤ 2*(z-a)) ∧ (2*a > z → z+2-a ≤ a+1) := by
  dsimp
  omega

/-- Multiply the coefficient estimate for the negative sum by 96z. -/
theorem negative_budget (z : Int) (hz : 30 ≤ z) :
    6*(6*z+12)+12*z+3*z < 64*z := by omega

/-- Scale estimates used for the reduction to two basic blocks. -/
theorem lower_products (d m B L w : Int) (hd : d ≤ m-3)
    (hB : 0 < B) (hw : w < B) (hL : (10*m+6)*B ≤ L) :
    L-10*B*d-4*B-w > 11*B ∧ 2*L-10*B*d-4*B-w > L+11*B := by
  have h := Int.mul_le_mul_of_nonneg_right hd (show 0 ≤ B by omega)
  simp only [Int.add_mul, Int.sub_mul, Int.mul_assoc] at h hL
  rw [Int.mul_assoc, Int.mul_comm B d]
  omega

theorem depth_gap (L B E w a i μ : Int)
    (hE : 0 ≤ w) (hw : w < E) (hi : i ≤ L+3*B-3*E)
    (ha : L+9*B+E ≤ a) (hB : 0 < B) (hm : a-i-w ≤ μ) :
    L+4*B-i-w > B ∧ L+a-(L+6*B)-w > L+3*B ∧ μ > B := by omega

theorem secondary (B E w g h : Int)
    (he : w < E) (hg : E ≤ g) (hu : g ≤ B-3*E)
    (h1 : -w ≤ h) (h2 : h ≤ w) :
    0 < B-g+h ∧ B-g+h < B := by omega

/-- Reconstruct one missing valuation from two determinantal lengths. -/
theorem recover (L ordinary divided missing : Int)
    (h : ordinary+missing = L+divided) :
    missing = L+divided-ordinary := by omega

/-- Lower bound for the number of elements hitting both sets of
codimensions. Elements missing both are harmless. -/
theorem mixed_lower (a b leftOnly rightOnly both d : Nat)
    (hl : a ≤ leftOnly+both) (hr : b ≤ rightOnly+both)
    (hd : leftOnly+rightOnly+both ≤ d) : a+b-d ≤ both := by omega

/-- At every allowed size, the two lists contain enough prime-power
classes to form the required number of disjoint pairs. -/
theorem mixed_available (t : List (Nat × Nat)) (d : Nat)
    (lo : max (tally left t) (tally right t) ≤ d)
    (hi : d ≤ tally max t) :
    let k := tally max t - d
    k ≤ tally surplus t ∧ k ≤ tally deficit t ∧ d+k = tally max t := by
  have h := whole_rows t
  dsimp
  omega

theorem mixed_example (d : Nat) (h : 2366 ≤ d) (h' : d ≤ 2380) :
    2380-d ≤ 14 ∧ 2380-d ≤ 17 ∧
    677 + (78+495+924+198+8) - d = 2380-d := by omega

/-- Mark an element in a subset in two ways, using only Pascal recursion. -/
theorem choose_marked (n k : Nat) :
    (k+1) * choose (n+1) (k+1) = (n+1) * choose n k := by
  induction n generalizing k with
  | zero => cases k <;> simp [choose]
  | succ n ih =>
    cases k with
    | zero =>
      have h := ih 0
      simp only [Nat.zero_add, Nat.one_mul, choose, Nat.mul_one] at h ⊢
      omega
    | succ k =>
      have a := ih k
      have b := ih (k+1)
      have c : choose (n+1) (k+1) = choose n k + choose n (k+1) := rfl
      rw [show choose (n+1+1) (k+1+1) =
            choose (n+1) (k+1) + choose (n+1) (k+1+1) from rfl]
      rw [c, Nat.mul_add]
      rw [c] at a
      simp only [Nat.add_mul, Nat.mul_add, Nat.one_mul, Nat.mul_one] at a b ⊢
      omega

theorem choose_power (n k : Nat) (h : 3*k ≤ n) : 3^k ≤ choose n k := by
  induction k generalizing n with
  | zero => simp [choose]
  | succ k ih =>
    cases n with
    | zero => omega
    | succ n =>
      have m := Nat.mul_le_mul h (ih n (by omega))
      apply Nat.le_of_mul_le_mul_left _ (Nat.succ_pos k)
      rw [choose_marked, Nat.pow_succ, Nat.mul_comm (3^k), ← Nat.mul_assoc,
          Nat.mul_comm (k+1) 3]
      exact m

theorem gap_power (z : Nat) (hz : 30 ≤ z) :
    3^(z+1) < 1 + choose (4*z-3) (z+1) := by
  have h := choose_power (4*z-3) (z+1) (by omega)
  omega

end RingCounts

#print axioms RingCounts.by_column
#print axioms RingCounts.whole_rows
#print axioms RingCounts.gap
#print axioms RingCounts.two_bounds
#print axioms RingCounts.cut_two
#print axioms RingCounts.cut_three
#print axioms RingCounts.example_counts
#print axioms RingCounts.example_gap
#print axioms RingCounts.gap_ranges
#print axioms RingCounts.negative_budget
#print axioms RingCounts.lower_products
#print axioms RingCounts.depth_gap
#print axioms RingCounts.secondary
#print axioms RingCounts.recover
#print axioms RingCounts.mixed_lower
#print axioms RingCounts.mixed_available
#print axioms RingCounts.mixed_example
#print axioms RingCounts.choose_marked
#print axioms RingCounts.choose_power
#print axioms RingCounts.gap_power
