/-
Note XII.  Selected integer statements, checked with Lean 4.20.0.
The hypotheses encode valuation and counting estimates from the paper.
The estimates themselves and their geometric meaning are outside the file.
-/
import Init

set_option autoImplicit false
namespace Bounds

def distinguished (z x y h w : Int) : Int :=
  min z (min x (x - h + max (w - y) 0))

def extra (z x y h a b : Int) : Int :=
  max 0 (min z (min (a - (x-h)) (min (x-a) (min (b-y) (y+h-b)))))

/-- A minimum of the two special-column bounds and the ordinary one.
Here s is the sum of the first m−2 depths, w the last such depth.
For m=2 the last estimate follows from w=0 and y+h ≥ 0. -/
theorem full_upper (z x y h w s c : Int)
    (hh : 0 ≤ h)
    (c1 : c ≤ h + (x-h) + s)
    (c2 : c ≤ h + (x-h) + (y+h) + (s-w)) :
    min z (c - (h + s - max (w-y) 0)) ≤ distinguished z x y h w := by
  unfold distinguished
  omega

/-- Cases in the test of the top coefficient and its correction. -/
theorem full_lower (z x y h w : Int)
    (he : x-h < distinguished z x y h w) :
    x-h < z ∧ y < w ∧ 0 < h ∧
    (y+h ≤ w ∨ (w < y+h ∧
        distinguished z x y h w ≤ (x-h) + min (z-(x-h)) (w-y))) := by
  unfold distinguished at *
  omega

/-- All three upper bounds for a nontrivial interval, including z=0. -/
theorem joined_upper (z x y h a b r c : Int) (hz : 0 ≤ z)
    (a0 : x-h < a) (a1 : a < x) (b0 : y < b) (b1 : b < y+h)
    (hc : c = r + min a (x+y-b)) :
    c+h-r-x = min (a-(x-h)) (y+h-b) ∧
    c-r-a-y+b = min (x-a) (b-y) ∧
    min z (min (c+h-r-x) (c-r-a-y+b)) = extra z x y h a b := by
  unfold extra
  omega

/-- Price bounds when the smallest ordinary column is interpolated. -/
theorem small_column (z x y a b r newBlue : Int)
    (ha : a < x) (hb : a ≤ newBlue) :
    r + min a (x+y-b) - z ≤ r-z + min newBlue (min x (x+y-b)) ∧
    r + min a (x+y-b) - z ≤ r-z+x := by
  omega

/-- A generator survives all upper bounds exactly in the stated range. -/
theorem support (z x y h a b : Int) :
    0 < extra z x y h a b ↔
    0 < z ∧ x-h < a ∧ a < x ∧ y < b ∧ b < y+h := by
  unfold extra
  omega

/-- The powers carried by the off-target terms offset any weaker swap. -/
theorem split_tests (z x y h a b l : Int)
    (he : 0 < extra z x y h a b) :
    extra z x y h a b ≤ (x-l) + (l-a) ∧
    extra z x y h a b ≤ (l-y) + (b-l) ∧
    extra z x y h a b ≤ a-(x-h) ∧
    extra z x y h a b ≤ y+h-b := by
  unfold extra at *
  omega

/-- Degree and support counts in the removal wedge. -/
theorem removal_wedge (k d g z n j f E : Int)
    (nn : n = 2*k+4) (jj : j = d+k+2) (zz : z = g-2)
    (ff : 2*f + 2*g = n) (ee : E = 2*f-(j-z)) (hn : 0 ≤ E) :
    f = k-z ∧ k-1-z = f-1 ∧ d+E = k-z-2 ∧ d ≤ k-z-2 := by
  omega

/-- Degree and support counts in the addition wedge. -/
theorem addition_wedge (k d g n j f : Int)
    (nn : n = 2*k+4) (jj : j = d+k+2) (ff : 2*f+2*g = n) :
    n - (k+1) - g = f+1 ∧ d+n-j-g = f ∧ d+n-j = k+2 := by
  omega

/-- The greedy opening is possible when the comparison uses s or more
blocks through the first demand beyond the previous capacity. -/
theorem high_open (s used supplies capacity comparison old : Int)
    (hs : s ≤ used) (enough : capacity+1+2*used ≤ supplies)
    (oldCount : old ≤ supplies) (cert : comparison ≤ old-2*s) :
    3 ≤ supplies-(capacity+2*(s-1)) ∧
    comparison ≤ supplies-2*s ∧ capacity < supplies-2*s := by
  omega

/-- Residual balance at either wall. Here sign=1 for the lower wall
and sign=−1 for the upper. extraBlocks counts the blocks still free. -/
theorem wall (t p q sign extraBlocks : Int)
    (hs : sign = 1 ∨ sign = -1)
    (h : 2*extraBlocks = t-p-q+sign) (hp : 1 ≤ extraBlocks) :
    t ≥ p+q+2-sign ∧
    (t ≥ p+q+4-sign ∨ (extraBlocks = 1 ∧
         ((sign = 1 ∧ t-(p-1) = q+2) ∨ (sign = -1 ∧ t-1-p = q+2)))) := by
  omega

/-- At the two ends of the cut a canonical block is redundant. -/
theorem windows (x y h a b : Int) (left : a < x) (right : y < b)
    (survive : (a+b < x+y ∧ x-h < a) ∨ (x+y < a+b ∧ b < y+h)) :
    x-h < a ∧ a < x ∧ y < b ∧ b < y+h := by
  omega

/-- At a large prime all predicted exponents are the same. -/
theorem large_primes (c : Int) (hc : 0 < c) :
    distinguished (2*c) (3*c) (3*c) (2*c) (2*c) = c ∧
    extra (2*c) (3*c) (3*c) (2*c) (2*c) (4*c) = c := by
  unfold distinguished extra
  omega

/-- Margins for the removal case in the arbitrary-prime family. -/
theorem growth_margin (B L U E c loss : Int) (hs : E = c+loss)
    (hb : E ≤ B) (hc : 0 < c) (hl : 0 ≤ loss)
    (deep : 9*B < L) (blue : 2*B < U) :
    10*B-L+loss+c ≤ 4*B ∧ 10*B-L+loss+c ≤ U := by
  omega

/-- Positive thresholds determine a single closed interval in each depth. -/
theorem interval (z x y h a b q : Int) (hq : 0 < q) :
    q ≤ extra z x y h a b ↔
    q ≤ z ∧ x-h+q ≤ a ∧ a ≤ x-q ∧ y+q ≤ b ∧ b ≤ y+h-q := by
  unfold extra
  omega

/-- Special and ordinary depths used in the inverse construction. -/
theorem inverse (M t w b : Int) (ht : 0 ≤ t) (hw : 0 ≤ w) (hb : w ≤ M)
    (depth : b = t+2*M+1+w ∨ b = t+2*M+1+(2*M-w)) :
    distinguished (t+M) (t+2*M) (t+2*M+1) (2*M) (t+M) = t ∧
    extra (t+M) (t+2*M) (t+2*M+1) (2*M) (t+M) b = w := by
  unfold distinguished extra
  omega

#print axioms interval
#print axioms inverse
#print axioms full_upper
#print axioms full_lower
#print axioms joined_upper
#print axioms small_column
#print axioms support
#print axioms split_tests
#print axioms removal_wedge
#print axioms addition_wedge
#print axioms high_open
#print axioms wall
#print axioms windows
#print axioms large_primes
#print axioms growth_margin
end Bounds
