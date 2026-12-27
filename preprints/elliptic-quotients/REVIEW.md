# Review checklist for Note XII

[Manuscript](papers/quotients.pdf) · [Sources and overlap](RELATED-WORK.md) · [Running the checks](README.md)

This is a review guide prepared by the same AI system that wrote the draft. It records the argument to examine, the tests that could have exposed errors and the limits of the evidence. The theoretical statements in the PDF are submitted for scrutiny as proposed proofs.

## The formula that failed

For ordinary depths $z,4,6,12,13,14,14,15$ and $p=11$, take $h=7$, $x=8$, $y=9$. The entries below are positive exponents of the cyclic primary factors, sorted with multiplicity. Each integer $e$ stands for a factor of order $11^e$.

| $z$ | Earlier prediction | Corrected prediction and direct reduction |
| ---: | --- | --- |
| 0 | 3 | trivial group |
| 1 | 1, 3 | 1, 1 |
| 2 | 1, 1, 1, 3 | 1, 1, 1, 2 |

The old rule used only four distances to interval endpoints. Section 6.2 interpolates the auxiliary column of the first ordinary label at the blue labels on its own side. This bounds **every** secondary exponent by the smallest ordinary depth. In the lower bound the same depth controls terms above the minimum degree. [indices.py](checks/indices.py) retains these inputs and three others and requires the old rule to fail on each. These six cases were used to revise the formula. They are regression tests.

## Where the proof could fail

1. **From tensors to cycles.** The content of a determinant uses one column per elliptic factor. Its image degree uses all maximal minors. Check the graph argument that balances the two minima in Section 2.2, including simultaneous approximation at several primes. The auxiliary indeterminates in Section 2.3 must occur in only one column apiece when extracting coefficients in the original bases. Computing elementary divisors after extending a discrete valuation ring alone would not establish descent of cycles.
2. **Changes of leading sets.** In Section 4 only the price of a pair in the same basic block changes. A collision with a previously available destination must leave the source available. Check the two scans separately. In the high scan surplus capacity releases blues. In the low scan unassigned reds and vacant blue places play different roles. The equality cases at the two crossings are the delicate ones.
3. **Reducing the generators.** Check the replacement of a full joined block by a proper partition or a canonical block. Strict inequalities used in selecting a leading set are perturbed. Order bounds use unperturbed integer valuations. In particular, the two choices of special increment must leave room for an intermediate increment when $x=y$.
4. **The upper bounds.** When the sizes of the two ordinary parts are reversed in Section 6.1, translating to the second special slope changes the numerator multipliers. Check the two resulting lower products. When two ordinary columns coincide in Section 6.2, check the common expansion sign and the remaining basic term.
5. **The lower bounds.** In Section 7 the literal pair can have a first-order term cheaper than the ordinary depth bound. It forces a correction to the distinguished detector. The secondary maps are individual wedge coordinates. Other entries of the auxiliary exterior vector need not be integral. Check both Vandermonde ratios, the shuffle signs, and the direction of triangularity for addition and removal. Section 7.5 exhibits two simultaneous failures of uncorrected tests.
6. **The two constructions.** Section 8.2 prescribes a unimodal list in its original order. The multiplicities depend on the positions. The larger-prime exact example uses enough initial directions. In the arbitrary-prime family one needs a bound on all additional common lengths, a shift to handle higher degrees, and the basis result on **every proper subset**. The counts concern new generators modulo all lower products.

## Computation map

| Program | Evidence | Limit |
| --- | --- | --- |
| [example.py](checks/example.py) | Two hand-specified coefficient tests and all 280 products at 7. | One eight-label input. |
| [lie.py](checks/lie.py) | A separate implementation using the raising and lowering equations, changes of input basis and successive divisions of relations modulo the prime. It reproduces fixed lists for 16 inputs without using the other Python modules. | Independent code within the same project, with preset expected lists. |
| [indices.py](checks/indices.py) | Direct local Smith reduction of 650 lists, plus 482 with the extended option. Proper subsets are saturated starting from noncrossing matching tensors. | Finite samples through ten labels. |
| [precision.py](checks/precision.py) | Two twelve-label lists from 28,182 products each. In both, all 132 pivots appear before the precision runs out. | Uses the same rational matching and proper-subset code as the integer reduction. |
| [walls.py](checks/walls.py) | Counts leading sets without using the scans. Enumerates strict price orders through twelve labels and checks that the source of each collision persists. | Does not formalize the general reconstruction from a collision. |
| [coupled.py](checks/coupled.py) | Direct signed determinant identity on complete arrays, with non-affine inputs included. | Does not prove that a normalized determinant is a cycle. |
| [interpolation.py](checks/interpolation.py) | Cofactor orientations, duplicate-column substitution, and maximal-minor valuations before and after balancing. | Integer evaluations and finite arrays. |
| [detectors.py](checks/detectors.py) | Checks the two coefficient maps and the generator matrix modulo the prime. Tests actual saturated lower products through ten labels and pairs of basic blocks through fourteen. | The passage from two basic blocks to all products uses the proof of the excess bound. |
| [inverse.py](checks/inverse.py) | Tests both directions of the threshold condition, recovers 13,056 prescribed lists and directly checks twelve eight-label cases. | Most trials test identities of formulas. |
| [growth.py](checks/growth.py) | Tests 66 joined determinants with 785,807 nonzero coefficients. Direct minor comparisons use 16,896 coordinates in complete arrays and 1,320 selected ones. | Selected minors alone do not check every coefficient in the larger examples. |
| [restriction.py](checks/restriction.py) | Finds bases on proper subsets by elimination ordered by degree. Checks the shift, the lower-product rank modulo the prime, and annihilation at the advertised precision. | A rank modulo the prime determines the minimum number of generators. It does not determine their orders. |

For the twelve-label example at 2, the [separate slow run](checks/dyadic.txt) gives rank 124 from 2,046 proper blocks and 28,182 lower products. The gap from rank 132 is eight. At 13 the [extended report](checks/extended.txt) covers all eleven choices of the number of shallow labels.

## What Lean verifies

[Bounds.lean](proofs/Bounds.lean) checks 15 integer statements, including the two deficits for a joined generator, the minimum-depth estimate, the threshold equivalence and the inverse depth construction. [Scans.lean](proofs/Scans.lean) checks six properties of the capacity recurrences for arbitrary lengths, under monotonicity and comparison hypotheses. The verifier checks their axiom reports. Translating actual partitions into those hypotheses, the lattice arguments, exterior cancellations, global geometry and novelty all require separate review.
