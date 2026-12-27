# Exponential growth of integral Hodge ring generators on products of elliptic curves

**Hodge classes · Note XII · 27 December 2026 · v1.0**

[Read the preprint](papers/quotients.pdf) · [LaTeX source](papers/quotients.tex) · [中文互动导读](guide-zh.html) · [Review checklist](REVIEW.md) · [Related work](RELATED-WORK.md)

This AI-generated preprint is open for scrutiny. There is no named human scholarly author, independent peer review, journal submission or claim of priority. The general Hodge conjecture is outside the results of this note.

## What is being counted?

Take a product $X$ of $2m$ mutually isogenous complex elliptic curves without complex multiplication. Write $H^j$ here for the group of **integral Hodge classes of codimension** $j$. Consider

$$
\mathcal I^m(X)=H^m\Big/\sum_{q=1}^{m-1} H^q H^{m-q}.
$$

This is a finite group. It measures how many new generators are needed in codimension $m$, even when every integral Hodge class is algebraic. The denominator includes **all** lower positive codimensions. Restricting to products of divisors can give a different index.

## Claims in the manuscript

* **Growth on a single product.** For each $m\ge 4$ and $N\ge 2$, Theorem 1 constructs $2m$ pairwise nonisomorphic curves in one non-CM isogeny class. Their product has all integral Hodge classes generated additively by classes of abelian subvarieties. In codimension $m$ the minimum number of generators of the group above is $D=2^{m-3}$. The group surjects onto $(\mathbb Z/N\mathbb Z)^D$. Individual abelian $m$-folds give the generators.
* **Exact groups.** If every prime factor of $N$ is at least $2m-2$, the group can be made isomorphic to $(\mathbb Z/N\mathbb Z)^D$. For example twelve curves give $(\mathbb Z/11\mathbb Z)^8$. The arbitrary-prime construction proves a quotient of the specified form and the exact minimum number of generators. Its full Smith list is left open.
* **A local formula.** Suppose the paths from a root to the marked rank-two lattices share no edges in pairs except possibly for one distinguished pair. Theorem 2 computes every elementary divisor relative to lower products. The formula permits repeated marks at the root, zero depths, ties and a path ending on the other path.
* **Converse.** Section 8.2 characterizes the possible groups in this tree family. At a sufficiently large prime there is a free choice of one exponent. The other exponents, before sorting and expanding their binomial multiplicities, are exactly the weakly unimodal lists. The construction accepts zeros. The restriction to these trees matters.

## A first check

In Section 7.5, for eight labels at 7 the two raw coefficient tests both fail on the product of the distinguished pair with the ordinary six-label determinant. Two corrected forms vanish on all 280 products from the complementary saturated bases. Direct Smith reduction gives the positive exponents $(2,4)$.

```sh
python3 -B checks/example.py
```

A standalone cross-check starts with the weight-zero and Lie algebra equations. It imports no other file from this package. It obtains the rational invariant tensors by solving linear equations, transports them to the actual lattices, and computes successive ranks by dividing relations modulo the prime. Run it separately for 16 examples through ten labels, including the three boundary examples below.

```sh
python3 -B checks/lie.py
```

To see why the smallest depth matters, vary the smallest ordinary depth in the ten-label example of Section 1. An earlier prediction was wrong on six saved inputs. The corrected formula includes the smallest ordinary depth as a bound on **each** secondary exponent. The regression cases remain in [indices.py](checks/indices.py).

## Reproduction

Run in this directory with Python 3.10 or newer and its standard library. Do not disable assertions. The longer run adds 482 Smith computations and all eleven choices of the cut on twelve labels. Individual programs are deterministic and can also be run separately.

```sh
python3 -B checks/verify.py
python3 -B checks/verify.py --extended
python3 -B checks/verify.py --extended --lean lean
python3 -B checks/restriction.py --dyadic
```

The last command is a separate slow check with twelve labels at 2. It works with very large integers. See the [dyadic report](checks/dyadic.txt). Add `--dyadic` to the verifier to include the same calculation in the transcript comparison.

The optional Lean check uses Lean 4.20.0 and imports only Init. Give a local compiler name or path. The verifier checks [SHA256SUMS](SHA256SUMS), compares the output with the [standard](checks/expected.txt) and [additional](checks/extended.txt) reports, and, if requested, checks the lists of Lean declarations and their axiom reports. It never installs packages. The full run can take many minutes. Neither component certifies the entire mathematical argument.

For the PDF, run the following with a local TeX installation that includes the packages in [layout.tex](papers/layout.tex).

```sh
cd papers
tectonic quotients.tex
```

The [Chinese guide](guide-zh.html) is a self-contained web page. Download the HTML and open it locally. The calculator evaluates the formulas and labels the presets for which an independent matrix calculation is supplied. No network is needed for the calculations.

## Scope and provenance

OpenAI Codex (GPT-6) developed the arguments, generated the draft and wrote the checks in response to a research prompt. Weijia Open Studio distributes the files for review. The checks use several computational routes within the same project. They do not constitute an independent human assessment. See [REVIEW.md](REVIEW.md) for the points most in need of review, and [RELATED-WORK.md](RELATED-WORK.md) for overlap with other manuscripts and Note XI.
