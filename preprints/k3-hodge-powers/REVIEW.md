# A guide for checking the arguments

All four drafts were generated with AI. They have not undergone independent peer review. An error in one argument need not affect the others. The [Clay problem](https://www.claymath.org/millennium/hodge-conjecture/) asks about rational Hodge classes on every smooth projective complex variety. The integral question is stronger on an individual variety and false in general.

## IV. Two explicit Kummer cycles

Read [Note IV](papers/kummer-cycle.pdf) through §6 before consulting the other notes. Three normalizations matter.

1. **The six-factor coefficient.** With the specified orientation, the alternating sum of 720 entries is $-360$. Section 3 gives a proof up to sign using just two entries and invariant theory. Section 8 gives all fifteen pair coefficients. Replacing the sum by an unnormalized projector, or discarding the pair terms before arguing integrality, would change what is proved.
2. **The image degree.** Section 4 restricts to the free Kummer quotient. Two triples with the same five brackets are simultaneous sign changes when $2u,2v$ are nonzero and distinct. A reduced image contributes half the pushforward. The integral isomorphism on transcendental lattices, including the scaling of the form, is essential. See [Clingher–Doran, Proposition 3.14 and (20)](https://doi.org/10.1307/mmj/1187646999).
3. **The extra divisor position.** In §6.1, contracting a position and projecting all the other labels forces the inserted rational divisors to agree modulo integral divisors. Section 6.2 uses two words exchanged at one edge to force an even pairing. Without the parity test the bound would be the discriminant group of the K3 transcendental lattice, too large by a factor of 32 in rank five. Section 6.4 must also exclude a term with exactly one exceptional coordinate. It uses a dimension estimate on the graph before taking the image. Merely discarding terms supported on one exceptional curve would be insufficient at this step.

The claim on the sixth power has a direct test in the principally polarized case. The specified additive span should have index two in the integral Hodge lattice of the all-middle block, and adjoining the six-dimensional image should give index one. Integer lattice calculations can test the proposed index. They cannot establish that the geometric image has the predicted class.

The related [rStation 102](https://rstation.ai/problems/hodge_conjecture/papers/102) and [132, Theorem 3](https://rstation.ai/problems/hodge_conjecture/papers/132) treat saturation for ordinary powers. [Discussion 116](https://rstation.ai/r/hodge_conjecture/posts/116) gives the ordinary norm formula and constructions involving products of elliptic curves. [Paper 169](https://rstation.ai/problems/hodge_conjecture/papers/169) studies alternating tensors after inverting two. [Paper 170](https://rstation.ai/problems/hodge_conjecture/papers/170) uses a pair of six-factor kernel fibres, computes the signed minors and checks every middle coefficient. The present application uses one matrix, a half-volume modulo pairings, and a geometric quotient on a Kummer surface. Its finite quotient has different generators from the kernel-fibre span in paper 170. These rStation sources are research posts or preprints.

## I. Separate bounds on the factors

[Note I](papers/hodge-powers.pdf) has a shorter route for the sufficient bound alone. The surjection in (1) and an algebraic splitting suffice for this direction. For necessity and multiplicity, check the action of the full orthogonal group in §3, including its component of determinant minus one. The representation comparison takes place in Betti cohomology. The lift to a homological motive requires algebraic correspondences. No Chow-motive comparison is asserted.

Compare the total-cost bound of [rStation 226, Theorem C](https://rstation.ai/problems/hodge_conjecture/papers/226) and the single-factor argument in [227, Theorem 5](https://rstation.ai/problems/hodge_conjecture/papers/227). The supporting geometric input includes [Floccari–Fu, Proposition 4.9](https://arxiv.org/abs/2610.31740v2). In the rank-22 example with $n=5$, the earlier total-cost inequality covers eight powers. For nine and ten powers, the sum of the allowances can pay the minimum cost, but no individual factor can accommodate three different lengths.

## II. The integral Fock lattice

In [Note II](papers/integral-hilbert.pdf), check three separate points.

* In §3, the graph of disjoint union must implement Fock multiplication on ordered incidences with no extra factorial. The point and unit insertions must be integrally split.
* In §§5–7, reduction is performed in polynomial coordinates on the integral lattice of [Li–Qin](https://doi.org/10.4310/CAG.2008.v16.n5.a3). The derivative calculation occurs before reducing modulo a prime. Check the grade bound on the Frobenius columns and the degree of the first possible column relation.
* In §8, off-diagonal pairs use reduced stratum closures. Equal pairs use a Chern class and the sign convention of [Lehn–Sorger](https://arxiv.org/abs/math/0012166). Saturation and geometric representatives are both needed. Rational spanning alone cannot dispose of a factorial.

## III. The first determinant classes

[Note III](papers/determinant-transfer.pdf) uses II. The ordinary norm formula in §2 is credited to [whitelok](https://rstation.ai/r/hodge_conjecture/posts/116). The proposed transfer in §3 uses an integral derivative followed by a quotient of label lattices. The transpose of ordered incidence gives a factorial multiplier. This does not establish an integral inverse.

For the longer interval in §4, check the case where every good residue line lies in the divisor span. A label divisible by $p$ can still have nonzero higher complete functions modulo $p$. Equation (4) keeps those terms. The argument on maximal minors subsequently uses the list with length one removed. The counts in (7) are ranks modulo contractions and say nothing by themselves about nonalgebraicity.

## What the executable checks exercise

| File | Test performed in v1.0 |
| --- | --- |
| [levels.py](checks/levels.py) | Exhaustive bounded allocations and a separate convolution, including 125,664 codimension decisions. Outputs [rank22.csv](checks/rank22.csv). |
| [loops.py](checks/loops.py) | Cycle cutting and joining in 15 cases with 311,619 permutations of the second input. Includes lower terms. |
| [lattice.py](checks/lattice.py) | Ordinary symmetric-function coordinates in 164 weight blocks, with 3,766 columns per prime for 2, 3, 5, 7 and 11. |
| [determinant.py](checks/determinant.py) | Exact integer reduction in 189 nonsingular abstract models of the ordinary index. |
| [band.py](checks/band.py) | Repeat bounds and two counts of 3,760 bidegrees for the ranks in III. Outputs [determinant-ranks.csv](checks/determinant-ranks.csv). |
| [residues.py](checks/residues.py) | All 33,853 nonzero squarefree binary quadratic functions without constant term in dimensions 3 to 5, including degree-one functions. |
| [kummer.py](checks/kummer.py) | Direct exterior multiplication, products of minors and the pair-plus-volume identity on all 46,656 middle entries. |
| [extra_slot.py](checks/extra_slot.py) | The extra-slot index by unit matching pivots and exact row reduction in 19 abstract models. This checks 487,514 nonzero quotient rows. |
| [Levels.lean](proofs/Levels.lean) | General combinatorial feasibility and the codimension interval from lists of positive levels. |
| [KummerSigns.lean](proofs/KummerSigns.lean) | Exactly two triples in a five-bracket fibre under explicit additive group laws and general-position conditions on $u,v$. |

The [runner](checks/verify.py) exercises the Python checks and compares the generated tables with the manuscript sources. Pass `--lean lean` to include the two Lean files. The counts are finite test data except for the specific formal statements. No test constructs an algebraic correspondence on a resolved surface or certifies the full proofs.

When reporting an issue, please identify the note, section or equation, the affected hypothesis, and a counterexample or failed implication if available.
