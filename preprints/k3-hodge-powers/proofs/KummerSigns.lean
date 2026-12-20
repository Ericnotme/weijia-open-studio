/-
  The set-theoretic fibre of the five brackets in Note IV, Section 4.1.
  G is any additive abelian group. All algebraic laws used are explicit.
  There are no claims here about schemes, cycles or cohomology.
-/
import Init
set_option autoImplicit false

namespace KummerSigns

class GroupLaws (G : Type) [Add G] [Neg G] [Zero G] : Prop where
  comm : ∀ x y : G, x + y = y + x
  assoc : ∀ x y z : G, (x+y)+z = x+(y+z)
  zero_right : ∀ x : G, x + 0 = x
  cancel_left : ∀ a b c : G, a + b = a + c → b = c
  neg_twice : ∀ x : G, -(-x) = x
  neg_add : ∀ x y : G, -(x+y) = (-x) + (-y)
  inverse_right : ∀ x : G, x + (-x) = 0

open GroupLaws
variable {G : Type} [Add G] [Neg G] [Zero G] [GroupLaws G]

def bracket (x y : G) : Prop := x = y ∨ x = -y

def fibre (u v w a b c : G) : Prop :=
  bracket (a+c) (u+w) ∧ bracket (a+b) (u+v) ∧
  bracket (b+c) (v+w) ∧ bracket a u ∧ bracket b v

def generalPair (u v : G) : Prop :=
  u ≠ -u ∧ v ≠ -v ∧ u + u ≠ v + v

theorem flip {x y : G} (h : bracket x y) : bracket (-x) y := by
  rcases h with h|h
  · exact Or.inr (congrArg Neg.neg h)
  · exact Or.inl ((congrArg Neg.neg h).trans (neg_twice y))

theorem invert {u v w a b c : G} (h : fibre u v w a b c) :
    fibre u v w (-a) (-b) (-c) := by
  rcases h with ⟨h₁,h₂,h₃,h₄,h₅⟩
  refine ⟨?_,?_,?_,flip h₄,flip h₅⟩
  · rw [← neg_add]; exact flip h₁
  · rw [← neg_add]; exact flip h₂
  · rw [← neg_add]; exact flip h₃

theorem double_eq {u w c : G} (h : u+c = -(u+w)) : (u+u)+c = -w := by
  rw [assoc,h,neg_add,← assoc,inverse_right,comm,zero_right]

theorem fixed_first {u v w b c : G} (g : generalPair u v)
    (h : fibre u v w u b c) : b = v ∧ c = w := by
  rcases g with ⟨gu,gv,g₂⟩
  rcases h with ⟨h₁,h₂,h₃,_,h₅⟩
  have hb : b = v := by
    rcases h₅ with e|e
    · exact e
    · rw [e] at h₂
      rcases h₂ with f|f
      · exact False.elim (gv (cancel_left u _ _ f).symm)
      · rw [neg_add,comm u,comm (-u)] at f
        exact False.elim (gu (cancel_left (-v) _ _ f))
  subst b
  refine ⟨rfl,?_⟩
  rcases h₁ with e|e
  · exact cancel_left u _ _ e
  rcases h₃ with f|f
  · exact cancel_left v _ _ f
  have both := (double_eq e).trans (double_eq f).symm
  rw [comm (u+u),comm (v+v)] at both
  exact False.elim (g₂ (cancel_left c _ _ both))

theorem fibre_iff {u v w a b c : G} (g : generalPair u v) :
    fibre u v w a b c ↔
    (a = u ∧ b = v ∧ c = w) ∨ (a = -u ∧ b = -v ∧ c = -w) := by
  have self : fibre u v w u v w :=
    ⟨Or.inl rfl,Or.inl rfl,Or.inl rfl,Or.inl rfl,Or.inl rfl⟩
  constructor
  · intro h
    rcases h.2.2.2.1 with e|e
    · subst a
      exact Or.inl ⟨rfl,fixed_first g h⟩
    · have inv := invert h
      rw [e,neg_twice] at inv
      obtain ⟨eb,ec⟩ := fixed_first g inv
      exact Or.inr ⟨e,(neg_twice b).symm.trans (congrArg Neg.neg eb),
                       (neg_twice c).symm.trans (congrArg Neg.neg ec)⟩
  · rintro (⟨rfl,rfl,rfl⟩|⟨rfl,rfl,rfl⟩)
    · exact self
    · exact invert self

omit [Zero G] [GroupLaws G] in
theorem distinct {u v w : G} (g : generalPair u v) :
    (u,v,w) ≠ (-u,-v,-w) := by
  intro eq
  exact g.1 (congrArg Prod.fst eq)

#print axioms fibre_iff
#print axioms distinct

end KummerSigns
