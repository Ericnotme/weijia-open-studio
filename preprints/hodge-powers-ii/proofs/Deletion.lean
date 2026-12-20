/-
  Note IX, section 3. Preservation of the exchange inequalities by
  deleting any red label and one minimizing blue label. Lean 4.20.0,
  only Init. Four-point input and symmetry are hypotheses. This file
  does not formalize the geometric lifting or the basis-exchange
  criterion identifying these inequalities with global minimality.
-/
import Init
set_option autoImplicit false

namespace NestedDeletion

abbrev Dist := Nat → Nat → Int
abbrev Scores := Nat → Int

/-- A specific orientation of the tropical four-point property. -/
def Four (d : Dist) : Prop :=
  ∀ a b i j, d a i + d b j < d b i + d a j →
             d a i + d b j = d a b + d i j

def Optimal (d : Dist) (L : Scores) (red blue : List Nat) : Prop :=
  ∀ a ∈ red, ∀ b ∈ blue, L a + 2*d a b ≤ L b

def step (d : Dist) (L : Scores) (i j : Nat) : Scores :=
  fun x => L x - d x i + d x j

def choice (d : Dist) (L : Scores) (i j : Nat) (blue : List Nat) : Prop :=
  j ∈ blue ∧ ∀ b ∈ blue, L j - 2*d i j ≤ L b - 2*d i b

theorem local_cost (d : Dist) (L : Scores)
    (sym : ∀ i j, d i j = d j i) (f : Four d)
    (a b i j : Nat)
    (ab : L a + 2*d a b ≤ L b) (aj : L a + 2*d a j ≤ L j)
    (greedy : L j - 2*d i j ≤ L b - 2*d i b) :
    step d L i j a + 2*d a b ≤ step d L i j b := by
  simp only [step]
  rw [sym i b] at greedy
  by_cases h : d a i + d b j < d b i + d a j
  · have z := f a b i j h
    omega
  · omega

theorem min_in_list (F : Nat → Int) (blue : List Nat) (hne : blue ≠ []) :
    ∃ j ∈ blue, ∀ b ∈ blue, F j ≤ F b := by
  induction blue with
  | nil => contradiction
  | cons x t ih =>
    by_cases h : t = []
    · subst t
      exact ⟨x, by simp, by simp⟩
    · obtain ⟨y,hy,least⟩ := ih h
      by_cases e : F x ≤ F y
      · refine ⟨x, by simp, ?_⟩
        intro b hb
        rcases List.mem_cons.mp hb with rfl|hb
        · omega
        · have := least b hb
          omega
      · refine ⟨y, by simp [hy],?_⟩
        intro b hb
        rcases List.mem_cons.mp hb with rfl|hb
        · omega
        · exact least b hb

theorem preserve (d : Dist) (sym : ∀ i j, d i j = d j i) (f : Four d)
    (L : Scores) (i j : Nat) (red blue : List Nat)
    (opt : Optimal d L red blue) (ch : choice d L i j blue) :
    Optimal d (step d L i j) (red.erase i) (blue.erase j) := by
  intro a ha b hb
  have ha' := List.mem_of_mem_erase ha
  have hb' := List.mem_of_mem_erase hb
  exact local_cost d L sym f a b i j (opt a ha' b hb')
    (opt a ha' j ch.1) (ch.2 b hb')

/-- Deletions are made in the exact red order prescribed. The parameter
   rest is the set of red labels to keep, presented as an arbitrary list.
   A path records a greedy choice and an exchange-optimal state at each step. -/
inductive Path (d : Dist) (rest : List Nat) :
    Scores → List Nat → List Nat → List Nat → Prop
  | done (L : Scores) (blue : List Nat) (ok : Optimal d L rest blue) :
      Path d rest L [] blue []
  | next (L : Scores) (i j : Nat) (todo blue chosen : List Nat)
         (ok : Optimal d L (i::todo++rest) blue)
         (ch : choice d L i j blue)
         (tail : Path d rest (step d L i j) todo (blue.erase j) chosen) :
      Path d rest L (i::todo) blue (j::chosen)

theorem arbitrary_order (d : Dist) (sym : ∀ i j, d i j = d j i) (f : Four d)
    (rest todo blue : List Nat) (L : Scores)
    (enough : todo.length ≤ blue.length)
    (opt : Optimal d L (todo++rest) blue) :
    ∃ chosen, Path d rest L todo blue chosen ∧ chosen.length = todo.length := by
  induction todo generalizing L blue with
  | nil => exact ⟨[], Path.done L blue (by simpa using opt),rfl⟩
  | cons i todo ih =>
    simp only [List.length_cons] at enough
    have hne : blue ≠ [] := by
      intro h
      simp [h] at enough
    obtain ⟨j,hj,minj⟩ := min_in_list (fun b => L b - 2*d i b) blue hne
    have ch : choice d L i j blue := ⟨hj,minj⟩
    have opt' : Optimal d (step d L i j) (todo++rest) (blue.erase j) := by
      simpa using preserve d sym f L i j ((i::todo)++rest) blue opt ch
    have len : todo.length ≤ (blue.erase j).length := by
      rw [List.length_erase_of_mem hj]
      omega
    obtain ⟨chosen,tail,eq⟩ := ih (blue.erase j) (step d L i j) len opt'
    exact ⟨j::chosen, Path.next L i j todo blue chosen opt ch tail, by simp [eq]⟩

#print axioms arbitrary_order

end NestedDeletion
