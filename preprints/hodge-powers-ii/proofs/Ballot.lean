/-
  Note VIII, section 2. The combinatorics of the mixed-conductor basis.
  Lean 4.20.0, only Init.  No assertion on the geometry is formalized.
  true denotes f and false denotes e.  The lexicographic order has f > e.
-/
import Init
set_option autoImplicit false

namespace MixedOrders

abbrev Word := List Bool

def OK : Nat → Word → Prop
  | _, [] => True
  | h, true :: w => OK (h+1) w
  | 0, false :: _ => False
  | h+1, false :: w => OK h w

def words : Nat → Nat → List Word
  | 0, _ => [[]]
  | n+1, 0 => (words n 1).map (true :: ·)
  | n+1, h+1 => (words n (h+2)).map (true :: ·) ++
                  (words n h).map (false :: ·)

theorem spec (n h : Nat) (w : Word) :
    w ∈ words n h ↔ w.length = n ∧ OK h w := by
  induction n generalizing h w with
  | zero => cases w <;> simp [words, OK]
  | succ n ih =>
    cases h <;> cases w with
    | nil => simp [words]
    | cons b w => cases b <;> simp [words, OK, ih]

theorem nodup (n h : Nat) : (words n h).Nodup := by
  induction n generalizing h with
  | zero => simp [words]
  | succ n ih =>
    have aux (b : Bool) (j : Nat) :
        ((words n j).map (b :: ·)).Nodup := by
      unfold List.Nodup
      rw [List.pairwise_map]
      exact (ih j).imp (fun ne e => ne (List.cons.inj e).2)
    cases h with
    | zero => exact aux true 1
    | succ h =>
      rw [words]
      apply List.pairwise_append.mpr
      refine ⟨aux true _, aux false _, ?_⟩
      intro a ha b hb
      obtain ⟨u, _, rfl⟩ := List.mem_map.mp ha
      obtain ⟨v, _, rfl⟩ := List.mem_map.mp hb
      simp

-- Paths of length n ending at a specified nonnegative height,
-- with no lower barrier. Negative endpoints are identified by reflection.
def walk : Nat → Nat → Nat
  | 0, 0 => 1
  | 0, _+1 => 0
  | n+1, 0 => walk n 1 + walk n 1
  | n+1, h+1 => walk n h + walk n (h+2)

-- The number of choices of k letters within k+l positions.
def binom : Nat → Nat → Nat
  | 0, _ => 1
  | _+1, 0 => 1
  | k+1, l+1 => binom k (l+1) + binom (k+1) l
termination_by k l => k+l

theorem binom_zero (k : Nat) : binom k 0 = 1 := by
  cases k <;> rw [binom]

theorem binom_swap (k l : Nat) : binom k l = binom l k := by
  cases k with
  | zero => rw [binom,binom_zero]
  | succ k =>
    cases l with
    | zero => rw [binom,binom]
    | succ l =>
      rw [binom,binom,binom_swap k (l+1),binom_swap (k+1) l]
      omega
termination_by k+l

theorem too_far (n h : Nat) (e : n < h) : walk n h = 0 := by
  induction n generalizing h with
  | zero => cases h with
    | zero => omega
    | succ h => rfl
  | succ n ih =>
    cases h with
    | zero => omega
    | succ h => rw [walk, ih h (by omega), ih (h+2) (by omega)]

theorem on_edge (n : Nat) : walk n n = 1 := by
  induction n with
  | zero => rfl
  | succ n ih => rw [walk, ih, too_far n (n+2) (by omega)]

theorem wrong_parity (n h : Nat) (e : (n+h)%2 = 1) : walk n h = 0 := by
  induction n generalizing h with
  | zero => cases h with
    | zero => omega
    | succ h => rfl
  | succ n ih =>
    cases h with
    | zero => rw [walk, ih 1 (by omega)]
    | succ h => rw [walk, ih h (by omega), ih (h+2) (by omega)]

theorem walk_count (n h k : Nat) (e : n = 2*k+h) :
    walk n h = binom k (k+h) := by
  induction n generalizing k h with
  | zero =>
    have h0 : h = 0 := by omega
    have k0 : k = 0 := by omega
    subst h; subst k; rw [binom]; rfl
  | succ n ih =>
    cases k with
    | zero =>
      have h0 : h = n+1 := by omega
      subst h; rw [on_edge, binom]
    | succ k =>
      cases h with
      | zero =>
        rw [walk,ih 1 k (by omega),Nat.add_zero,binom,binom_swap (k+1) k]
      | succ h =>
        rw [walk,ih h (k+1) (by omega),ih (h+2) k (by omega)]
        rw [show k+1+(h+1)=k+1+h+1 by omega,binom]
        rw [show k+(h+2)=k+1+h+1 by omega,Nat.add_comm]

theorem boundary (n : Nat) :
    (words n 0).length = walk n 0 + walk n 1 ∧
    ∀ h, (words n (h+1)).length =
            (words n h).length + walk n (h+1) + walk n (h+2) := by
  induction n with
  | zero =>
    constructor
    · rfl
    · intro h; simp [words,walk]
  | succ n ih =>
    obtain ⟨eq0, step⟩ := ih
    constructor
    · rw [words,List.length_map,walk,walk]
      have aux : (words n 1).length = (words n 0).length + walk n 1 + walk n 2 := step 0
      change (words n 1).length = walk n 1 + walk n 1 + (walk n 0 + walk n 2)
      omega
    · intro h
      cases h with
      | zero =>
        simp only [Nat.zero_add,words,List.length_append,List.length_map,walk]
        have aux : (words n 2).length = (words n 1).length + walk n 2 + walk n 3 := step 1
        change (words n 2).length + (words n 0).length = (words n 1).length + (walk n 0 + walk n 2) + (walk n 1 + walk n 3)
        omega
      | succ h =>
        simp only [words,List.length_append,List.length_map,walk]
        have e₁ := step h
        have e₂ := step (h+2)
        rw [show h+1+2 = h+2+1 by omega]
        omega

theorem count (m : Nat) : (words (2*m) 0).length = binom m m := by
  rw [(boundary _).1,wrong_parity (2*m) 1 (by omega),
      walk_count (2*m) 0 m (by omega),Nat.add_zero,Nat.add_zero]


-- Dom top term c means that term is smaller than top, or else is
-- identical and has unit coefficient. Coefficients of lower terms
-- can be arbitrary integers, including zero.
inductive Dom : Word → Word → Int → Prop where
  | hit (w) : Dom w w 1
  | miss (a b c) : Dom (true::a) (false::b) c
  | keep {a b c} (d : Bool) : Dom a b c → Dom (d::a) (d::b) c

def Less := List.Lex (fun a b : Bool => a = false ∧ b = true)

theorem strict {a b c} (h : Dom a b c) : Less b a ∨ (b = a ∧ c = 1) := by
  induction h with
  | hit w => exact Or.inr ⟨rfl,rfl⟩
  | miss a b c => exact Or.inl (List.Lex.rel ⟨rfl,rfl⟩)
  | keep d _ ih =>
    rcases ih with lt|⟨rfl,rfl⟩
    · exact Or.inl (List.Lex.cons lt)
    · exact Or.inr ⟨rfl,rfl⟩

theorem noLess (w : Word) : ¬ Less w w := by
  induction w with
  | nil => intro h; cases h
  | cons a w ih =>
    intro h
    cases h with
    | rel h => exact Bool.false_ne_true (h.1.symm.trans h.2)
    | cons h => exact ih h

-- fe is the head of A, ff the head of B in (2).
inductive Choice : Bool → Bool → Bool → Int → Prop where
  | top (d : Bool) : Choice d true d 1
  | swap (c : Int) : Choice false false true c
  | mixed (c : Int) : Choice true true false c
  | last (c : Int) : Choice true false false c

theorem splice {a b a' b' : Word} {d x y : Bool} {c r : Int}
    (len : a.length = a'.length) (h : Dom (a++b) (a'++b') c)
    (k : Choice d x y r) :
    Dom (a++true::d::b) (a'++x::y::b') (c*r) := by
  induction a generalizing a' with
  | nil =>
    cases a' with
    | cons => simp at len
    | nil =>
      simp only [List.nil_append] at h ⊢
      cases k with
      | top d => rw [Int.mul_one]; exact Dom.keep true (Dom.keep d h)
      | swap => exact Dom.miss _ _ _
      | mixed => exact Dom.keep true (Dom.miss _ _ _)
      | last => exact Dom.miss _ _ _
  | cons u a ih =>
    cases a' with
    | nil => simp at len
    | cons v a' =>
      simp only [List.length_cons,Nat.succ.injEq] at len
      simp only [List.cons_append] at h ⊢
      have split : (u = true ∧ v = false) ∨
                   (u = v ∧ Dom (a++b) (a'++b') c) := by
        generalize ea : a++b = A at h
        generalize eb : a'++b' = B at h
        cases h with
        | hit => exact Or.inr ⟨rfl,Dom.hit _⟩
        | miss => exact Or.inl ⟨rfl,rfl⟩
        | keep _ e => exact Or.inr ⟨rfl,e⟩
      rcases split with ⟨rfl,rfl⟩|⟨rfl,tail⟩
      · exact Dom.miss _ _ _
      · exact Dom.keep _ (ih len tail)

-- Insert a pair in the same two adjacent available positions. A later
-- insertion may separate those positions. The coefficient is the
-- ordinary tensor coefficient before the global exterior sign.
inductive Expansion : Word → Word → Int → Prop where
  | empty : Expansion [] [] 1
  | insert {a b a' b' : Word} {d x y : Bool} {c r : Int} :
      a.length = a'.length →
      Expansion (a++b) (a'++b') c → Choice d x y r →
      Expansion (a++true::d::b) (a'++x::y::b') (c*r)

theorem triangular {w y : Word} {c : Int} (h : Expansion w y c) :
    Less y w ∨ (y = w ∧ c = 1) := by
  apply strict
  induction h with
  | empty => exact Dom.hit _
  | insert len _ k ih => exact splice len ih k

theorem diagonal {w : Word} {c : Int} (h : Expansion w w c) : c = 1 :=
  ((triangular h).resolve_left (noLess w)).2

theorem splitWord (w : Word) :
    (∀ b ∈ w, b = true) ∨ (∃ a b : Word, w = a++true::false::b) ∨
                           (∃ b : Word, w = false::b) := by
  induction w with
  | nil => simp
  | cons x w ih =>
    cases x with
    | false => exact Or.inr (Or.inr ⟨w,rfl⟩)
    | true =>
      rcases ih with all|⟨a,b,e⟩|⟨b,rfl⟩
      · exact Or.inl (by simpa using all)
      · exact Or.inr (Or.inl ⟨true::a,b,congrArg (true :: ·) e⟩)
      · exact Or.inr (Or.inl ⟨[],b,rfl⟩)

theorem dropStep (h : Nat) (a b : Word) :
    OK h (a++true::false::b) ↔ OK h (a++b) := by
  induction a generalizing h with
  | nil => simp [OK]
  | cons x a ih =>
    cases x <;> cases h <;> simp [OK,ih]

theorem allF (w : Word) (h : Nat) (a : ∀ b ∈ w, b = true) : OK h w := by
  induction w generalizing h with
  | nil => simp [OK]
  | cons x w ih =>
    have hx := a x (by simp)
    subst x
    rw [OK]
    exact ih (h+1) (fun b hb => a b (by simp [hb]))

theorem peel {w : Word} (valid : OK 0 w) (len : 2 ≤ w.length) :
    ∃ (a b : Word) (d : Bool), w = a++true::d::b ∧ OK 0 (a++b) := by
  rcases splitWord w with all|⟨a,b,rfl⟩|⟨b,rfl⟩
  · cases w with
    | nil => simp at len
    | cons x w =>
      cases w with
      | nil => simp at len
      | cons y w =>
        have ex := all x (by simp)
        have ey := all y (by simp)
        subst x; subst y
        exact ⟨[],w,true,rfl,allF w 0 (fun c hc => all c (by simp [hc]))⟩
  · exact ⟨a,b,false,rfl,(dropStep 0 a b).mp valid⟩
  · exact False.elim valid

theorem achieved (m : Nat) (w : Word) (len : w.length = 2*m)
    (valid : OK 0 w) : Expansion w w 1 := by
  induction m generalizing w with
  | zero =>
    cases w with
    | nil => exact Expansion.empty
    | cons => simp at len
  | succ m ih =>
    obtain ⟨a,b,d,rfl,h⟩ := peel valid (by omega)
    have eq : (a++b).length = 2*m := by
      simp only [List.length_append,List.length_cons] at len ⊢
      omega
    exact Expansion.insert (a:=a) (b:=b) (a':=a) (b':=b)
                                   rfl (ih (a++b) eq h) (Choice.top d)

theorem ballot_minor (m : Nat) :
    let L := words (2*m) 0
    L.Nodup ∧ L.length = binom m m ∧
      ∀ w ∈ L, Expansion w w 1 ∧
        ∀ y c, Expansion w y c → Less y w ∨ (y = w ∧ c = 1) := by
  refine ⟨nodup _ _,count m,?_⟩
  intro w hw
  obtain ⟨len,valid⟩ := (spec _ _ _).mp hw
  exact ⟨achieved m w len valid,fun _ _ h => triangular h⟩

#print axioms ballot_minor
#print axioms diagonal

end MixedOrders
