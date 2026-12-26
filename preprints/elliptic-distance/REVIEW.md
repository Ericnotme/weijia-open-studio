# Review guide for Note XI

The manuscript gives proposed proofs. This guide separates questions about those proofs from checks of the formulas. A useful first pass is the six-label case on pages 13–20, which does not require the ordering hypothesis.

## Mathematical checks

| Pages | Claim | What could go wrong |
| --- | --- | --- |
| 3–6 | Integral Künneth and isogeny-class reduction | Check the direction of the graph correspondence, the CM lattice at split primes and the saturation of each integral invariant lattice. |
| 6–9 | Primitive determinant and descent | The degree uses all maximal minors of the pullback, including ones using both inputs of a slot. Check the negative-cycle argument and that the parameters are separated before coefficient extraction. |
| 9–10 | Ordered basis | Inherited orders must still satisfy (1). Equal depths can give ties. Check the binary word decoding and its ordered rooted tree count against Rudd's depth-gap theorem. |
| 10–13 | Distance formula | The evaluation must kill arbitrary lower products modulo the claimed power, including classes larger than the span of brackets over the integers. Check the bound on the scalar in a balanced block and every red node in (7). |
| 13–15 | Six labels and all lower products | Check that the scalar kills the first four basis vectors. Prove the fifth value using two Vandermonde determinants. Inspect the example with measured exponent s and predicted distance zero. |
| 15–20 | Six labels and divisor products | The order of the five noncrossing rows must follow the tree. Check the unit pivot, the change of root for the pair column, the four size-four cases and the exponents 5, 6 and 7 in the last determinant. |
| 20–21 | Two octets | Check the level groups and the base cases of Rudd's two examples. This recovers existing indices. |
| 22–24 | Geometric image | Verify the gcd of maximal minors, including the common multiple of the derivatives, and trace the linear term before identifying the quotient by constants. A direct summand is all that is concluded at equal degrees. |

## Reproducible comparisons

* [lattices.py](checks/lattices.py) saturates the rational matching span on each proper subset and then takes all complementary products. In the final Smith calculation only units at the chosen prime are removed. Dividing out a power of the prime there would erase the index. The test uses 906 ordered instances on 4, 6, 8 and 10 labels.
* [partitions.py](checks/partitions.py) enumerates 82,499 words in total through 22 labels, checks 1,344 interpolation lists and tests 260,736 balanced subblocks.
* [six.py](checks/six.py) reconstructs the tree from brackets on actual lattice bases. It compares the two formulas with tensor calculations on 1,200 inputs, using all fifteen normalized matchings for the divisor lattice. It includes 20 additional examples from §7.1, an order regression at two and the eight-label failure in §8.5. In the regression the five matchings in the unadapted order give (0,0,1,3,3), whereas the tree order and the full set give (0,0,1,2,2).
* [minors.py](checks/minors.py) reads the small determinant table in the TeX source, expands the 24 polynomial identities and checks coverage of the 112 labelled cases by symmetry. It also verifies the 300 full determinant identities with integer coefficients.
* [octets.py](checks/octets.py) reads both tables in §9, compares their entries with direct minimization and computes all elementary divisors from the 280 lower-product generators for each of the 20 local examples.
* [images.py](checks/images.py) checks 192 image degrees up to dimension 13, explicitly enumerates 93,124 maximal minors in small cases, makes 152 local comparisons and tests the signed affine identity 240 times. It includes N = 1 as a boundary test.
* [Distances.lean](proofs/Distances.lean) uses Lean 4.20.0 with Init. The eight lemmas concern integer inequalities or cancellations, including the red and blue weights in the interpolation argument. The geometric, representation-theoretic, tree and Smith arguments still need mathematical review.

All programs use deterministic input sequences. Counts are totals of checks performed and need not count inequivalent trees. The computations do not bound the probability of an error. See the [literature comparison](RELATED-WORK.md) before assessing originality.
