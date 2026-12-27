/-
Arithmetic checks for the addendum to Note XII. Positions in a red
list start at zero. Labels have their original positive indices.
The geometric and invariant-theoretic steps are outside this file.
-/
import Init
set_option autoImplicit false
namespace Nested

/-- At a red vertex there are low earlier and high later ordinary
vertices in the sublist. Of the earlier ones, l are red. -/
theorem incidence (lam t low high l later allSum subSum : Int) :
    (lam + allSum - (later-3)*t) - (low*t+subSum) + 2*l*t =
    lam + (2*l+4-(low+1+high))*t -
      ((later-high)*t-(allSum-subSum)) := by
  simp only [Int.sub_mul, Int.add_mul, Int.one_mul]
  omega

/-- The upper bound for (i+2) times the decreasing path height.
Consecutive integers have nonnegative product. -/
theorem height (m i : Int) : (i+2)*(2*m-1-i) ≤ m*(m+1) := by
  have aux (a : Int) : 0 ≤ a*(a-1) := by
    by_cases h : 0 < a
    · exact Int.mul_nonneg (by omega) (by omega)
    · have h' : 0 ≤ (-a) * (-(a-1)) := Int.mul_nonneg (by omega) (by omega)
      rw [Int.neg_mul_neg] at h'
      exact h'
  have h := aux (i+2-m)
  simp only [Int.sub_mul, Int.add_mul, Int.mul_add, Int.mul_sub, Int.one_mul,
             Int.mul_one, Int.mul_assoc, Int.mul_comm m i, Int.mul_comm i 2,
             Int.mul_comm m 2, Int.mul_left_comm i 2] at h ⊢
  omega

/-- Bounds on an arbitrary single change of ordinary colour. -/
theorem endpoints (lam i n t s : Int)
    (hs : 2*s = (n-i)*t) :
    let a := lam+s-(n-i-3)*t
    let H := (i-1)*t+s
    a-H = lam-(n-4)*t ∧ a+H = lam+(i+2)*t ∧ 2*a = 2*lam+(6-n+i)*t := by
  dsimp
  simp only [Int.add_mul, Int.sub_mul, Int.one_mul] at hs ⊢
  omega

theorem sizes (K C n m M b h : Int)
    (hM : 1 ≤ M) (hb : 1 ≤ b) (hm : 4 ≤ m)
    (hn : n = 2*m-2)
    (hk : K = (n-4)*n+C)
    (hh : h = K+2*M+(M+2)*b+m*(m+1)+1) :
    h > (n-4)*n+2*M+C ∧ h > M+C := by
  have p := Int.mul_nonneg (show 0 ≤ n-4 by omega) (show 0 ≤ n by omega)
  have q := Int.mul_nonneg (show 0 ≤ M+2 by omega) (show 0 ≤ b by omega)
  have r := Int.mul_nonneg (show 0 ≤ m by omega) (show 0 ≤ m+1 by omega)
  omega

theorem shallow (C n m M b h u i lam : Int)
    (hM : 1 ≤ M) (hi : 1 ≤ i) (hb : i ≤ b) (hn : n = 2*m-2)
    (hm : 4 ≤ m)
    (hh : h = (n-4)*n+C+2*M+(M+2)*b+m*(m+1)+1)
    (hl : lam = (n-4)*n+C+u+M+(M+2)*i) :
    lam-(n-4)*(n+1-i) > u+2*M+C ∧
    lam+(i+2)*(n+1-i) < h+u-M := by
  have p := Int.mul_le_mul_of_nonneg_left (show n+1-i ≤ n by omega)
    (show 0 ≤ n-4 by omega)
  have q := Int.mul_le_mul_of_nonneg_left hi (show 0 ≤ M+2 by omega)
  rw [Int.mul_one] at q
  have r := Int.mul_le_mul_of_nonneg_left hb (show 0 ≤ M+2 by omega)
  have t : (i+2)*(n+1-i) ≤ m*(m+1) := by
    rw [show n+1-i = 2*m-1-i by omega]
    exact height m i
  omega

theorem deep (C n M h u i w lam : Int)
    (hM : 1 ≤ M) (hi : 1 ≤ i) (hn : 4 ≤ n) (hc : 0 ≤ C)
    (hh : h > (n-4)*n+2*M+C)
    (hl : lam = 2*h+u+1-w) (hw : w ≤ M) :
    lam-(n-4)*(n+1-i) > h+u+1+M ∧
    lam-(n-4)*(n+1-i) > u+2*M+C := by
  have p := Int.mul_le_mul_of_nonneg_left (show n+1-i ≤ n by omega)
    (show 0 ≤ n-4 by omega)
  have q := Int.mul_nonneg (show 0 ≤ n-4 by omega) (show 0 ≤ n by omega)
  omega

def total (f : Nat → Int) : Nat → Int
  | 0 => 0
  | r+1 => total f r + f r

theorem compare_sum (f g : Nat → Int) (r : Nat) (h : ∀ l, l < r → f l ≤ g l) :
    total f r ≤ total g r := by
  induction r with
  | zero => simp [total]
  | succ k ih =>
    simp only [total]
    exact Int.add_le_add (ih (by intro l hl; apply h; omega)) (h k (by omega))

theorem compare_gap (f g : Nat → Int) (r j : Nat) (M : Int)
    (h : ∀ l, l < r → f l ≤ g l) (hj : j < r) (gap : f j + M ≤ g j) :
    total f r + M ≤ total g r := by
  induction r with
  | zero => omega
  | succ k ih =>
    have h' : ∀ l, l < k → f l ≤ g l := by intro l hl; apply h; omega
    simp only [total]
    by_cases e : j = k
    · have q := compare_sum f g k h'
      rw [e] at gap
      omega
    · have q := ih h' (by omega)
      have t := h k (by omega)
      omega


/-- In a given ordered list, weights are already evaluated at the
indices of the red labels. The two sequences are aligned by position. -/
def term (lam tau D : Nat → Int) (N : Nat) (S : Nat → Nat) (l : Nat) : Int :=
  lam (S l) + (2*(l:Int)+4-(N:Int))*tau (S l) - D (S l)

theorem align (lam tau D : Nat → Int) (N r : Nat) (A B : Nat → Nat)
    (size : 2*r+2 ≤ N)
    (hl : ∀ l, l < r → lam (A l) ≤ lam (B l))
    (ht : ∀ l, l < r → tau (B l) ≤ tau (A l))
    (hd : ∀ l, l < r → D (B l) ≤ D (A l)) :
    total (term lam tau D N A) r ≤ total (term lam tau D N B) r ∧
    (∀ j M, j < r → lam (A j)+M ≤ lam (B j) →
       total (term lam tau D N A) r + M ≤ total (term lam tau D N B) r) := by
  have step (l : Nat) (e : l < r) :
      term lam tau D N A l + (lam (B l)-lam (A l)) ≤ term lam tau D N B l := by
    have p := Int.mul_le_mul_of_nonpos_left
      (show 2*(l:Int)+4-(N:Int) ≤ 0 by omega) (ht l e)
    have q := hd l e
    unfold term
    omega
  have le (l : Nat) (e : l < r) : term lam tau D N A l ≤ term lam tau D N B l := by
    have p := step l e
    have q := hl l e
    omega
  refine ⟨compare_sum _ _ r le, ?_⟩
  intro j M hj gap
  have t := step j hj
  exact compare_gap _ _ r j M le hj (by omega)

theorem odd_last (a b da db n i j M : Int) (he : a+M+(j-i) ≤ b)
    (hd : db ≤ da) : a+(n+1-i)-da+M ≤ b+(n+1-j)-db := by
  omega

theorem marginal (lam tau D : Nat → Int) (S : Nat → Nat) (r : Nat) :
    total (term lam tau D (2*r+4) S) (r+1) -
    total (term lam tau D (2*r+4) S) r = lam (S r) - D (S r) := by
  rw [total]
  unfold term
  rw [show 2*(r:Int)+4-((2*r+4:Nat):Int) = 0 by omega, Int.zero_mul]
  omega
/-- The missing-label correction is a sum over omitted labels. -/
def omitted (B : Nat → Int) (i : Int) (r : Nat) : Int :=
  total (fun t => max (B t - i) 0) r

theorem omission_order (B : Nat → Int) (i j : Int) (r : Nat) (h : i ≤ j) :
    omitted B j r ≤ omitted B i r := by
  apply compare_sum
  intro l _
  dsimp
  omega

theorem omission_nn (B : Nat → Int) (i : Int) (r : Nat) : 0 ≤ omitted B i r := by
  induction r with
  | zero => simp [omitted, total]
  | succ q ih =>
    unfold omitted at *
    rw [total]
    omega

theorem omission_zero (B : Nat → Int) (i : Int) (r : Nat) :
    omitted B i r = 0 ↔ ∀ l, l < r → B l ≤ i := by
  induction r with
  | zero => simp [omitted, total]
  | succ q ih =>
    have eq : omitted B i (q+1) = omitted B i q + max (B q-i) 0 := rfl
    have hn := omission_nn B i q
    constructor
    · intro hz l hl
      by_cases h : l = q
      · rw [h]
        omega
      · exact ih.mp (by omega) l (by omega)
    · intro h
      have hh := h q (by omega)
      have hr := ih.mpr (by intro l hl; apply h; omega)
      omega

theorem red_exchange (cost a H x M : Int) (switch : cost ≤ a+H)
    (bound : a+H < x-M) : x-cost > M := by
  omega

/-- For a joined determinant the one-red and no-red alternatives
have a strict margin even after allowing the missing labels. -/
theorem join_gap (x y h u v M K C w D L delta : Int)
    (hx : x = h+u) (hv : v = y+h)
    (hw : 0 ≤ w ∧ w ≤ M) (hd : 0 ≤ D ∧ D ≤ K)
    (hl : L = v-w-D) (hs : y+M < L)
    (ha : u+2*M+K < delta) :
    C+x+y-L = C+u+w+D ∧ 0 ≤ v-L ∧
    C+x+y-L+M < C+x ∧ C+x+y-L+M < C+delta := by
  omega

theorem canonical (k n s b i j t : Int)
    (hn : n = 2*k+4) (hs : s = k+1) (hb : s ≤ b)
    (red : 1 ≤ k-(i-1)) (hj : j = i+s) (ht : b < t)
    (count : t+(k-(i-1))+2 ≤ n) :
    i ≤ k ∧ i ≤ b ∧ b < j ∧ t ≤ j ∧ j-i-1 = k ∧ n-j = k-i+3 := by
  omega

theorem paired_order (x h u w C : Int) (hx : x = h+u) :
    (C+u+w)+h-(C+x) = w := by
  omega

/-- If the last ordinary red of the paired block is later than
the target, the missing shallow index is forced in either block. -/
theorem late_red (k n s f g i t : Int)
    (hn : n = 2*k+4) (hs : s = k+1) (hf : 2*f+2*g = n)
    (hk : 1 ≤ k) (ht : s+i < t) (hg : g+1 ≤ n-t) :
    i ≤ f-1 ∧ i < t := by
  omega

theorem early_red (v L w w' D : Int)
    (hl : L = v-w'-D) (hd : 0 ≤ D) (hw : w ≤ w') : w ≤ v-L := by
  omega

theorem interpolation (h u C termValue : Int)
    (node : h+C ≤ termValue) : h+u+C-u ≤ termValue := by
  omega

#print axioms incidence
#print axioms height
#print axioms endpoints
#print axioms sizes
#print axioms shallow
#print axioms deep
#print axioms compare_sum
#print axioms compare_gap
#print axioms align
#print axioms odd_last
#print axioms marginal
#print axioms omission_order
#print axioms omission_nn
#print axioms omission_zero
#print axioms red_exchange
#print axioms join_gap
#print axioms canonical
#print axioms paired_order
#print axioms late_red
#print axioms early_red
#print axioms interpolation
end Nested
