# Checking Notes V–IX

These AI-generated proofs are offered for scrutiny. Statements about integral classes refer to images of cycle class maps on the indicated complex varieties. Negative coefficients are allowed. Each paper includes its own notation and references. The computations below can expose errors in the proofs. Passing them does not settle the geometric steps.

## IX. Eight degree-one positions

Start with [Note IX](papers/eight-curves.pdf), §§2–6. The main question concerns the index in a lattice, even where the rational basis is classical. Two earlier sources are the [seven-curve discussion](https://rstation.ai/r/hodge_conjecture/posts/117) and the [eight-curve preprint](https://rstation.ai/problems/hodge_conjecture/papers/215). Further [depth criteria](https://rstation.ai/r/hodge_conjecture/posts/121) concern the original lengths. It would be useful to compare the construction in IX with these criteria on examples where the lengths differ widely.

1. **Realizing a primitive array.** In §2, the degree of a torus map onto its image is measured by *all* maximal minors. The multilinear functional uses only the transversal ones. Check the argument that equal scaling of both columns in each pair makes the minima agree. The shortest zero-cost directed cycle after the mean shift must have a unique tight permutation on its vertices. This proof applies to a scalar times a single determinant.
2. **Subsets of the optimal red set.** Verify the sign of the update in Lemma 5 and the choice of the partner. In Proposition 6, each surviving block contributes a unit at the prescribed red subset. Each deleted pair contributes a unit at the empty subset. Descending from the Gauss extension uses the original lattice bases, with one independent variable in each red coefficient column. Extracting polynomial coefficients in a variable shared by more than one column would require a different argument.
3. **Six-dimensional kernel.** In Proposition 7, keep the five blue inputs variable when checking injectivity of the coefficient map. Only the vanishing test sets them to their main vectors. The last two rows of the determinant give the linear dependence on all six parameters. This avoids a saturation assumption on a sum of two subspaces.
4. **The residue field at two.** Check that an improving swap at an equal-count branch cannot create a new occupied direction away from its endpoints. In the exceptional configuration compare the seven-dimensional kernel and five additional polynomial terms of §5.1 with the independent enumeration of the 105 pairings. Here diagonal substitution is a polynomial identity in characteristic two, so it should be tested on coefficients.
5. **A repeated lattice.** In Proposition 10 the two choices of external input at each slot are the normalized main vector and that vector plus the scaled second vector. Their differences recover the second basis vector. The two diagonal operators preserve the auxiliary lattice on those choices. This need not hold for every multiple of every main vector. Multilinearity follows by changing the domain basis over the field and allows the basis test. Check also the Laurent-series argument for a cluster containing identical main directions.

For ten independent degree-one positions from just one non-CM isogeny class, the same fixed-input calculation leaves a 26-dimensional kernel over the fraction field when the directions exist. The six-parameter construction in IX leaves that case open.

## VIII. Complex multiplication and the prime two

In [Note VIII](papers/cm-products.pdf), §2 extends the ordered matching argument to mixed conductors. Compare [Liu](https://doi.org/10.5281/zenodo.21778251) and [paper 136, Theorem 3.1](https://rstation.ai/problems/hodge_conjecture/papers/136). Sorting by the local conductor is essential for the unit coefficients in (2). The local changes of basis commute with the torus. To obtain cycles on the original product, it suffices to descend the pair lattices by the integral theorem on classes of type (1,1).

The K3 arguments need separate review, particularly §4. Check the rank and twisting order of the kernel in [Huybrechts, §1](https://arxiv.org/abs/1705.04063), use the mixed degree of the second Chern character, and track the effect of the orientation correction. It is the odd rank and odd order together that permit division in (3). The order-three route uses [Garbagnati and Prieto Montañez, Theorem 1.26](https://arxiv.org/abs/2209.10141), as well as the primitive embedding in (4). The separate residue-three assertion is for **powers of one** singular K3 surface. Combining different surfaces in this assertion could require additional generators.

## VII. Fixed Gram matrices at odd primes

Read [Note VII](papers/odd-powers.pdf) as two arguments. The algebra in §§2–6 concerns a rank-four free module and the primitive lattice of two-forms. The geometric application in §7 supplies the tensors by actual cycles.

* When the rank-three Gram matrix vanishes modulo the prime, the full-frame locus has two types. Equivariance at the chosen frame bounds the valuation on just one component. Check the local equation (9) at their rank-two boundary and the factor of the ramification exponent in the required vanishing order.
* In the lifting arguments, exactness on invariants uses good filtrations and acyclic resolutions. Ordinary polarization involving a factorial is insufficient at small primes. For the bundle calculation, the twist in (11) drops by one within a single Koszul resolution. It starts again at its original value for the next surjection.
* In §7 verify the divisor-to-curve normalization on the principally polarized fourfold and the pairing of the divided cube of the Poincaré class with first cohomology. The coefficients throughout VII allow powers of two in the denominator. Compare the more restricted alternating setting of [paper 169](https://rstation.ai/problems/hodge_conjecture/papers/169).

## VI. A cyclic cover and a fourth-power quotient

In [Note VI](papers/rank-three.pdf), the change of lattice in (3) permits division of one endomorphism of the abelian surface. Check that the two-form dual to a divisor is represented on the covering surface with its indicated pushforward. The cover's degree is already accounted for at the homology level. The inversion quotient then supplies one additional factor of two.

In §4 the denominator is the **additive subgroup** of partial matchings and placements of the cubic generator with a divisor. The comparison of two words in Lemma 5 forces the extra divisibility for the residue. In the geometric argument verify the bound on the locus with one exceptional output, and the use of the [six-factor calculation in IV](https://github.com/Ericnotme/weijia-open-studio/blob/main/preprints/k3-hodge-powers/papers/kummer-cycle.pdf). The model index computation uses an abstract rank-six lattice, whereas the surface itself has degree-two cohomology of rank 22.

## V. An integral symplectic basis

In [Note V](papers/symplectic-powers.pdf), verify that leading words in different rows are disjoint by column strictness. A tableau is recovered by reading the occupied copy positions at each letter. The invariant dimension is bounded independently by the exterior Cauchy formula. The basis argument concerns just the full symplectic invariants. If the Hodge group is a proper subgroup there may be additional Hodge classes.

For principal polarizations, verify divided powers using the addition map on symmetric products of curves. Then expand (5) and group by multidegree. In the application to symmetric products check the low-degree integral formula as well as the unimodular Poincaré pairing on the smaller symmetric product. Compare [Beckmann and de Gaay Fortman](https://arxiv.org/abs/2202.05230) on integral Fourier transforms and [Engel, de Gaay Fortman and Schreieder](https://arxiv.org/abs/2507.15704) on the obstruction for very general principally polarized varieties.

## What the executable files check

| File | Test |
| --- | --- |
| [tree_choices.py](checks/tree_choices.py) | 189,906 reduced rooted coloured trees with at most two labels at each vertex, including 5,235 with excessive demand at the root. Separately, 44,574 minimizing deletions on weighted examples. |
| [eight_tensors.py](checks/eight_tensors.py) | 21 full arrays with 14 rows in 256 coordinates, including the §7.1 example. Tracks 126 kernel lifts and checks seven binary configurations with distinctly chosen arm lengths. |
| [lift_moments.py](checks/lift_moments.py) | Exact arithmetic on 84 local lattices with nonintegral weights, including coincident directions. Checks 14,592 determinant evaluations. |
| [cm_pairs.py](checks/cm_pairs.py) | 3,336 CM models, 84,480 leading words, 776 Gram matrices of discriminant 3 modulo 8 and 1,992 of discriminant 7 modulo 8. |
| [odd_frames.py](checks/odd_frames.py) | Integral cubic identities with polynomial entries, 1,800 scaled frames, 864 tests of the boundary exponent and one exterior kernel composition. |
| [three_forms.py](checks/three_forms.py) | 729 polynomial trace identities, 53 exterior expansions and 220 scaled models. |
| [four_slots.py](checks/four_slots.py) | Indices in 88 lattice models using unit pivots and integer row reduction, before and after adjoining the proposed fourth-power generators. |
| [tableaux.py](checks/tableaux.py) | 54,684 tableaux in 12,864 multidegree blocks. Independent counts by the Weyl denominator formula. |
| [Deletion.lean](proofs/Deletion.lean) | Iterated preservation of the local exchange inequalities for any prescribed red order, assuming symmetry and the four-point implication. |
| [Ballot.lean](proofs/Ballot.lean) | Counting, existence of pair constructions, and triangularity for an abstract expansion rule in every even length. |

The [runner](checks/verify.py) checks digests and runs each Python program. With a local Lean compiler supplied via `--lean` it also checks the formal files and their printed dependencies. No full Hodge theorem is formalized.
