/-
Addendum to Note XII. Binary separation, bounds on lengths, the count
at a paired test, and the numerical table in Section 9. This file has
no statements about cohomology or subvarieties.
-/
import Init
set_option autoImplicit false
set_option maxHeartbeats 6000000
set_option maxRecDepth 12000

namespace Branches

/-- Read the smallest power first. -/
def code : List Bool → Nat
  | [] => 0
  | b :: tail => (if b then 1 else 0) + 2*code tail

theorem injective (A B : List Bool) (len : A.length = B.length)
    (eq : code A = code B) : A = B := by
  induction A generalizing B with
  | nil =>
    cases B <;> simp_all
  | cons a rest ih =>
    cases B with
    | nil => simp at len
    | cons b tail =>
      simp only [List.length_cons] at len
      cases a <;> cases b <;> simp [code] at eq
      · have h := ih tail (by omega) (by omega)
        rw [h]
      · omega
      · omega
      · have h := ih tail (by omega) (by omega)
        rw [h]

theorem within_group (m : Int) (A B : List Bool) (len : A.length = B.length)
    (eq : m-(code A : Int) = m-(code B : Int)) : A = B := by
  apply injective A B len
  omega

theorem between_groups (v U L a b : Int)
    (ha : a ≤ U) (hb : L ≤ b) (sep : U < L) : v-b < v-a := by
  omega

theorem gap (a a' H H' R Hmax margin : Int)
    (h : H ≤ Hmax) (h' : H' ≤ Hmax) (hr : R = 2*Hmax+2)
    (step : a' = a+R+margin) : a+H+margin+2 ≤ a'-H' := by
  omega

theorem deep_bounds (v y h B H M H' x : Int)
    (hh : 2*M < h) (hv : v = y+h) (hB : B = 2*H+2) (hn : 0 ≤ H)
    (hh' : 0 ≤ H' ∧ H' ≤ H) (hx : B ≤ x ∧ x ≤ M-H) :
    y+M < v-x-H' ∧ v-M ≤ v-x-H' ∧ v-x+H' ≤ v-2 := by
  omega

/-- Last red t of Y' lies no earlier than j. The case f' > i
requires an omitted shallow red in X' and is excluded here. -/
theorem forced (k n i j f g t : Int)
    (hn : n = 2*k+4) (hj : j = i+k+1)
    (hfg : 2*f+2*g = n) (small : f ≤ i)
    (late : j ≤ t) (room : g+1 ≤ n-t) :
    j = t ∧ f = i ∧ g-2 = k-i ∧ n-j = g+1 := by
  omega

theorem sublist_order (v L w w' D A B : Int)
    (h : v-L = w'+D+A) (hD : 0 ≤ D) (hw : w ≤ w') (hB : B ≤ A) :
    w+B ≤ v-L := by
  omega

theorem scale (p e v L : Int) (hp : 0 < p) (he : e = v-L) (h : 0 ≤ e) :
    0 ≤ p*e ∧ p*e = p*v-p*L := by
  exact ⟨Int.mul_nonneg (by omega) h, by rw [he, Int.mul_sub]⟩

/- Ordinary labels are 1 through 10. Lists below use a dummy zero. -/
def height (i : Nat) : Int :=
  ([0,10,9,6,5,8,7,4,3,2,1] : List Int).getD i 0

def depth (i : Nat) : Int :=
  ([0,92,101,116,129,338,341,345,345,344,342] : List Int).getD i 0

def edge (i j : Nat) : Int := if i = j then 0 else min (height i) (height j)
def allLabels : List Nat := [1,2,3,4,5,6,7,8,9,10]
def shallow : List Nat := [1,2,3,4]
def deep : List Nat := [5,6,7,8,9,10]
def incident (i : Nat) := (allLabels.map fun j => edge i j).sum

theorem switch_table :
    allLabels.map (fun i => depth i - incident i) = [47,56,77,94,294,299,315,321,327,333] ∧
    allLabels.map (fun i => depth i + incident i) = [137,146,155,164,382,383,375,369,361,351] := by
  decide +kernel

def loss (i j : Nat) : Int :=
  (allLabels.map fun a => if a = i ∨ a = j then 0 else
    max (edge i a-edge j a) (edge j a-edge i a)).sum

theorem shallow_exchanges : (shallow.all fun i => shallow.all fun j =>
    decide (i < j → depth j-depth i-loss i j = 9*((j:Int)-(i:Int)) ∧
                        depth j-depth i-loss i j > 8)) = true := by
  decide +kernel

def later (j : Nat) : Int :=
  (allLabels.map fun a => if j < a then edge j a else 0).sum

def price (j : Nat) : Int :=
  depth j - later j + (7-(j:Int))*height j

theorem deep_prices : deep.map price = [337,338,339,339,339,339] := by
  decide +kernel

def deficit (j a : Nat) : Int := max 0 (height j-height a)
theorem correction :
    (shallow.map fun a => deficit 5 a).sum = 5 ∧
    (deep.map fun a => deficit 5 a).sum = 23 ∧
    47 > 7+3+23+5+8 := by
  decide +kernel

def order (j : Nat) (P : List Nat) : Int :=
  340-depth j + later j - (P.map fun a => edge j a).sum

theorem concrete_exponents :
    [[2,3],[2,4],[3,4]].map (order 5) = [5,6,8] ∧
    [[3],[4],[5]].map (order 6) = [3,4,2] ∧
    order 7 [] = 1 ∧ (173 : Int)-166 = 7 := by
  decide +kernel

#print axioms injective
#print axioms within_group
#print axioms between_groups
#print axioms gap
#print axioms deep_bounds
#print axioms forced
#print axioms sublist_order
#print axioms scale
#print axioms switch_table
#print axioms shallow_exchanges
#print axioms deep_prices
#print axioms correction
#print axioms concrete_exponents
end Branches
