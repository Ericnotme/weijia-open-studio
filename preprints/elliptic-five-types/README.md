# Integral Hodge rings of products of elliptic curves with five local lattice types

[Read Note X (PDF)](papers/five-types.pdf) · [LaTeX source](papers/five-types.tex) · [Review guide](REVIEW.md) · [中文交互导读](guide-zh.html) · [Checksums](SHA256SUMS)

**AI-generated mathematical preprint · Version 1.0 · 21 December 2026**

Weijia Open Studio publishes this draft for scrutiny. The arguments have not received independent peer review. No priority, journal acceptance or solution to the general Hodge conjecture is claimed. The rational Hodge conjecture for products of elliptic curves is classical.

## What is proposed

Fix any product of complex elliptic curves. At each prime, identify the first cohomology lattices within each non-CM isogeny class in one rational plane using isogenies. Assume that they occupy at most five vertices up to homothety. The vertices can depend on the prime, may be internal to a tree, and may be repeated arbitrarily. There is no bound on the number of CM factors.

* **Theorem 1** proposes integral algebraicity in every codimension, with the Hodge ring generated in codimensions at most three. In particular it covers arbitrary mixed powers of any five complex elliptic curves.
* **Theorems 2 and 13** describe when codimension three is necessary. They give the exponent of the additive quotient by the subring generated in codimensions one and two, and all local elementary divisors in each Künneth summand.
* **Corollary 3 and §10.1** give six mutually isogenous curves for each positive integer N. The proposed quotient in codimension three is cyclic of order N. A single explicit three-dimensional abelian subvariety supplies a generator.

For N = 2 take two copies of an elliptic curve without CM and four order-16 cyclic quotients with slopes 0, 4, 2 and 6 as specified on pages 18–19. For N = 4, take twice as many copies of each of the six factors from the corresponding order-128 construction. On the twelve labelled slots the predicted quotient is (ℤ/4ℤ)⁴ ⊕ ℤ/16ℤ. The integer calculation of the 132 elementary divisors is included.

## Relation to other work

The [discussion and proof supplement by whitelok](https://rstation.ai/r/hodge_conjecture/posts/117) treat four types, the five-ray configuration with arbitrary depths and repetitions, and further families. The present question allows an arbitrary tree on the five marked vertices. The paper identifies the prior six-slot, interval and labelled-slot constructions. Its quantitative step uses a simultaneous change of the input lattices. [Note IX](https://github.com/Ericnotme/weijia-open-studio/blob/d8fbfbe0045dc2fa789a19f3585e0f660d0c9f45/preprints/hodge-powers-ii/papers/eight-curves.pdf) instead bounds the number of slots. Neither scope implies the other.

## Reproduce the checks

Download this directory and keep its structure. Run from its root with Python 3.10 or newer and the standard library. No downloads or package installation are performed.

```sh
python3 -B checks/verify.py
```

To include the partial Lean proofs, use an installed Lean 4.20.0 executable.

```sh
python3 -B checks/verify.py --lean /path/to/lean
```

The [expected Python output](checks/expected.txt) omits the manifest, compiler and summary lines. Wall time varies, especially for the twelve-slot matrix. The Lean file uses only Init. It covers the feasibility inequalities, the change of exponents and the final weight gap. Neither these lemmas nor finite matrix tests verify all the geometric and representation-theoretic steps.

To rebuild the paper, compile [five-types.tex](papers/five-types.tex) in the [papers](papers/layout.tex) directory with Tectonic or run pdfLaTeX twice there. To use the Chinese calculator, save [guide-zh.html](guide-zh.html) and open it in a browser. It works offline.

## Review requests

Please identify the page, lemma or displayed formula when reporting a gap. A worked counterexample with the prime, input lattices and multiplicities would be particularly helpful. The [review guide](REVIEW.md) lists the steps of greatest interest.

本稿研究五种局部格及其任意重复的特殊情形。第 19 页有具体构造，第 20 页列明测试范围。演示可离线使用。完整证明尚待独立复核。
