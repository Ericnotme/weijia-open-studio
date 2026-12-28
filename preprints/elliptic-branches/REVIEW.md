# Reviewing Note XIII

[Manuscript](papers/branches.pdf) · [Scope and references](RELATED-WORK.md) · [Commands](README.md#reproduce-the-calculations)

These are the checks and unresolved issues for an AI-generated draft. They do not constitute an external review. All theorem and lemma numbers below refer to the manuscript.

## 1. Reconstruct the example before using the formula

Run [crossing.py](checks/crossing.py). For the six ordinary labels take slopes $1,\ldots,6$ and depths $1,\ldots,6$. The seventh slope is 0 at depth 7. The eighth is $7^h$ at depth 8, with the vertical direction used at $h=0$. The exact input bases are on page 1. At every step the code reduces 105 primitive products in a tensor space with 256 coordinates. It separately computes 280 products of bases from complementary even supports. The latter use saturated lattices on the smaller supports.

Run [layers.py](checks/layers.py) by itself. This check adapts the Lie algebra calculation of Note XII and imports no other file from this directory. It solves for invariant tensors using weight zero and the two infinitesimal equations, evaluates them on the input bases and saturates each required support. The rank modulo $p$ at layer $k$ equals the number of exponents at most $k$. To pass to the next layer, keep the pivots and divide the residual relations by $p$. The calculation must reach the full rank of 14 before the precision runs out.

| Shared length | Ranks for $D$, starting at layer 0 | Ranks for $\Pi$ |
|---|---|---|
| 4 | 1, 2, 3, 6, 9, 12, 14 | 13, 14 |
| 5 | 1, 2, 4, 7, 10, 14 | 13, 14 |

Summing the deficits from 14 gives 51 and 46 for the first inclusion. For the second inclusion both sums are 1. The film and [Chinese guide](guide-zh.html) keep the five varying entries in trajectory order. Sorting them together with the nine fixed entries gives the list returned by the reductions.

## 2. Check the one-pair proof

**Proposition 7.** A moving block need not cause a change in the set of available coordinates. When its destination was already attained, check that some other partition still gives its source. The crossing argument constructs such partitions separately for the two directions. [orders.py](checks/orders.py) enumerates partitions, merges duplicate coordinates, and compares the actual changes with [spectrum.py](checks/spectrum.py). The extended run covers 14,108 strict comparison orders through twelve labels, 67,052 walls and 28,884 entering sets. This tests the order types in that range. Ties in the proof use limits.

**Lemma 8.** A greedy scan restricted to the original blocks of the relevant kind can miss supplies. The proof moves low reds with one blue apiece and permits reallocation of high blues. Here are two regression cases. Prices are the integers 1 through 10. In a block of size $2l$ its first $l-1$ prices are red. Cuts $(i,j)$ mean that prices at most $i$ are below the first marker and prices greater than $j$ above the second.

* At cuts $(4,5)$ start with blocks $(2,3),(4,5),(1,6,7,8,9,10)$. The two cold blocks alone need two openings. Including the red at 1 permits just one. Use $(1,2,3,4),(5,7),(6,8,9,10)$.
* At cuts $(1,1)$ start with $(1,10),(2,3,4,5),(6,7,8,9)$. The two hot blocks alone need two openings. Borrowing the blue at 10 permits one. Use $(1,3),(4,5),(2,6,7,8,9,10)$.

[repartition.py](checks/repartition.py) constructs the replacements in 450,685 partition and cut choices on even lists of two through ten ordinary labels. It verifies the original color sets, the validity of every block, attainment of both minima and agreement with exhaustive enumeration.

**Lemma 9 and Proposition 10.** Inspect integrality of the simultaneous changes of coordinates, including terms indexed by sets outside the chosen coordinate basis. The scaled corrections must have positive valuation at generic prices. The containment becomes equality only after the volume comparison. At a homogeneous wall the two costs agree there, while a translated wall changes the unadjusted sum by the shared length per exchange.

Two shortcuts fail on the inputs of Section 10.1. Requiring the two special labels to share a basic block predicts an entry 19 where the corrected value is 18. Reducing every entry containing just the first special label predicts 16 where the corrected value is 19. [minors.py](checks/minors.py) retains both cases. Another example in Section 6 gives 15 by direct computation, even though the minimum of the star bounds over all 40,320 orderings is 16.

## 3. Check the eight-label proof

1. Lemma 12 differentiates a minor at independent terminal lifts. Those lifts and the upward perturbations have separate roles. The former give a derivative bound, the latter strict optimality. Lemma 13 identifies five free singletons after a maximum-perimeter triple is fixed. Repeated marks can be separated using formal terminal variables.
2. [factors.py](checks/factors.py) enumerates the 515 down-sets and their ten permutation orbits. [polynomial.py](checks/polynomial.py) expands the ten representatives over the integers in the three-pin chart. Four determinants vanish identically. For type 6 multiply both sides by the denominator before comparing coefficients. The transfer back to arbitrary charts uses the multidegrees and change of projective coordinates in Lemma 14. [minors.py](checks/minors.py) also evaluates all 515 sets in three affine charts. The latter 1,545 calculations are sample checks.
3. Lemma 15 permits exchanges among **all** free pairs even when a replacement destroys downward closure. Check the complementary-minor argument and the coordinate weights. Cancelling 2 uses characteristic zero. The estimates later use the valuation and still apply at 2.
4. Lemma 16 is needed when two products have equal norm. In the example of Section 9.1 the smallest index valuations in the pure, unequal and retained equal cases are 60, 61 and **59**, respectively. Ignoring cancellation would give the wrong valuation of the exceptional determinant. With zero-based labels both maximizing triples give these numbers. [trees.py](checks/trees.py) uses only tree data and the determinant table. [layers.py](checks/layers.py) checks the entire list for this one example from its input bases.
5. [relabel.py](checks/relabel.py) realizes the same labelled tree 24 times at six primes and reroots each realization at all eight marks. It checks the rule on 384 maximizing triples and performs a further 48 rerooted tensor reductions. Section 9 proves the piecewise-linear extension separately using a formal tree with independent edge coefficients. Continuity across a tie does not follow from testing roots or residue data.

## 4. Limits of verification

The [extended report](checks/extended.txt) includes 914 one-pair inputs and 900 further eight-label inputs. [stress.py](checks/stress.py) uses fixed seeds. Through eight labels it reduces all pairings. Larger one-pair cases use a planar spanning set and finite precision. Every tested pivot must be recovered with room to distinguish it from zero modulo the working precision. The largest two lists have 429 entries each. These comparisons are reproducible samples. The arbitrary-dimension claim requires the proof in the manuscript.

The [21 Lean declarations](proofs/expected.txt) cover a word argument and arithmetic implications. They do not certify the construction of the Hodge lattices, the identity of the optimal minors or either main theorem in its entirety.

A useful next test would be to determine whether the smaller determinantal ideals on unrestricted eight-label trees also admit a distance formula. The proof for the top determinant uses a fixed triple and seven interchangeable quadratic columns. Its argument gives no direct replacement for smaller minors. The draft also leaves open the general elementary-divisor problem for $D$ on larger unrestricted trees.
