/-
  Numerical witnesses in Sections 7, 8 and 9.1. Lean 4.20.0, Init only.
  All closed propositions are checked by reduction in the kernel.
  No proof of a geometric implication or of minimality is asserted.
-/
import Init

namespace FermatWords

set_option maxRecDepth 16000
set_option maxHeartbeats 4000000

def residueSum (d t : Nat) (xs : List Nat) : Nat :=
  xs.foldl (fun s a => s + (t*a % d)) 0

def balanced (d : Nat) (xs : List Nat) : Bool :=
  xs.all (fun a => 0 < a && a < d) &&
  (List.range d).all (fun t =>
    Nat.gcd d t != 1 || 2 * residueSum d t xs == d * xs.length)

def lowerLetter (q a : Nat) : List Nat :=
  if a % 2 = 0 then [a / 2] else if a = q then [] else
    [a % q, q - (((a+q)/2) % q)] -- a minus sign is absorbed by opposition

def lower (q n : Nat) (w : List Nat) : List Nat :=
  if n = q then w else w.flatMap (lowerLetter q)

def pairLabel (s a : Nat) := min (a % s) (s - a % s)

def reps (s : Nat) : List Nat :=
  (List.range s).filter (fun a => 2*a < s && Nat.gcd s a == 1)

def oddRectangles (s t n : Nat) (w : List Nat) : Bool :=
  let q := s*t
  let v := lower q n w
  (n == q || (n == 2*q && q%2 == 1)) && balanced n w && balanced q v &&
  (reps s).all (fun i => (reps t).all (fun j =>
    (v.filter (fun b => pairLabel s b == i && pairLabel t b == j)).length % 2 == 1))

-- none is a simple preimage of one. some z means a signed order, including zero.
abbrev Row := Nat × List (Option Int)

structure Side where
  triples : List (List Nat)
  rows : List Row

def admissible (r : Row) : Bool :=
  let m := r.2
  r.1 > 0 && m.length == 3 && m.any (fun a => a != some 0) &&
  ((m.filter (fun a => a == none)).length ≤ 1) &&
  ((m.takeWhile (fun a => a != none)).all (fun a => a == some 0) ||
    m.all (fun a => a != none))

def zeroOrder : Option Int → Nat
  | none => 0
  | some z => z.toNat

def oneOrder : Option Int → Nat
  | none => 1
  | some _ => 0

def poleOrder : Option Int → Nat
  | none => 0
  | some z => (-z).toNat

def contribution (v : List Nat) (a : Option Int) : Nat :=
  v[0]! * zeroOrder a + v[1]! * oneOrder a + v[2]! * poleOrder a

def weight (S : Side) (r : Row) : Nat :=
  (List.range 3).foldl (fun s i => s + contribution S.triples[i]! r.2[i]!) 0

def column (S : Side) (i : Nat) (f : Option Int → Nat) : Nat :=
  S.rows.foldl (fun s r => s + r.1 * f r.2[i]!) 0

def goodColumn (S : Side) (i : Nat) : Bool :=
  let d := column S i zeroOrder
  d > 0 && column S i oneOrder == d && column S i poleOrder == d

def goodTriple (q : Nat) (v : List Nat) : Bool :=
  v.length == 3 && v.all (fun a => 0 < a && a < q) &&
  v.sum % q == 0 && v.foldl Nat.gcd q == 1

def goodSide (q : Nat) (S : Side) : Bool :=
  let G := S.rows.foldl (fun s r => s + r.1 * Nat.gcd q (weight S r)) 0
  let total := (List.range 3).foldl (fun s i => s + column S i zeroOrder) 0
  S.triples.length == 3 && S.triples.all (goodTriple q) && S.rows.all admissible &&
  (List.range 3).all (goodColumn S) && G > q * total

def joined (q : Nat) (A B : Side) : List Nat :=
  A.triples.flatten ++ B.triples.flatten.map (fun a => q - a)

def goodPair (s t : Nat) (A B : Side) : Bool :=
  let q := s*t
  goodSide q A && goodSide q B && oddRectangles s t q (joined q A B) &&
  (List.range q).all (fun u =>
    let a := residueSum q u A.triples.flatten
    let b := residueSum q u B.triples.flatten
    Nat.gcd q u != 1 || (a == b && (a == 4*q || a == 5*q)))

-- The following data block is compared to both JSON files by tests.py.
-- BEGIN DATA
def A35 : Side := ⟨[[4, 2, 29], [6, 32, 32], [3, 21, 11]], [
  (3, [none, some (0), some (-3)]),
  (3, [some (-1), some (1), some (0)]),
  (5, [some (0), none, some (1)]),
  (5, [some (0), some (-1), some (1)]),
  (10, [some (0), some (0), none]),
  (1, [some (3), some (2), some (-1)])]⟩

def B35 : Side := ⟨[[8, 4, 23], [12, 29, 29], [6, 10, 19]], [
  (2, [none, some (1), some (-1)]),
  (2, [some (-1), some (1), some (0)]),
  (4, [some (0), none, some (1)]),
  (1, [some (0), some (-1), some (-4)]),
  (3, [some (0), some (-1), some (1)]),
  (7, [some (0), some (0), none]),
  (1, [some (2), some (0), some (-1)])]⟩

def A44 : Side := ⟨[[29, 18, 41], [9, 9, 26], [33, 20, 35]], [
  (3, [none, some (-1), some (0)]),
  (1, [some (-3), some (1), some (0)]),
  (6, [some (0), none, some (-1)]),
  (11, [some (0), some (0), none]),
  (8, [some (0), some (0), some (1)]),
  (5, [some (0), some (1), some (-1)]),
  (3, [some (1), some (-1), some (1)])]⟩

def B44 : Side := ⟨[[19, 2, 23], [27, 19, 42], [25, 25, 38]], [
  (1, [none, some (-1), some (0)]),
  (1, [some (-1), some (1), some (-1)]),
  (1, [some (0), none, some (1)]),
  (2, [some (0), some (0), none]),
  (1, [some (0), some (0), some (-1)]),
  (1, [some (1), some (0), some (1)])]⟩

def A51 : Side := ⟨[[4, 10, 37], [28, 28, 46], [23, 34, 45]], [
  (6, [none, some (-2), some (0)]),
  (3, [some (-2), some (1), some (0)]),
  (12, [some (0), none, some (1)]),
  (21, [some (0), some (0), none]),
  (17, [some (0), some (0), some (-1)]),
  (9, [some (0), some (1), some (1)]),
  (2, [some (3), some (0), some (-2)])]⟩

def B51 : Side := ⟨[[8, 11, 32], [19, 48, 35], [32, 30, 40]], [
  (2, [none, some (0), some (-1)]),
  (2, [some (-1), some (1), some (0)]),
  (3, [some (0), none, some (0)]),
  (1, [some (0), some (-2), some (1)]),
  (2, [some (0), some (0), none]),
  (1, [some (0), some (1), some (1)]),
  (1, [some (2), some (-1), some (0)])]⟩

def A52 : Side := ⟨[[23, 2, 27], [25, 44, 35], [27, 26, 51]], [
  (3, [none, some (0), some (-2)]),
  (3, [some (-1), some (1), some (0)]),
  (13, [some (0), none, some (0)]),
  (4, [some (0), some (-3), some (-1)]),
  (10, [some (0), some (0), none]),
  (10, [some (0), some (1), some (1)]),
  (1, [some (3), some (-1), some (0)])]⟩

def B52 : Side := ⟨[[37, 25, 42], [27, 32, 45], [20, 5, 27]], [
  (11, [none, some (0), some (-1)]),
  (5, [none, some (1), some (0)]),
  (8, [some (-2), some (0), some (1)]),
  (5, [some (0), none, some (1)]),
  (13, [some (0), some (0), none]),
  (1, [some (1), some (0), some (-2)]),
  (5, [some (3), some (-1), some (0)])]⟩

def A57 : Side := ⟨[[15, 8, 34], [46, 16, 52], [27, 38, 49]], [
  (7, [none, some (-1), some (2)]),
  (31, [none, some (0), some (-1)]),
  (19, [some (-2), some (1), some (0)]),
  (19, [some (0), none, some (0)]),
  (31, [some (0), some (0), none]),
  (4, [some (1), some (-3), some (0)]),
  (17, [some (2), some (0), some (1)])]⟩

def B57 : Side := ⟨[[17, 50, 47], [24, 1, 32], [20, 38, 56]], [
  (10, [none, some (-2), some (0)]),
  (5, [some (-2), some (0), some (1)]),
  (20, [some (0), none, some (-1)]),
  (21, [some (0), some (0), none]),
  (19, [some (0), some (1), some (0)]),
  (8, [some (1), some (0), some (2)]),
  (1, [some (2), some (1), some (-1)])]⟩

def A68 : Side := ⟨[[25, 46, 65], [4, 19, 45], [49, 34, 53]], [
  (3, [none, some (-2), some (0)]),
  (3, [some (-1), some (-2), some (1)]),
  (19, [some (0), none, some (1)]),
  (7, [some (0), some (-1), some (-3)]),
  (22, [some (0), some (0), none]),
  (17, [some (0), some (1), some (0)]),
  (1, [some (3), some (2), some (-1)])]⟩

def B68 : Side := ⟨[[39, 35, 62], [47, 41, 48], [7, 34, 27]], [
  (4, [none, some (2), some (1)]),
  (4, [some (-1), some (1), some (-1)]),
  (18, [some (0), none, some (-1)]),
  (17, [some (0), some (-1), some (0)]),
  (22, [some (0), some (0), none]),
  (6, [some (0), some (1), some (3)]),
  (1, [some (4), some (-1), some (0)])]⟩

def g12 : Nat × List Nat := (12, [1, 8, 9, 6])
def g15 : Nat × List Nat := (15, [1, 7, 10, 12])
def g20 : Nat × List Nat := (20, [3, 8, 19, 10])
def g21 : Nat × List Nat := (21, [1, 10, 15, 16])
def g28 : Nat × List Nat := (28, [5, 13, 17, 21])
def g33 : Nat × List Nat := (66, [19, 26, 43, 44])
def g39 : Nat × List Nat := (78, [25, 43, 49, 39])
def g55 : Nat × List Nat := (110, [1, 31, 81, 91, 71, 55])

def a12 : Nat × List Nat := (12, [1, 8, 9])
def a15 : Nat × List Nat := (30, [1, 20, 24])
def a20 : Nat × List Nat := (20, [3, 8, 19])
def a21 : Nat × List Nat := (42, [1, 24, 38])
def a28 : Nat × List Nat := (28, [5, 13, 17, 21])
def a33 : Nat × List Nat := (66, [19, 26, 43, 44])
def a35 : Nat × List Nat := (70, [10, 12, 13, 53, 56, 66])
def a39 : Nat × List Nat := (78, [25, 43, 49])
def a44 : Nat × List Nat := (44, [8, 11, 15, 19, 27, 31, 43])
def a51 : Nat × List Nat := (102, [7, 19, 25, 60, 68, 87, 91])
def a52 : Nat × List Nat := (156, [24, 51, 63, 75, 87, 97, 149])
def a55 : Nat × List Nat := (110, [1, 31, 81, 91, 71])
def a57 : Nat × List Nat := (114, [23, 41, 64, 66, 71, 77])
def a68 : Nat × List Nat := (204, [25, 49, 89, 101, 121, 137, 145, 149])
-- END DATA

theorem geometricShort :
    oddRectangles 3 4 g12.1 g12.2 &&
    oddRectangles 3 5 g15.1 g15.2 &&
    oddRectangles 4 5 g20.1 g20.2 &&
    oddRectangles 3 7 g21.1 g21.2 &&
    oddRectangles 4 7 g28.1 g28.2 &&
    oddRectangles 3 11 g33.1 g33.2 &&
    oddRectangles 3 13 g39.1 g39.2 &&
    oddRectangles 5 11 g55.1 g55.2 := by decide +kernel

theorem incidence35 : goodPair 5 7 A35 B35 := by decide +kernel
theorem incidence44 : goodPair 4 11 A44 B44 := by decide +kernel
theorem incidence51 : goodPair 3 17 A51 B51 := by decide +kernel
theorem incidence52 : goodPair 4 13 A52 B52 := by decide +kernel
theorem incidence57 : goodPair 3 19 A57 B57 := by decide +kernel
theorem incidence68 : goodPair 4 17 A68 B68 := by decide +kernel

theorem upperWitnesses :
    oddRectangles 3 4 a12.1 a12.2 &&
    oddRectangles 3 5 a15.1 a15.2 &&
    oddRectangles 4 5 a20.1 a20.2 &&
    oddRectangles 3 7 a21.1 a21.2 &&
    oddRectangles 4 7 a28.1 a28.2 &&
    oddRectangles 3 11 a33.1 a33.2 &&
    oddRectangles 5 7 a35.1 a35.2 &&
    oddRectangles 3 13 a39.1 a39.2 &&
    oddRectangles 4 11 a44.1 a44.2 &&
    oddRectangles 3 17 a51.1 a51.2 &&
    balanced a52.1 a52.2 &&
    oddRectangles 5 11 a55.1 a55.2 &&
    oddRectangles 3 19 a57.1 a57.2 &&
    balanced a68.1 a68.2 := by decide +kernel

def boundary := [14,25,31,74,79,86,92,103,117]

theorem boundary69 : oddRectangles 3 23 138 boundary := by decide +kernel

#print axioms incidence68
#print axioms upperWitnesses

def children (d : Nat) (r : Nat × Nat) : List Nat :=
  (List.range r.1).map (fun j => r.2 + j * (d / r.1))

def parent (r : Nat × Nat) : Nat := r.1 * r.2

def valid (d : Nat) (r : Nat × Nat) : Bool :=
  (r.1 == 2 || r.1 == 3 || r.1 == 13) && d % r.1 == 0 &&
  r.2 > 0 && r.2 < d / r.1

def coefficient (w : List Nat) (i : Nat) : Nat :=
  w.foldl (fun n a => if i == a then n+1 else n) 0

-- Check A - W = sum(pos) - sum(neg) in the free signed coordinates,
-- where each distribution is the sum of its children minus its parent.
def identity (a : Nat × List Nat) (q : Nat) (A B : Side)
    (pos neg : List (Nat × Nat)) : Bool :=
  let d := a.1
  let w := (joined q A B).map (fun i => i * (d / q))
  let lhs := a.2 ++ pos.map parent ++ neg.flatMap (children d)
  let rhs := w ++ neg.map parent ++ pos.flatMap (children d)
  d == 3*q && (pos ++ neg).all (valid d) &&
  (lhs ++ rhs).all (fun i => 0 < i && i < d) &&
  (List.range d).all (fun i => 2*i ≥ d ||
    (coefficient lhs i + coefficient rhs (d-i) ==
      coefficient rhs i + coefficient lhs (d-i)))

def doubleRows (indices : List Nat) := indices.map (fun i => (2,i))

theorem identity156 : identity a52 52 A52 B52
    (doubleRows [9,18,24,33,36] ++ [(13,3)])
    (doubleRows [6,12,21,27,30] ++ [(3,7)]) := by decide +kernel

theorem identity204 : identity a68 68 A68 B68
    (doubleRows [3,6,15,21,25,27,30,39,42,49,50] ++ [(3,1),(3,9),(3,13)])
    (doubleRows [1,2,4,13,18,24,26,36,48] ++ [(3,8),(3,15)]) := by decide +kernel

#print axioms identity156
#print axioms identity204

end FermatWords
