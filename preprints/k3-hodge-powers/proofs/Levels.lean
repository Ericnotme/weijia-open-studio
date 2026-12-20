/-
  The integer optimization in "Hodge classes on powers of varieties of K3^[n] type".
  Lean 4.20.0, only Init.  No geometric statements are assumed or formalized.
  A block is a strictly increasing list of positive levels in one factor.
-/
import Init
set_option autoImplicit false

namespace K3Levels

def tri : Nat → Nat
  | 0 => 0
  | k+1 => tri k + (k+1)

def Increasing : Nat → List Nat → Prop
  | _, [] => True
  | a, i::is => a < i ∧ Increasing i is

def Fits (n : Nat) : List (List Nat) → Prop
  | [] => True
  | b::bs => Increasing 0 b ∧ b.sum ≤ n ∧ Fits n bs

def slots : List (List Nat) → Nat
  | [] => 0
  | b::bs => b.length + slots bs

def cost : List (List Nat) → Nat
  | [] => 0
  | b::bs => b.sum + cost bs

def Feasible (m n d p : Nat) : Prop :=
  ∃ bs : List (List Nat), bs.length = m ∧ Fits n bs ∧ slots bs = d ∧ cost bs ≤ p

def Capacity (n a : Nat) := tri a ≤ n ∧ n < tri (a+1)

theorem twice_tri (b : Nat) : tri b + tri b = (b+1)*b := by
  induction b with
  | zero => rfl
  | succ b ih =>
    rw [tri, Nat.mul_succ, Nat.succ_mul (b+1) b]
    omega

theorem tri_mono {i j : Nat} (h : i ≤ j) : tri i ≤ tri j := by
  induction j with
  | zero => have : i = 0 := by omega
            subst i
            exact Nat.le_refl _
  | succ j ih =>
    by_cases e : i = j+1
    · subst i; exact Nat.le_refl _
    · have := ih (by omega)
      rw [tri]
      omega

theorem min_cost (a : Nat) (b : List Nat) (h : Increasing a b) :
    tri b.length + a*b.length ≤ b.sum := by
  induction b generalizing a with
  | nil => simp [tri]
  | cons i is ih =>
    obtain ⟨hai, hs⟩ := h
    have hl := ih i hs
    have hmul := Nat.mul_le_mul_right is.length hai
    rw [Nat.succ_mul] at hmul
    rw [List.length_cons, tri, Nat.mul_succ, List.sum_cons]
    omega

theorem tangent (b q : Nat) : (q+1)*b ≤ tri b + tri q := by
  induction b generalizing q with
  | zero => simp
  | succ b ih =>
    cases q with
    | zero => simp [tri]
    | succ q =>
      have := ih q
      rw [Nat.mul_succ, Nat.succ_mul (q+1) b, tri, tri]
      omega

theorem tangent_eq (b q : Nat) :
    (q+1)*b = tri b + tri q ↔ b = q ∨ b = q+1 := by
  induction b generalizing q with
  | zero =>
    cases q with
    | zero => decide
    | succ q => simp [tri]; omega
  | succ b ih =>
    cases q with
    | zero =>
      cases b with
      | zero => decide
      | succ b => simp [tri]
    | succ q =>
      have := ih q
      rw [Nat.mul_succ, Nat.succ_mul (q+1) b, tri, tri]
      omega

theorem bounds {n a : Nat} (ha : Capacity n a) (q : Nat)
    (bs : List (List Nat)) (hf : Fits n bs) :
    slots bs ≤ bs.length*a ∧
    (q+1)*slots bs ≤ cost bs + bs.length*tri q ∧ cost bs ≤ bs.length*n := by
  induction bs with
  | nil => simp [slots, cost]
  | cons b bs ih =>
    obtain ⟨hb, hn, hbs⟩ := hf
    obtain ⟨hslots, hc, hmax⟩ := ih hbs
    have ht := min_cost 0 b hb
    rw [Nat.zero_mul, Nat.add_zero] at ht
    have hlo : b.length ≤ a := by
      apply Nat.le_of_not_gt
      intro h
      have ht2 := tri_mono (i:=a+1) (j:=b.length) (by omega)
      have := ha.2
      omega
    have htang := tangent b.length q
    simp only [slots, cost, List.length_cons, Nat.succ_mul bs.length, Nat.mul_add]
    omega

def levels (a : Nat) : Nat → List Nat
  | 0 => []
  | k+1 => (a+1) :: levels (a+1) k

theorem first_levels (a k : Nat) :
    Increasing a (levels a k) ∧ (levels a k).length = k ∧
      (levels a k).sum = tri k + a*k := by
  induction k generalizing a with
  | zero => simp [levels, Increasing, tri]
  | succ k ih =>
    obtain ⟨h1,h2,h3⟩ := ih (a+1)
    rw [levels, Increasing, List.length_cons, List.sum_cons, h2, h3, tri,
      Nat.succ_mul, Nat.mul_succ]
    exact ⟨⟨by omega,h1⟩, rfl, by omega⟩

theorem prepend {k n : Nat} (count : Nat) (bs : List (List Nat))
    (hb : Fits n bs) (hk : count > 0 → tri k ≤ n) :
    let cs := List.replicate count (levels 0 k) ++ bs
    Fits n cs ∧ cs.length = count + bs.length ∧
      slots cs = count*k + slots bs ∧ cost cs = count*tri k + cost bs := by
  induction count with
  | zero => simp [hb]
  | succ c ih =>
    have h := hk (by omega)
    obtain ⟨hf,hl,hs,hc⟩ := ih (fun _ => h)
    obtain ⟨hi,hlv,hsm⟩ := first_levels 0 k
    simp only [Nat.zero_mul, Nat.add_zero] at hsm
    simp only [List.replicate_succ, List.cons_append, Fits, slots, cost, List.length_cons,
      hlv, hsm, Nat.succ_mul c]
    exact ⟨⟨hi,h,hf⟩, by omega, by omega, by omega⟩

theorem realize {m n a q s : Nat} (ha : Capacity n a) (hs : s < m)
    (hd : m*q+s ≤ m*a) :
    ∃ bs, List.length bs = m ∧ Fits n bs ∧ slots bs = m*q+s ∧
      cost bs = m*tri q + (q+1)*s := by
  have hq : q ≤ a := Nat.le_of_mul_le_mul_left (by omega : m*q ≤ m*a) (by omega)
  have ht := Nat.le_trans (tri_mono hq) ha.1
  have ht' : s > 0 → tri (q+1) ≤ n := by
    intro pos
    have hlt := Nat.lt_of_mul_lt_mul_left (by omega : m*q < m*a)
    exact Nat.le_trans (tri_mono hlt) ha.1
  let xs := List.replicate (m-s) (levels 0 q) ++ []
  obtain ⟨hf, hl, hn, hc⟩ := prepend (k:=q) (n:=n) (m-s) [] (by trivial) (fun _ => ht)
  change Fits n xs at hf
  obtain ⟨hf', hl', hn', hc'⟩ := prepend (k:=q+1) s xs hf ht'
  refine ⟨_, ?_, hf', ?_, ?_⟩
  · rw [hl', show xs.length = m-s + [].length from hl]
    simp; omega
  · have hxs : slots xs = (m-s)*q + slots [] := hn
    rw [hn', hxs, slots, Nat.mul_succ]
    have hm := congrArg (fun z => z*q) (Nat.sub_add_cancel (Nat.le_of_lt hs))
    dsimp at hm
    rw [Nat.add_mul] at hm
    omega
  · have hxs : cost xs = (m-s)*tri q + cost [] := hc
    rw [hc', hxs, cost, tri, Nat.mul_add, Nat.mul_comm s (q+1)]
    have hm := congrArg (fun z => z*tri q) (Nat.sub_add_cancel (Nat.le_of_lt hs))
    dsimp at hm
    rw [Nat.add_mul] at hm
    omega

theorem criterion {m n a q s p : Nat} (ha : Capacity n a) (hs : s < m) :
    Feasible m n (m*q+s) p ↔
    m*q+s ≤ m*a ∧ m*tri q + (q+1)*s ≤ p := by
  constructor
  · rintro ⟨bs,hl,hf,hd,hp⟩
    obtain ⟨h1,h2,_⟩ := bounds ha q bs hf
    rw [hl,hd] at h1 h2
    have htri : (q+1)*(m*q) = m*tri q + m*tri q := by
      rw [← Nat.mul_add, twice_tri]
      ac_rfl
    rw [Nat.mul_add, htri] at h2
    exact ⟨h1, by omega⟩
  · rintro ⟨hd,hp⟩
    obtain ⟨bs,hl,hf,hs',hc⟩ := realize ha hs hd
    exact ⟨bs,hl,hf,hs',by omega⟩

theorem exact_cost {m n a : Nat} (d p : Nat) (ha : Capacity n a) (hm : 0 < m) :
    Feasible m n d p ↔
    d ≤ m*a ∧ m*tri (d/m) + (d/m+1)*(d%m) ≤ p := by
  have th := criterion (q:=d/m) (p:=p) ha (Nat.mod_lt d hm)
  rw [Nat.div_add_mod] at th
  exact th

theorem all_budget {m n a : Nat} (d : Nat) (ha : Capacity n a) (hm : 0 < m) :
    Feasible m n d (m*n) ↔ d ≤ m*a := by
  constructor
  · exact fun h => ((exact_cost d (m*n) ha hm).mp h).1
  · intro hd
    have h : m*(d/m)+d%m ≤ m*a := by rw [Nat.div_add_mod]; exact hd
    have result := realize ha (Nat.mod_lt d hm) h
    rw [Nat.div_add_mod] at result
    obtain ⟨bs,hl,hf,hs,_⟩ := result
    have hi := (bounds ha 0 bs hf).2.2
    rw [hl] at hi
    exact ⟨bs,hl,hf,hs,hi⟩

example : ¬ Feasible 9 5 22 45 := by
  rw [exact_cost _ _ (a:=2) (by unfold Capacity; decide) (by decide)]
  decide
example : ¬ Feasible 10 5 22 50 := by
  rw [all_budget _ (a:=2) (by unfold Capacity; decide) (by decide)]
  decide
example : Feasible 11 5 22 33 ∧ ¬Feasible 11 5 22 32 := by
  rw [exact_cost _ _ (a:=2) (by unfold Capacity; decide) (by decide),
      exact_cost _ _ (a:=2) (by unfold Capacity; decide) (by decide)]
  decide

#print axioms min_cost
#print axioms tangent_eq
#print axioms exact_cost
#print axioms all_budget

/- Total codimensions for a fixed list of blocks. For a block b the
   allowable integer interval is [b.sum, 2*n - b.sum]. -/
def Inside (n : Nat) : List (List Nat) → Nat → Prop
  | [], p => p = 0
  | b::bs, p => ∃ x z : Nat, p = x + z ∧ b.sum ≤ x ∧ x + b.sum ≤ 2*n ∧ Inside n bs z

def AtCodimension (m n d p : Nat) : Prop :=
  ∃ bs : List (List Nat), bs.length = m ∧ Fits n bs ∧ slots bs = d ∧ Inside n bs p

theorem inside_iff {n a : Nat} (ha : Capacity n a) (p : Nat)
    (bs : List (List Nat)) (hf : Fits n bs) :
    Inside n bs p ↔ cost bs ≤ p ∧ p + cost bs ≤ bs.length * (2*n) := by
  induction bs generalizing p with
  | nil => simp [Inside,cost]
  | cons b bs ih =>
    obtain ⟨_,hb,hrest⟩ := hf
    have hmax := (bounds ha 0 bs hrest).2.2
    have hsize : bs.length * (2*n) = 2*(bs.length*n) := by ac_rfl
    simp only [Inside, cost, List.length_cons, Nat.succ_mul bs.length]
    constructor
    · rintro ⟨x,z,he,hlo,hhi,hz⟩
      have hz' := (ih z hrest).mp hz
      omega
    · intro h
      let x := max b.sum (p + cost bs - bs.length * (2*n))
      refine ⟨x, p-x, ?_, ?_, ?_, (ih (p-x) hrest).mpr ?_⟩ <;> unfold x <;> omega

theorem exact_window {m n a : Nat} (d p : Nat) (ha : Capacity n a) (hm : 0 < m) :
    AtCodimension m n d p ↔
    d ≤ m*a ∧ m*tri (d/m) + (d/m+1)*(d%m) ≤ p ∧
      p + (m*tri (d/m) + (d/m+1)*(d%m)) ≤ m*(2*n) := by
  constructor
  · rintro ⟨bs,hl,hf,hd,hp⟩
    have hbudget := (inside_iff ha p bs hf).mp hp
    rw [hl] at hbudget
    have hmin := (exact_cost d (cost bs) ha hm).mp ⟨bs,hl,hf,hd,Nat.le_refl _⟩
    omega
  · rintro ⟨hd,hlo,hhi⟩
    have h : m*(d/m)+d%m ≤ m*a := by rw [Nat.div_add_mod]; exact hd
    have result := realize ha (Nat.mod_lt d hm) h
    rw [Nat.div_add_mod] at result
    obtain ⟨bs,hl,hf,hs,hc⟩ := result
    refine ⟨bs,hl,hf,hs,(inside_iff ha p bs hf).mpr ?_⟩
    rw [hc,hl]
    exact ⟨hlo,hhi⟩

example (p : Nat) : AtCodimension 11 5 22 p ↔ 33 ≤ p ∧ p ≤ 77 := by
  rw [exact_window _ _ (a:=2) (by unfold Capacity; decide) (by decide)]
  simp [tri]

#print axioms inside_iff
#print axioms exact_window

end K3Levels
