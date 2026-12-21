/-
  Note X, integer part of the diagonal product construction and the
  elementary-divisor argument. Lean 4.20.0, Init only.

  These lemmas are uniform in the integers. They prove feasibility of both
  omission boxes (including the reserved blocks), injectivity of the
  exponent change and the weight gap. They do not formalize the Hodge
  group, cycles, determinant construction or the simultaneous bases.
-/
import Init
set_option autoImplicit false
set_option maxHeartbeats 2000000
namespace FiveTypes

def low (d n : Int) : Int := max 0 (d-n)
def high (m d n : Int) : Int := m-d-n
def reserve (m a c v : Int) : Int := max 0 (c+2*v-m+a)

theorem box2 (a b A B z : Int)
    (ha : a ≤ A) (hb : b ≤ B) (hl : a+b ≤ z) (hu : z ≤ A+B) :
    ∃ i j : Int, a ≤ i ∧ i ≤ A ∧ b ≤ j ∧ j ≤ B ∧ i+j = z := by
  refine ⟨max a (z-B), z - max a (z-B), ?_⟩
  omega

theorem box3 (a b c A B C z : Int)
    (ha : a ≤ A) (hb : b ≤ B) (hc : c ≤ C)
    (hl : a+b+c ≤ z) (hu : z ≤ A+B+C) :
    ∃ i j k : Int, a ≤ i ∧ i ≤ A ∧ b ≤ j ∧ j ≤ B ∧
                    c ≤ k ∧ k ≤ C ∧ i+j+k = z := by
  obtain ⟨w,k,hw,hw',hk,hk',e⟩ :=
    box2 (a+b) c (A+B) C z (by omega) hc hl hu
  obtain ⟨i,j,hi,hi',hj,hj',e'⟩ := box2 a b A B w ha hb hw hw'
  exact ⟨i,j,k,hi,hi',hj,hj',hk,hk',by omega⟩

theorem box4 (a b c d A B C D z : Int)
    (ha : a ≤ A) (hb : b ≤ B) (hc : c ≤ C) (hd : d ≤ D)
    (hl : a+b+c+d ≤ z) (hu : z ≤ A+B+C+D) :
    ∃ i j k l : Int, a ≤ i ∧ i ≤ A ∧ b ≤ j ∧ j ≤ B ∧
      c ≤ k ∧ k ≤ C ∧ d ≤ l ∧ l ≤ D ∧ i+j+k+l = z := by
  obtain ⟨w,l,hw,hw',hl₁,hl₂,e⟩ :=
    box2 (a+b+c) d (A+B+C) D z (by omega) hd hl hu
  obtain ⟨i,j,k,hi,hi',hj,hj',hk,hk',e'⟩ :=
    box3 a b c A B C w ha hb hc hw hw'
  exact ⟨i,j,k,l,hi,hi',hj,hj',hk,hk',hl₁,hl₂,by omega⟩

theorem cap (m d n : Int) (hp : 2*d ≤ m) (hm : d+n ≤ m) :
    low d n ≤ high m d n := by
  unfold low high
  omega

/-- J consists of types a,b,c. Its complement consists of f,g.
    The outputs are actual omission counts, with the two required sums. -/
theorem three_two (m d u v a b c f g : Int)
    (sum : a+b+c+f+g = 2*m) (hp : 2*d ≤ m)
    (ha : d+a ≤ m) (hb : d+b ≤ m) (hc : d+c ≤ m)
    (hf : d+f ≤ m) (hg : d+g ≤ m)
    (hu : low d a + low d b + low d c ≤ u)
    (hv : low d f + low d g ≤ v) (hd : u+v=d) :
    ∃ i j k l t : Int,
      low d a ≤ i ∧ i ≤ high m d a ∧ low d b ≤ j ∧ j ≤ high m d b ∧
      low d c ≤ k ∧ k ≤ high m d c ∧ low d f ≤ l ∧ l ≤ high m d f ∧
      low d g ≤ t ∧ t ≤ high m d g ∧ i+j+k=u ∧ l+t=v := by
  have uj : u ≤ high m d a + high m d b + high m d c := by
    unfold low at hv
    unfold high
    omega
  have vk : v ≤ high m d f + high m d g := by
    unfold low at hu
    unfold high
    omega
  obtain ⟨i,j,k,h1,h2,h3,h4,h5,h6,e⟩ :=
    box3 _ _ _ _ _ _ u (cap m d a hp ha) (cap m d b hp hb) (cap m d c hp hc) hu uj
  obtain ⟨l,t,h7,h8,h9,h10,e'⟩ :=
    box2 _ _ _ _ v (cap m d f hp hf) (cap m d g hp hg) hv vk
  exact ⟨i,j,k,l,t,h1,h2,h3,h4,h5,h6,h7,h8,h9,h10,e,e'⟩

/-- x is the repeated type. The four other multiplicities are a,b,f,g.
    The conclusions include the residual number of pairs, residual x count,
    the number of special blocks and the actual four omission counts. -/
theorem four_one (m d x c v a b f g : Int)
    (sum : x+a+b+f+g = 2*m) (hp : 2*d ≤ m) (hx : d+x ≤ m)
    (ha : d+a ≤ m) (hb : d+b ≤ m) (hf : d+f ≤ m) (hg : d+g ≤ m)
    (hc : low d a + low d b + low d f + low d g ≤ c)
    (hv : low d x ≤ v) (hd : c+v=d) :
    let s := reserve m x c v
    0 ≤ s ∧ s ≤ v ∧ s ≤ m-2*d ∧ 0 ≤ x-c-2*s ∧ x-c-2*s ≤ m-2*d-s ∧
    ∃ i j k l : Int,
       low d a ≤ i ∧ i ≤ high m d a - s ∧ low d b ≤ j ∧ j ≤ high m d b - s ∧
       low d f ≤ k ∧ k ≤ high m d f - s ∧ low d g ≤ l ∧ l ≤ high m d g - s ∧
       i+j+k+l=c := by
  dsimp only
  generalize hs : reserve m x c v = s
  have sq : 0 ≤ s ∧ s ≤ v ∧ s ≤ m-2*d ∧ 0 ≤ x-c-2*s ∧ x-c-2*s ≤ m-2*d-s := by
    unfold low at hc hv
    unfold reserve at hs
    omega
  refine ⟨sq.1,sq.2.1,sq.2.2.1,sq.2.2.2.1,sq.2.2.2.2,?_⟩
  apply box4 _ _ _ _ _ _ _ _ c
  all_goals
    unfold low at hc hv
    unfold reserve at hs
    simp only [low,high]
    omega

/-- The exponent change retains c+2v and therefore the reserved count. -/
theorem injective (m a c v c' v' : Int)
    (hu : c+2*reserve m a c v = c'+2*reserve m a c' v')
    (hv : v-reserve m a c v = v'-reserve m a c' v') :
    c = c' ∧ v = v' := by
  have eq : c+2*v = c'+2*v' := by omega
  have eq' : reserve m a c v = reserve m a c' v' := by
    unfold reserve
    rw [eq]
  omega

/-- For a nonzero coefficient of a lower product, the internal-pair
    multidegree cannot go down. Given that condition, the weight difference
    pays for all reserved blocks when their number is positive. -/
theorem smith_gap (m a r t r₀ t₀ c v c₀ v₀ : Int)
    (hr : r₀ ≤ r) (ht : t₀ ≤ t)
    (h0 : c₀+2*v₀ ≤ m-a+r₀-t₀)
    (hs : 0 < reserve (m-r-t) (a-2*r) c v) :
    reserve (m-r-t) (a-2*r) c v ≤
      (a-r₀-2*t₀-c₀-2*v₀) - (a-r-2*t-c-2*v) := by
  unfold reserve at *
  omega

end FiveTypes

#print axioms FiveTypes.three_two
#print axioms FiveTypes.four_one
#print axioms FiveTypes.injective
#print axioms FiveTypes.smith_gap
