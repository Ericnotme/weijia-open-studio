# Integral Hodge classes on products of elliptic curves, Jacobians and K3 surfaces

**Weijia Open Studio · Notes V–IX · v1.0 · 20 December 2026**

Five AI-generated research preprints for independent review. These are proposed proofs of special cases. The [Clay Hodge problem](https://www.claymath.org/millennium/hodge-conjecture/) asks about **rational** classes on every smooth projective complex variety and remains open. Here the rational result for products of elliptic curves is classical. The question is whether integer coefficients suffice on particular varieties. In general the integral assertion has counterexamples. No claim of priority, journal publication or peer review is made.

**中文导读**　从[第九篇](papers/eight-curves.pdf)开始。任选至多九条复椭圆曲线，它们可以彼此不同。稿中提出，它们的乘积上每个整数霍奇类都可由代数循环的整数线性组合表示。若所有因子都有复乘，第八篇给出任意个因子情形的论证。这里研究的是特定空间上的整系数问题。一般霍奇猜想仍未解决。五篇均由 AI 生成，未经独立同行评审。

可下载[中文交互导读](guide-zh.html)后在浏览器中打开。页面离线计算第九篇第 7.1 节的例子。保留同级 `papers/` 目录即可从页面跳至各份 PDF。

## Why eight inputs give a result for nine curves

The cohomology of an elliptic curve has degrees zero, one and two. Points and units account for zero and two. Since a Hodge class has even total degree, a product of nine curves requires at most eight degree-one inputs. In fact, on any product of $n$ curves of genus one, the same argument would cover codimension $c$ whenever $\min(c,n-c)\le 4$.

In a single non-CM isogeny class, eight degree-one inputs give a rank-14 lattice. Knowing its rational span leaves an integer index to determine. [Note IX](papers/eight-curves.pdf) fixes five inputs and constructs eight independent restrictions on the other three. It then represents the entire six-dimensional kernel by individual determinants. This matters because dividing a sum of cycles by a common factor in cohomology can lose algebraicity over the integers. Sections 5 and 6 address small residue fields and repeated lattice positions. A numerical example at two ends the paper.

The argument builds on [Liu](https://doi.org/10.5281/zenodo.21778251), [lelong_ridge](https://rstation.ai/problems/hodge_conjecture/papers/136) and [whitelok](https://rstation.ai/problems/hodge_conjecture/papers/215). The latter studies eight factors with additional local conditions. The proposed extension here keeps the original lattices for arbitrary edge lengths.

## Manuscripts and dependencies

| Note | Subject | Files |
| --- | --- | --- |
| IX | Products of at most nine elliptic curves and classes of codimension or dimension at most four on longer products | [PDF, 15 pp.](papers/eight-curves.pdf) · [TeX](papers/eight-curves.tex) |
| VIII | Mixed complex multiplication orders, singular K3 surfaces and odd reflections | [PDF, 11 pp.](papers/cm-products.pdf) · [TeX](papers/cm-products.tex) |
| VII | All odd primes on powers of certain abelian surfaces, Kummer surfaces and K3 surfaces | [PDF, 15 pp.](papers/odd-powers.pdf) · [TeX](papers/odd-powers.tex) |
| VI | Integral cycles on the third and fourth powers of Kummer K3 surfaces associated with abelian surfaces of Picard number three | [PDF, 10 pp.](papers/rank-three.pdf) · [TeX](papers/rank-three.tex) |
| V | A basis for the full symplectic Hodge group and the case of very general Jacobians | [PDF, 8 pp.](papers/symplectic-powers.pdf) · [TeX](papers/symplectic-powers.tex) |

* **IX** uses only Theorem 1 of VIII for the CM factors. The non-CM part is independent of the K3 arguments and the other notes. More generally the bound of eight applies separately to the degree-one slots of each non-CM isogeny class.
* **VIII** allows different endomorphism orders even among isogenous CM curves. For products of K3 surfaces of Picard number twenty the general conclusion allows division by powers of two. Theorems 2–4 state separate sufficient conditions for integral coefficients. The rank-three case of Theorem 4 uses VII away from two, except in the special split family explained there.
* **VII** gives a result with coefficients in $\mathbb{Z}[1/2]$, including for all powers of a projective K3 surface of Picard number nineteen. The exponent of two needed to clear the denominators may depend on the class.
* **VI** removes a common-norm condition in the case of transcendental rank three. Its fourth-power argument uses the six-factor cycle of [Note IV](https://github.com/Ericnotme/weijia-open-studio/blob/main/preprints/k3-hodge-powers/papers/kummer-cycle.pdf). Its Hilbert-scheme application additionally uses Notes II and III.
* **V** is independent. Under the full symplectic Hodge group hypothesis it reduces the integral question on all powers of a polarized abelian variety to its square. For principal polarizations a minimal curve class suffices. The applications include products of symmetric powers of a single very general curve.

See the [review guide](REVIEW.md) for specific points to check, the role of earlier work, and the limits of the executable tests. [Notes I–IV](https://github.com/Ericnotme/weijia-open-studio/tree/main/preprints/k3-hodge-powers) are available separately.

## Reproduction

Run from this directory, using an unmodified copy. The default checks require Python 3.10 or later and its standard library. The second command also checks the two Lean files with a local compiler. Both were tested with Lean 4.20.0 and import only `Init`.

```sh
python3 checks/verify.py
python3 checks/verify.py --lean lean
```

The runner verifies the [checksums](SHA256SUMS), executes eight test programs and downloads nothing. Use the original line endings and keep Python assertions enabled. The [ballot file](proofs/Ballot.lean) covers counting and triangularity of a combinatorial rule. The [deletion file](proofs/Deletion.lean) covers the exchange inequalities. Neither certifies any full geometric proof.

To rebuild the PDFs, copy the `papers` directory elsewhere to keep the originals for checksum verification. Use Tectonic in the copy, with its standard LaTeX bundle. Typesetting was tested with Tectonic 0.17.0. It may download packages on its first run.

```sh
tectonic symplectic-powers.tex
tectonic rank-three.tex
tectonic odd-powers.tex
tectonic cm-products.tex
tectonic eight-curves.tex
```

Corrections are welcome. Please identify the note, section, hypothesis and the step that needs attention.
