/-
Supplement to Note XII. Finite integer calculations only.
The set of labels is encoded by a natural number less than 256.
Label i contributes the bit 2^i. P and Q are proposed tables indexed
by block mask, with dummy zeros at the empty and odd blocks.
The tests below check the entries directly from the two trees.
-/
import Init
set_option autoImplicit false
set_option maxRecDepth 20000
set_option maxHeartbeats 12000000

namespace DegreeTable

def P : List Nat := [
   0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  1,
   0,  0,  0,  0,  0,  0,  0,  2,  0,  0,  0,  1,  0,  1,  2,  0,
   0,  0,  0,  0,  0,  0,  0,  4,  0,  0,  0,  1,  0,  1,  4,  0,
   0,  0,  0,  2,  0,  4,  2,  0,  0,  1,  2,  0,  4,  0,  0,  3,
   0,  0,  0,  0,  0,  0,  0,  1,  0,  0,  0,  1,  0,  1,  2,  0,
   0,  0,  0,  2,  0,  1,  2,  0,  0,  1,  2,  0,  4,  0,  0,  3,
   0,  0,  0,  1,  0,  4,  4,  0,  0,  1,  2,  0,  4,  0,  0,  5,
   0,  1,  2,  0,  4,  0,  0,  6,  8,  0,  0,  3,  0,  5,  6,  0,
   0,  0,  0,  0,  0,  0,  0,  1,  0,  0,  0,  1,  0,  1,  2,  0,
   0,  0,  0,  2,  0,  1,  2,  0,  0,  1,  2,  0,  4,  0,  0,  3,
   0,  0,  0,  1,  0,  4,  4,  0,  0,  1,  2,  0,  4,  0,  0,  5,
   0,  1,  2,  0,  4,  0,  0,  6,  8,  0,  0,  3,  0,  5,  6,  0,
   0,  0,  0,  1,  0,  1,  2,  0,  0,  1,  2,  0,  8,  0,  0,  3,
   0,  1,  2,  0,  4,  0,  0,  3,  8,  0,  0,  3,  0,  5, 10,  0,
   0,  1,  2,  0,  4,  0,  0,  5,  8,  0,  0,  3,  0,  5,  6,  0,
  64,  0,  0,  3,  0,  5,  6,  0,  0, 65, 10,  0, 12,  0,  0,  7]

def Q : List Nat := [
   0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  0,  2,
   0,  0,  0,  0,  0,  0,  0,  2,  0,  0,  0,  8,  0,  8,  2,  0,
   0,  0,  0,  0,  0,  0,  0,  1,  0,  0,  0,  1,  0,  1,  2,  0,
   0,  0,  0,  1,  0,  1,  2,  0,  0,  1,  8,  0,  8,  0,  0,  3,
   0,  0,  0,  0,  0,  0,  0,  2,  0,  0,  0,  1,  0,  1,  2,  0,
   0,  0,  0,  1,  0,  1,  2,  0,  0,  8,  8,  0,  8,  0,  0, 10,
   0,  0,  0,  1,  0,  1,  2,  0,  0,  1,  2,  0,  4,  0,  0,  3,
   0,  1,  2,  0,  4,  0,  0,  3,  8,  0,  0,  9,  0,  9, 10,  0,
   0,  0,  0,  0,  0,  0,  0,  2,  0,  0,  0,  1,  0,  1,  2,  0,
   0,  0,  0,  1,  0,  1,  2,  0,  0,  8,  8,  0,  8,  0,  0, 10,
   0,  0,  0,  1,  0,  1,  2,  0,  0,  1,  2,  0,  4,  0,  0,  3,
   0,  1,  2,  0,  4,  0,  0,  3,  8,  0,  0,  9,  0,  9, 10,  0,
   0,  0,  0,  2,  0,  1,  2,  0,  0,  1,  2,  0,  4,  0,  0,  3,
   0,  1,  2,  0,  4,  0,  0,  3,  8,  0,  0, 10,  0,  9, 10,  0,
   0,  1,  2,  0,  4,  0,  0,  3,  8,  0,  0,  3,  0,  5, 10,  0,
  64,  0,  0,  3,  0,  5, 66,  0,  0,  9, 10,  0, 12,  0,  0, 11]


def bit (s i : Nat) : Nat := (s >>> i) &&& 1

def pop (s : Nat) : Nat :=
  bit s 0 + bit s 1 + bit s 2 + bit s 3 +
  bit s 4 + bit s 5 + bit s 6 + bit s 7

def hi (s : Nat) : Nat := pop (s &&& 240)

def r (s : Nat) : Nat :=
  7*bit s 0 + 8*bit s 1 + 10*bit s 2 + 11*bit s 3 +
  19*bit s 4 + 20*bit s 5 + 19*bit s 6 + 20*bit s 7

def pairs (s : Nat) : Nat := (pop s * (pop s - 1)) / 2
def both (s u : Nat) : Nat := if (s &&& u) == u then 1 else 0

/-- Sum of common lengths within s in units of L. The two groups
of four contribute 1 per pair, and the pairs sharing a longer path
contribute a further 6 or 3. Column q=false denotes P. -/
def h (q : Bool) (s : Nat) : Nat :=
  3 * both s 192 +
  if q then pairs (s &&& 198) + pairs (s &&& 57) +
              6 * (both s 33 + both s 6 + both s 24)
       else pairs (s &&& 201) + pairs (s &&& 54) +
              6 * (both s 9 + both s 18 + both s 36)

def cost (q : Bool) (j s : Nat) : Nat :=
  r s + h q s + h q (j - s)

def lead (q : Bool) (j : Nat) : Nat :=
  (if q then Q else P).getD j 256

def evenBlocks : List Nat :=
  (List.range 256).filter fun j => j != 0 && pop j % 2 == 0

def subsets : Nat → Nat → List Nat
  | 0, _ => [0]
  | n+1, j =>
      let u := subsets n j
      if bit j n == 0 then u else u ++ u.map (· + 2^n)

def checkBlock (q : Bool) (j : Nat) : Bool :=
  let t := lead q j
  let k := pop j / 2
  let d := cost q j t
  let pair := j == (if q then 33 else 9)
  let six := q && j == 246
  (t &&& j) == t && pop t + 1 == k &&
  (!pair || (t == 0 && cost q j 1 == d)) &&
  (!six || (t == 66 && cost q j 6 == d)) &&
  (subsets 8 j).all fun s =>
    (pop s + 1 != k && pop s != k) ||
    s == t || (pair && s == 1) || (six && s == 6) ||
    (d + 1 ≤ cost q j s && d + 1 + hi s ≤ cost q j s + hi t)

theorem costs_P : evenBlocks.all (checkBlock false) = true := by decide +kernel
theorem costs_Q : evenBlocks.all (checkBlock true) = true := by decide +kernel

/-- Convert the two integer gap inequalities into the bound at any
scale. u and v count high labels in the alternative and the chosen set.
e is the excess from selecting one extra entry (zero or a). -/
theorem scaled_gap (k u v b L e : Nat) (hk : 1 ≤ k)
    (hh : 1 + u ≤ k + v) (hb : b < L) :
    L + u*b ≤ k*L + v*b + e := by
  have hn : (k-1)*b ≤ (k-1)*L := Nat.mul_le_mul_left _ (by omega)
  have hp : u*b ≤ (k-1+v)*b := Nat.mul_le_mul_right _ (by omega)
  have he : k*L = (k-1)*L + L := by
    rw [← Nat.succ_mul, show (k-1).succ = k by omega]
  rw [Nat.add_mul] at hp
  omega

def allSets (xs ys : List Nat) : Bool :=
  (xs.all fun x => ys.contains x) && (ys.all fun y => xs.contains y)

def fours (j : Nat) : List Nat := (subsets 8 j).filter fun s => pop s == 4

def proper (q : Bool) : Bool :=
  evenBlocks.all fun j =>
    pop j != 6 || ((fours j).map (lead q)).eraseDups.length == 3

/-- Singletons from a 4-block, doubletons from either a 6-block
or complementary 4-blocks. For the latter, allow both orders. -/
def support (q : Bool) : Bool :=
  let pairs := evenBlocks.filter fun j => pop j == 2
  let singles := (fours 255).map (lead q)
  let twoSix := pairs.map fun j => lead q (255-j)
  let fourFour := (fours 255).map fun j => lead q j + lead q (255-j)
  let pair := if q then 33 else 9
  let top := if q then 11 else 7
  let doubles := if q then [3,5,9,10,66,12] else [3,5,9,65,6,10,12]
  let without := (fours (255-pair)).map (lead q)
  allSets singles [1,2,4,8,64] &&
  allSets (twoSix ++ fourFour) doubles && allSets fourFour doubles &&
  allSets without (if q then [2,4,8] else [2,4,64]) &&
  lead q 255 == top && 1 + lead q (255-pair) == top &&
  (!q || (lead q 15 == 2 && lead q 240 == 64))

theorem proper_P : proper false = true := by decide +kernel
theorem proper_Q : proper true = true := by decide +kernel
theorem full_P : support false = true := by decide +kernel
theorem full_Q : support true = true := by decide +kernel

def swap (s : Nat) : Nat :=
  let tr : List (Nat × Nat) :=
    [(9, 6), (17, 65), (33, 18), (129, 66), (34, 130),
     (20, 68), (36, 24), (132, 72), (40, 136)]
  tr.foldl (fun t x => if t == x.1 then x.2 else if t == x.2 then x.1 else t) s

theorem involution :
    ((List.range 256).filter fun s => pop s == 2).all (fun s =>
      let u := swap s
      u < 256 && pop u == 2 && swap u == s && r s == r u && hi s == hi u &&
      h false s == h true u && h true s == h false u) = true := by decide +kernel

end DegreeTable
#print axioms DegreeTable.involution
#print axioms DegreeTable.costs_P
#print axioms DegreeTable.costs_Q
#print axioms DegreeTable.scaled_gap
#print axioms DegreeTable.proper_P
#print axioms DegreeTable.proper_Q
#print axioms DegreeTable.full_P
#print axioms DegreeTable.full_Q
