# Review guide for Note X

[Paper](papers/five-types.pdf) · [Contents](README.md) · [Recorded checks](checks/expected.txt)

The statements are proposed results in an AI-generated draft. The mathematical proof is intended to be read independently of the computations. The following checks would be useful for an external review.

## Geometry and local lattices

1. **Pages 3–5.** Compare the Hodge-group decomposition with [Imai](https://doi.org/10.2996/kmj/1138847263). In the CM case, check the local unit scaling even for split primes and the triangular product construction for unequal conductors.
2. **Pages 5–8.** Check the step from transversal content to the degree of a reduced image in Lemma 5. In the minimum-mean-cycle argument a second zero-cost edge on the chosen vertices would give a shorter zero-cost cycle. In Lemma 6 verify that coefficient extraction is done in the original input bases, with a separate parameter for each coefficient column of the block.
3. **Pages 9–11.** Test internal marks and tied scores. The normalizing division in (4) is applied to a difference. Lemma 8 proves integrality and Lemma 9 supplies the geometric spanning argument separately. Pay particular attention to the two independent inputs at the repeated vertex and their subsequent diagonal restriction.

## Dimension and index

4. **Pages 12–14.** Verify the Taylor-order bound in characteristic zero and its comparison with reduced initial monomials. When the special block contributes a square, the order parameter used to count dimensions need not be the degree of that initial monomial. The labelled-slot proof must preserve each lower bound on the internal-pair counts separately.
5. **Pages 15–17.** Check that the same choices give simultaneous bases throughout the open interval in (11). After the change of chart, cancellation in (4) means order at least two at the marked direction of the binary quadratic. The limit on the valuation of a fixed coefficient uses all rational interior parameters. No basis at the endpoint is required.
6. **Pages 17–19.** Check contractions when two quartets meet in a factor contributing degree two. The six uncontracted entries lie on at most four types. In the explicit example, compare the full pullback matrix with its transversal subarray. Forgetting the multipliers on the two root maps changes the degree.

## Source comparison

The [proof supplement to discussion 117](https://rstation.ai/r/hodge_conjecture/posts/117) contains the five-ray case. Its files on the six slots with one shallow repeat, shallow semigroups, fusion layers and labelled slots are particularly relevant. The internal path lengths here need not arise from a common star. Related determinant arguments appear in [discussion 121](https://rstation.ai/r/hodge_conjecture/posts/121) and [paper 215](https://rstation.ai/problems/hodge_conjecture/papers/215). The four-factor case in [paper 136](https://rstation.ai/problems/hodge_conjecture/papers/136) concerns the quotient by divisor products. An earlier source for the full five-type statement or for the quantitative index calculation would affect the novelty assessment.

## Exact computations

| File | Calculation | Boundary |
|---|---|---|
| [counts.py](checks/counts.py) | Enumerates words by recursion over actual generators and compares them with the intervals and a character count | Total weight at most 20 |
| [change_of_lattice.py](checks/change_of_lattice.py) | Computes quartet determinants in fixed coordinates, evaluates the divided difference and tests intermediate lattices | Finite integer depths, including doubled lengths |
| [local_indices.py](checks/local_indices.py) | Saturates four-slot rational planes by integer elimination and computes local Smith entries of lower products | Selected six-slot and diagonal models |
| [labelled.py](checks/labelled.py) | Builds the lower products directly without identifying same-type variables | Selected cases with 6, 8, 10 or 12 slots |
| [threefold.py](checks/threefold.py) | Computes all maximal minors and adjoins the proposed transversal class to the lower lattice | 260 orders including 1 through 256 |
| [Intervals.lean](proofs/Intervals.lean) | Proves both integer boxes have solutions, the exponent change is injective and the required weight gap holds | Assumes the arithmetic hypotheses of the lemmas |

In the elimination routine a pivot is chosen with minimal valuation in the entire remaining matrix. Subtracting an integral multiple over the localization clears its column. The row divided by its pivot is integral there, so clearing the other entries in that row by column operations would leave the other rows unchanged. This permits keeping the row generators in the original coordinates when taking products. A factor divisible by the tested prime is discarded only in the explicitly saturated input planes.
