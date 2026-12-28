/-
Note XIII. Stability of the acceptance test for arbitrary finite words.
Red is true. Words here are in SCAN ORDER (most expensive first).
No imported library except Init. Lean 4.20.
-/
import Init
set_option autoImplicit false
namespace Word

/-- a is room and b is room plus pending blues. -/
structure State where
  a : Nat
  b : Nat
  cap : a ≤ b

def empty : State := ⟨0,0,by decide⟩

def blue (s : State) : State :=
  ⟨s.a,s.b+1,by have := s.cap; omega⟩

def canRed (s : State) : Prop := 0 < s.a ∨ 3 ≤ s.b

def red (s : State) : State :=
  if 0 < s.a then ⟨s.a-1,s.b-1,by have := s.cap; omega⟩
  else ⟨s.b-3,s.b-3,by omega⟩

def accepts (s : State) : List Bool → Prop
  | [] => True
  | false::xs => accepts (blue s) xs
  | true::xs => canRed s ∧ accepts (red s) xs

/-- Having two surplus units compensates even for an empty block. -/
def ahead (s u : State) : Prop :=
  (u.a ≤ s.a ∧ u.b ≤ s.b) ∨ u.b+2 ≤ s.b

theorem blue_ahead (s u : State) (h : ahead s u) :
    ahead (blue s) (blue u) := by
  unfold ahead blue at *
  dsimp only
  omega

theorem red_ahead (s u : State) (h : ahead s u) (valid : canRed u) :
    canRed s ∧ ahead (red s) (red u) := by
  have hs := s.cap
  have hu := u.cap
  unfold canRed at *
  unfold ahead at *
  constructor
  · omega
  · unfold red
    split <;> split <;> dsimp only <;> omega

theorem follow (xs : List Bool) (s u : State)
    (h : ahead s u) (ok : accepts u xs) : accepts s xs := by
  induction xs generalizing s u with
  | nil => trivial
  | cons b rest ih =>
    cases b with
    | false =>
      exact ih (blue s) (blue u) (blue_ahead s u h) ok
    | true =>
      rw [accepts] at ok ⊢
      have p := red_ahead s u h ok.1
      exact ⟨p.1,ih _ _ p.2 ok.2⟩

theorem exchange (s : State) (xs : List Bool) :
    accepts s (true::false::xs) → accepts s (false::true::xs) := by
  simp only [accepts]
  intro ok
  have q := ok.1
  have lim := s.cap
  unfold canRed at q
  constructor
  · unfold canRed blue
    dsimp only
    omega
  · apply follow _ _ _ _ ok.2
    unfold ahead red blue
    dsimp only
    split <;> dsimp only <;> omega

theorem inside (prefixWord suffixWord : List Bool) (s : State) :
    accepts s (prefixWord ++ true::false::suffixWord) →
    accepts s (prefixWord ++ false::true::suffixWord) := by
  induction prefixWord generalizing s with
  | nil => exact exchange s suffixWord
  | cons b rest ih =>
    cases b with
    | false => exact ih (blue s)
    | true =>
      simp only [List.cons_append,accepts]
      exact fun h => ⟨h.1,ih (red s) h.2⟩

/-- Move the red marker toward cheaper positions, crossing any finite block. -/
theorem lower_red (A B C : List Bool) (s : State) :
    accepts s (A ++ true::(B ++ C)) →
    accepts s (A ++ B ++ true::C) := by
  induction B generalizing A with
  | nil => simp
  | cons b B ih =>
    have step := ih (A++[b])
    simp only [List.append_assoc,List.cons_append,List.nil_append] at step ⊢
    cases b with
    | false => exact fun h => step (inside A (B++C) s h)
    | true => exact step

/-- Move the blue marker toward dearer positions. -/
theorem raise_blue (A B C : List Bool) (s : State) :
    accepts s (A ++ B ++ false::C) →
    accepts s (A ++ false::(B ++ C)) := by
  induction B generalizing A with
  | nil => simp
  | cons b B ih =>
    have step := ih (A++[b])
    simp only [List.append_assoc,List.cons_append,List.nil_append] at step ⊢
    cases b with
    | false => exact step
    | true => exact fun h => inside A (B++C) s (step h)

/-- Move both markers outwards, keeping the order of all other letters. -/
theorem monotonicity (A B C D E : List Bool)
    (ok : accepts empty (A ++ B ++ false::(C ++ true::(D ++ E)))) :
    accepts empty (A ++ false::(B ++ C ++ D ++ true::E)) := by
  have left := raise_blue A B (C ++ true::(D ++ E)) empty ok
  have right := lower_red (A ++ false::(B++C)) D E empty
  simp only [List.append_assoc,List.cons_append] at right left ⊢
  exact right left

#print axioms blue_ahead
#print axioms red_ahead
#print axioms follow
#print axioms exchange
#print axioms inside
#print axioms lower_red
#print axioms raise_blue
#print axioms monotonicity
end Word

