# A distance formula for indecomposable integral Hodge classes on products of elliptic curves

[Note XI · PDF](papers/generators.pdf) · [LaTeX](papers/generators.tex) · [Review guide](REVIEW.md) · [Related work](RELATED-WORK.md) · [中文交互导读](guide-zh.html) · [Checksums](SHA256SUMS)

**AI-generated research preprint · Version 1.0 · 26 December 2026**

Weijia Open Studio is making this manuscript available for scrutiny. There is no named human scholarly author. No priority, peer review or journal acceptance is claimed. The rational Hodge conjecture is classical for these products. **The general Hodge conjecture remains outside the scope of this paper.**

## Two questions on the same six labels

For six mutually isogenous complex elliptic curves without complex multiplication, take the multilinear part of the integral Hodge classes of codimension three. It has rank five. At each prime the marked first cohomology lattices give a tree. Repetitions and internal marks are allowed.

* **Theorem 12** proposes the order of the cyclic quotient by all products of lower positive codimensions. Select a largest-perimeter triple, then compare the whole block with 15 balanced partitions.
* **Theorem 13** proposes all five elementary divisors relative to products of divisors alone. Its formulas use pendant and internal edge lengths. Section 8.5 explains how these two calculations apply in codimension three on arbitrary products of elliptic curves.

These statements address the six-label case of the problem on elementary divisors posed in [Tavis Rudd's manuscript](https://github.com/tavisrudd/elliptic-integral-hodge/blob/d0f03d65586e65c07f0572a86d873f6ed57561ff/sections/11-open-problems.tex). The six-label basis used in the proof draws on [whitelok's earlier work](https://rstation.ai/r/hodge_conjecture/posts/117). The algebraicity of integral Hodge classes in codimension three was already known from prior manuscripts.

## Arbitrary codimension

**Theorem 2** assumes the local ordering inequality (1). For each block of 2m labels, the proposed quotient by lower products is cyclic locally, with exponent the least distance from the first m−1 marks to the hull of the remaining m+1. Under the hypothesis at every prime, the paper gives generation by classes of abelian subvarieties in all degrees.

**Theorem 1** constructs an example for each m ≥ 2 and N ≥ 2 with the entire indecomposable quotient in codimension m isomorphic to ℤ/Nℤ. It gives one explicit abelian subvariety representing a generator. For m = 5 and N = 2 there are ten isogenous curves, and the multilinear lattice of rank 42 has a sublattice of lower products of index two. Corollary 15 treats finite abelian groups using separate isogeny classes. For a variant with equal isogeny degrees, Theorem 16 gives a cyclic direct summand.

**Limitations.** Section 7.1 shows that ignoring the ordering hypothesis in Theorem 2 can underestimate the exponent by an arbitrarily large amount. Section 8.5 includes an eight-label computation in which the six-label scalar test fails. The general case of ten labels is open here.

## Reproduce the checks

Download this directory, then run the following commands from it. Python 3.10 or later with its standard library suffices for the numerical and polynomial checks. The second command also calls a local Lean 4.20 compiler.

```sh
python3 -B checks/verify.py
python3 -B checks/verify.py --lean lean
```

The verifier checks the release manifest and requires no network access. The [expected output](checks/expected.txt) lists the deterministic Python tests. The [Lean file](proofs/Distances.lean) checks eight arithmetic statements under explicit hypotheses. These checks do not establish the full mathematical argument or originality.

The PDF builds with Tectonic from `papers/generators.tex` and [layout.tex](papers/layout.tex). Save [the Chinese guide](guide-zh.html) locally and open it in a browser for the two offline calculators.

中文读者可以在导读里调节六个标记的树形、边长和素数，比较两种商群，也可以指定余维和阶数，查看构造的全部同源次数。所有结果均为待复核的预印本主张。
