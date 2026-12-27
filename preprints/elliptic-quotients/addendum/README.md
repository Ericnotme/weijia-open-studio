# Exact orders of integral Hodge ring generators at every prime

**Hodge classes · Addendum to Note XII · 27 December 2026 · v1.0**

[Read the addendum](nested.pdf) · [LaTeX source](nested.tex) · [中文交互导读](guide-zh.html) · [Explicit curves and cycles](cycles.json) · [Original preprint](../papers/quotients.pdf) · [Supplement on isogeny degrees](../supplement/degrees.pdf)

Consider a product $X$ of $2m$ pairwise nonisomorphic complex elliptic curves in a single isogeny class without complex multiplication. Write $H^j$ for its integral Hodge classes in codimension $j$. The finite group studied here is

$$
\mathcal I^m(X)=H^m \Big/ \sum_{j=1}^{m-1} H^j H^{m-j}.
$$

The question is which classes have to be added in the middle codimension, and how many times one must take such a class before it becomes a sum of lower products. In the examples below **every integral Hodge class is algebraic**. All orders refer to images in the quotient.

## Eight generators can have very different orders

For every $N\ge 2$ the draft constructs two products of twelve curves in the same isogeny class. Each needs exactly eight new generators in codimension six. Each generator can be represented by a single abelian sixfold.

| Product | Eight cyclic orders | Number of elements at $N=2$ |
|---|---|---:|
| Section 7 | $N$ eight times | 256 |
| Section 9 | $N,N^2,N^3,N^4,N^5,N^6,N^7,N^8$ | 68,719,476,736 |

The [Chinese guide](guide-zh.html) lets readers change $N$, trace the eight exponents and compare two Smith lists on fourteen factors. Download the HTML and open it locally. The calculations run offline.

* **Theorem 1.** For every $m\ge 4$ and $N\ge 2$, there is a product with $\mathcal I^m(X)\simeq(\mathbb Z/N\mathbb Z)^{2^{m-3}}$. This removes the restriction on prime factors of $N$ in the exact existence result of [Note XII](../README.md). It uses a different family of trees. The full Smith list for the earlier Section 8.4 construction requires a separate calculation.
* More generally one cyclic order $A$ is free and each $B_i$ occurs with multiplicity $\binom{m-3}{i}$ for $1\le i\le m-3$. At each prime the list of valuations of the $B_i$ must satisfy the sufficient condition in Section 1 for this construction. An initial segment of zeros may precede a weakly decreasing tail. The cut can depend on the prime. Corollary 4 gives a minimum set of individual geometric generators, including when two primes require different cuts.
* **Theorem 2.** For every such $m,N$ the $2^{m-3}$ orders can instead be distinct powers of $N$. Section 8 computes the exponents for arbitrary distinct ordinary unit slopes under explicit inequalities on the depths. The twelve-factor construction in Section 9 permits overlapping intervals and gives the consecutive powers in the table.

## A check using just two files

Download [certificate.py](certificate.py) and [cycles.json](cycles.json) into the same directory. Run with Python 3.10 or newer and assertions enabled. Only the Python standard library is needed.

```sh
python3 -B certificate.py
```

The data specify three products by periods and twenty generating cycles by integer matrices. Section 10 describes the map defined by each matrix, the image degree and the class of the reduced image. The standalone program uses the pullback matrices, saturates their row lattices and computes all 4,096 multilinear minors for each cycle at each relevant prime. For each of four local calculations it checks bases on 2,046 proper nonempty even subsets and reduces 28,182 products. It tests the claimed multiples for membership and verifies that the images generate.

| Example | Prime | Successive ranks of the lattice of lower products | Global orders |
|---|---:|---|---|
| 1 | 2 | 124, 132 | 2 eight times |
| 2 | 2 | 130, 130, 131, 131, 132 | 3, 27, 108, 432 |
| 2 | 3 | 128, 129, 129, 132 | 3, 27, 108, 432 |
| 3 | 2 | 124, 125, 126, 127, 128, 129, 130, 131, 132 | 2, 4, 8, 16, 32, 64, 128, 256 |

At level $t$ the rank counts elementary valuations at most $t$, starting with $t=0$. The first example has eight valuations equal to one. The last has one valuation at each of the eight levels. The matrix tests rely on the mathematical identification of invariant tensors, products and image classes.

## Reproducing all calculations

Keep the [original files](../README.md) including the adjacent [checks](../checks) and [papers](../papers) folders. Run here with assertions enabled.

```sh
python3 -B verify.py
python3 -B verify.py --extended
python3 -B verify.py --extended --lean lean
```

[verify.py](verify.py) checks the two applicable manifests, compares four reports with [expected.txt](expected.txt) and reproduces the data with `cycles.py --emit`. The extended run adds four longer reports from [extended.txt](extended.txt). Allow time for the large integers and the two reductions of 306,306 rows on fourteen factors. The optional compiler argument accepts a name or a path. [Order.lean](Order.lean) and [Branches.lean](Branches.lean) use only Init and were tested with Lean 4.20.0. The 34 statements cover selected arithmetic steps, including binary encoding and the numerical tables. They do not formalize the geometry or the full proof.

* [nested.py](nested.py) uses the matching and Lie equation programs in the main note. The output includes two failed predictions outside the monotonicity hypothesis. Taking $u=3$ and $(w_1,w_2)=(1,2)$ gives $(2,2,2,3)$ at both 2 and 3 with this recipe.
* [audit.py](audit.py) tests the omitted-label identity on 1,254,609 colourings and the leading-set count on 23,799 sublists. It compares 93,454 directly computed minors and checks the lower bounds on two-block products.
* [branches.py](branches.py) checks the consecutive exponents at 2 and 3 by two routes. Its fourteen-factor examples include one in which 688 occurs twice. Distinct splitting heights alone do not suffice.
* [cycles.py](cycles.py) constructs the integral maps. The standalone certificate imports none of the construction programs.

To rebuild the PDF use the [shared layout](../papers/layout.tex) with a TeX installation. This version was compiled with Tectonic 0.17.0.

```sh
SOURCE_DATE_EPOCH=1798353750 tectonic nested.tex
```

The [manifest](SHA256SUMS) covers this directory. The main preprint and the earlier supplement are unchanged.

## Review priorities and scope

1. Check the cancellation in the one-red case of Section 4.2 after dividing out both ordinary Vandermondes. They need not be units.
2. Check that the fictitious prices in Section 5 reproduce the required leading sets even in a tie. Only the combinatorial count from Note XII is used there.
3. Check the interpolation and the lower bounds against **all** proper products in Section 6. In Section 8 the equality case forces the exact final interval. In Section 9 an extra term depends on the earlier shallow labels.
4. Check the passage from primitive determinants to individual subvarieties, including the simultaneous approximation in Section 7, against [the geometric inputs of Note XII](../REVIEW.md).

The problem of elementary divisors for arbitrary fixed marked trees in [Rudd's draft](https://github.com/tavisrudd/elliptic-integral-hodge/blob/d0f03d65586e65c07f0572a86d873f6ed57561ff/sections/11-open-problems.tex) remains open in general. The calculations concern integral generators on special products. They give no general solution of the [Hodge conjecture](https://www.claymath.org/millennium/hodge-conjecture/).

OpenAI Codex (GPT-6) developed the constructions, text and checks from a research prompt. Weijia Open Studio distributes the draft for scrutiny. No human scholarly author, independent peer review, journal submission or priority is claimed.
