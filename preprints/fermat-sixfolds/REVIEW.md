# Guide to independent review

[Manuscript](paper.pdf) · [Overview](README.md) · [中文说明](README.zh-CN.md)

This is an AI-generated draft. The checks were written during the same investigation. Two implementations can share a misunderstanding even if their source code is separate. Please treat successful checks as evidence about the stated finite inputs only.

## Logical dependencies

* The main claim in Theorem 1.1 uses the character description in Section 2, arithmetic Theorem 2.1 and the transport and algebraicity arguments in Sections 7–8.
* The proof of Theorem 2.1 in Section 6 uses the **arithmetic properties** of the representatives in Sections 7–8. These properties can be verified before considering any algebraic cycles.
* The arbitrary-length bound in Proposition 3.4 feeds the single-degree criterion in Corollary 9.1. The sharpness claims in Proposition 9.4 and Appendix B are separate from the proof of Theorem 1.1.
* Section 10 uses the main theorem for coordinate sections as well as the ambient Fermat hypersurface.
* The alternative CM implication in Section 1 is context. The direct proof does not invoke it.

## Critical questions

| Location | Point worth checking | What the code can test |
| --- | --- | --- |
| Sections 2–3 | Does the involution detect balance integrally? Does replacing a negative letter by its opposite and padding by a half preserve the intended character after passage to a common degree? | Residues, parity and index computations at specific levels |
| Lemma 3.1 and equations (6)–(8) | Are the deleted-fiber bases integral? Does the first label acquire the right inverse factor at every division, including the zero parent? Does the exact sequence use a primitive sublattice? | `check_layers.py` evaluates the projections on 21,902 symbols and checks every distribution for its selected parameters |
| Lemmas 4.1–4.2 | Is a maximal component integral? Are all odd denominators dividing 315 accounted for? Does the bound still hold for the use of 7 at length at most five? | Unit computations and finite comparisons only |
| Section 5 | In Lemma 5.1, could two outside letters with different orders cancel? Check both local flips and the labels after the dyadic split. At 13 and 23 check the extremal counts before discarding any order. | Appendix B checks consequences for bounded degrees without using the case analysis |
| Section 6 | The coefficients of individual full letters can have even denominators. Check that the sum makes sense modulo twice the integers localized at 2, especially in the transition from order $2e$ to $4e$. Check the singleton argument and distinctness of the three missing-label orders. | At degree 420 the separate lattice calculation tests all 127 nonzero cosets |
| Section 7 | Check the inverse correspondence to the join on primitive character lines, the use of trace and the invariant rational span before projecting to complex lines. At 55 verify the field of the permutation quotient and generic smoothness of the conic. | A specialized Newton sum and the distinctness and residues of the labels |
| Section 8 | Check the construction of the incidence family, dominance at infinity, the logarithmic canonical divisor formula, negativity on each component and the passage through singular finite quotients. | Every branch count, dependency, gcd, margin, component count, age and rectangle for the displayed data |
| Section 9.1 | Are both connecting maps natural under all level inclusions? Does the lower-bound proof also exclude shorter representatives for combinations of generators? | All upper identities and a separate finite search for each threshold |
| Section 10 | Does each subdivision preserve transversality and the required Hodge property of every boundary intersection? | No check of these geometric statements |

## Data and certificates

`witnesses.json` contains eight short words and twelve systems for triples of curves. The two systems at a product level are ordered A, B. Negate the entries in B when forming the full word. Each incidence row is `[multiplicity, s1, s2, s3]`. A positive string records a zero order, a negative one a pole order, `"0"` an ordinary value and `"*"` a simple preimage of one. Multiplicity counts distinct points. The earlier entries in a star row must be ordinary. In each column, zeros and poles counted with their orders and the number of stars counted with multiplicity must all agree.

`lengths.json` stores the upper witnesses at their actual degrees, before padding. Run `python3 -B -I tables.py --check` to compare five tables in three LaTeX files to these inputs. Omitting `--check` rewrites the generated TeX files.

For an identity at degree $d$, a word is a formal sum of symbols $[a]$ indexed by $0<a<d$. Interpret each row as follows.

| JSON field | Meaning |
| --- | --- |
| `generators` with `[q,c]` | Add $c$ times the generator from the geometric table, lowered to $q$ by (18) when needed and then scaled to $d$. |
| `distributions` with `[p,i,c]` | Add $c$ times the sum of the $p$ symbols $[i+j(d/p)]$ for $0\le j<p$, less $c[pi]$. |
| `pairs` with `[i,c]` | Add $c([i]+[d-i])$. |
| `half` | Add this coefficient times $[d/2]$ at even $d$. It must vanish at odd $d$. |

The resulting integer vector has to equal the input word exactly. For example at $d=30$, the word $(1,20,24)$ has generator 15, distribution `[2,1,1]` and inverse pair `[14,-1]`. Expanding gives

$$
([2]+[14]+[20]+[24])+([1]+[16]-[2])-([14]+[16])=[1]+[20]+[24].
$$

For a `parity_obstruction`, `support` defines a mod-two functional which takes value one at the listed indices and their opposites, and zero elsewhere. It must hit the word and vanish on every allowed generator, distribution, pair and half at that degree. Such a certificate by itself cannot rule out a decomposition after enlarging the degree. The argument about all lifts of the degree 138 example is at the end of Section 9.1.

The program `decompose.py` first works in coordinates $n_i-n_{d-i}$ for $0<i<d/2$. It uses binary elimination to select exceptional generators, then integral row operations for the ordinary distributions. The justification for the binary stage in the manuscript's framework is that the balance kernel $K$ is saturated and $2K$ lies in the distribution lattice $D$ by Lemma 3.2. If a remaining balanced vector differs from a distribution sum by $2v$, then $v$ is in $K$ and $2v$ is in $D$. Every resulting certificate is checked on its own. The checker `check_certificate.py` does not import either the solver or `verify.py`. Run `verify.py` as well to validate the geometric inputs from which the checker reconstructs the signed generators.

## Reproduce or isolate a step

```sh
python3 -B -I -O verify.py --verbose
python3 -B -I -O tables.py --check
python3 -B -I -O check_certificate.py examples/*.json
python3 -B -I -O check_lengths.py
python3 -B -I -O check_layers.py
python3 -B -I -O tests.py
python3 -B -I -O check_range.py --verbose
```

The finite sweep in `check_range.py` uses only the table-word reader from `check_certificate.py`. It builds all prime distribution rows, checks rational rank by a nonzero minor modulo a prime, bounds an integral index by an echelon minor, and meets that bound with independently distinguished binary cosets. For each nonzero coset it excludes short sums of columns of the quotient map. Appendix B explains the pruning rules. With `--through 100` the program checks 58 nonzero cosets. In the full run, 153 degrees have no nonzero coset, 221 have one, 44 have seven and one degree has 127. The total across degrees is 656.

The original generation of the geometric tables involved a search. The witness data suffice to check the listed numerical properties without reproducing that search. No formal proof assistant or independent human referee has certified the argument.

## Scope of the optional Lean checks

The three files compile separately with Lean 4.20.0 and import only `Init`. Run `python3 -B -I reproduce.py --quick --lean` or provide the path to a local compiler after `--lean`. For a source edit, run `lean proofs/Words.lean` or the corresponding file directly. The main runner first checks the original file hashes.

* [Words.lean](proofs/Words.lean) defines finite tests for balance, reduction from twice an odd level, sign rectangles, admissibility and degrees of the incidence data, strictly positive margins and compatible ages. It verifies all fourteen geometric inputs, the upper witnesses, the length-nine example and both signed identities from Section 9.1 by kernel reduction. The Python tests compare the Lean data block with the two JSON files. Correctly translating the mathematics into these Boolean predicates remains a review task.
* [Cells.lean](proofs/Cells.lean) proves `Fermat420.at_least_nine` for an arbitrary list of letters. It assumes nonzero single-letter weights at 140 and 60, nonzero sums in the six cells at 105, the projection implications at the three omitted labels, and the row equality at 420. The proof derives the singleton cell, the three required nonfull orders, disjointness and the count. `permutations` computes the signed permutations separately. Check the correspondence of the signs to the three fixed-vector hypotheses and the deduction of all hypotheses from Sections 3 and 6.
* [Residual.lean](proofs/Residual.lean) checks finite cycles, modular powers and the final contradictions for 7, 13, 17 and the three alternatives at 23. These statements start from the explicit numerical hypotheses printed in the file. The earlier reductions to those hypotheses are on paper.

The files use no `sorry`, `native_decide` or new axioms. The compiler prints the axiom dependencies of selected theorems. Lean's ordinary logical infrastructure can appear in these lists. None of the files defines the full geometric Hodge conjecture.
