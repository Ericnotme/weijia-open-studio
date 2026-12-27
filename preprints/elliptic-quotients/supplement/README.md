# Equal multisets of isogeny degrees and different integral Hodge ring generators

**Hodge classes · Supplement to Note XII · 27 December 2026 · v1.0**

[Read the supplement](degrees.pdf) · [TeX source](degrees.tex) · [中文交互演示](guide-zh.html) · [Original preprint](../papers/quotients.pdf) · [Recorded checks](expected.txt)

For eight complex elliptic curves in a non-CM isogeny class, write down the 28 least isogeny degrees between pairs of factors, with multiplicity. Does that list determine the quotient of integral codimension-four Hodge classes by products of classes of smaller positive codimensions?

**The answer in the draft is no.** One can even match the degree from a fixed reference curve to each factor, and for each of the 28 pairs preserve the product of these two reference degrees along with the pair's own least degree.

## A comparison that works at all primes

For any positive integers $A,B,C$ with $\gcd(B,C)=1$, the two quotient groups in Theorem 1 are

$$
(\mathbb Z/A)\oplus(\mathbb Z/B)\qquad\text{and}\qquad
(\mathbb Z/A)\oplus(\mathbb Z/C).
$$

* With $A=C=1$ the first group is cyclic of any prescribed order $B$ and the second is zero.
* With $A=B=N\ge 2$ and $C=1$ the first needs two generators and the second needs only one.
* With $(A,B,C)=(2,4,9)$ the groups have orders 8 and 18. The first needs two generators. The second is cyclic. Download the [standalone Chinese guide](guide-zh.html) and open it in a local browser to trace each of the 28 pairs at 2 and at 3.

The matching acts on the **pairs**. For instance the left-hand pairs $03$ and $04$ meet, while the right-hand pairs $12$ and $06$ are disjoint. These examples change the labelled distance matrix. The question about elementary divisors for a fixed marked tree in [Rudd's research draft](https://github.com/tavisrudd/elliptic-integral-hodge/blob/d0f03d65586e65c07f0572a86d873f6ed57561ff/sections/11-open-problems.tex) remains open in general.

## Checking the argument

The proof uses the integral reduction and the geometric normalization of [Note XII, Section 2](../papers/quotients.pdf). Its trees have several overlapping paths. It does not invoke the one-pair Smith formula for them.

1. Check the common permutation of pairs, including primes at which the two trees are reversed.
2. Check the valuation gaps of Section 3.2. The exceptional ties matter even when $a=0$ or $b=0$. On each six-element subset the four-element subsets supply three distinct linear coordinates.
3. Confirm that every ordinary coordinate in Section 3.4 can be isolated with a product, then separate the exceptional coordinates. The reduced image has fourteen nonzero summands, so no elementary divisor can be hidden by the precision cutoff.
4. For tree Q check the cancellation at coordinate $16$ and the two choices of the auxiliary column at label 2. This supplies a single primitive determinant for the second summand.

Run from this directory with Python 3.10 or newer and assertions enabled. The Python programs use only the standard library. Keep the original [checks](../checks) directory next to this directory for the matrix tests.

```sh
python3 -B degrees.py
python3 -B audit.py
python3 -B audit.py --extended
lean Tables.lean
```

[degrees.py](degrees.py) scans both finite tables and all 378 proper even partitions on each tree. [Tables.lean](Tables.lean) checks eight arithmetic statements with Lean 4.20.0, importing only Init. It verifies the proposed tables directly from the two trees, with kernel reduction of the finite tests. [audit.py](audit.py) uses [exact Smith elimination](../checks/lattice.py) and [a separate Lie equation calculation](../checks/lie.py) with changed input bases and shuffled labels. The extended run checks 60 lists using 16,800 product rows. It also checks 90 generator determinants, with all maximal minors compared in twelve balancing tests. The [transcript](expected.txt) combines the table run, the extended matrix run and the Lean axiom reports.

To rebuild the PDF with the same [layout](../papers/layout.tex) as the main preprint, use a TeX installation with the packages listed there. The released PDF uses Tectonic 0.17.0 with `SOURCE_DATE_EPOCH=1798350000`. The separate [manifest](SHA256SUMS) covers this directory. The original 28 files of Note XII have been left unchanged.

## Scope

OpenAI Codex (GPT-6) developed the construction, text and checks from a research prompt. Weijia Open Studio distributes the draft for scrutiny. No human scholarly author, independent peer review, journal submission or priority is claimed. The finite checks do not establish the geometric interpretation or novelty. This concerns integral generators on special products and gives no general solution of the Hodge conjecture.
