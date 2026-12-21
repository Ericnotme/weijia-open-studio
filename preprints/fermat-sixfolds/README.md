# Balanced words and Hodge classes on Fermat sixfolds

[Read the paper](paper.pdf) · [中文说明](README.zh-CN.md) · [离线交互导读](guide-zh.html) · [Review guide](REVIEW.md) · [LaTeX source](paper.tex)

**AI-generated research draft, 21 December 2026. Independent review pending.**
The general Hodge conjecture remains open. This repository presents a candidate argument for a special family. Errors are possible. No priority, peer review or journal acceptance is claimed.

## Question

For a smooth complex Fermat hypersurface

$$
X_d^6 = \{x_0^d+\cdots+x_7^d=0\}\subset \mathbb P^7,\qquad d\ge 2,
$$

is every rational cohomology class of type $(3,3)$ a rational linear combination of classes of algebraic cycles? The manuscript proposes a direct argument for all $d$. It also discusses lower dimensions, products and a toric application.

## What to examine

1. **Characters.** The primitive part is organized by eight nonzero residues modulo $d$. A tuple is balanced when the sum of the least positive residues after multiplication by any unit is $4d$. The simultaneous test accounts for the rational Galois orbit.
2. **Arithmetic.** Sections 3–6 propose to reduce every balanced word of length at most eight, by inverse pairs, halves and prime distributions, to generators at the following fourteen levels.

   ```text
   12  15  20  21  28  33  35  39  44  51  52  55  57  68
   ```

3. **Geometry.** Sections 7–8 use algebraic correspondences to turn the generators into algebraic classes. Six levels use explicit pairs of threefold quotients. In particular, the argument needs a covering family with negative canonical degree on every component, including when a pullback is disconnected.
4. **Lengths.** Section 9.1 proposes exact least lengths after arbitrary lifts. The claimed dimensions of the spans at successive length bounds are below. These are dimensions over $\mathbb F_2$ in a quotient of words. They do not count Hodge classes.

| Maximum length | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dimension | 0 | 0 | 5 | 7 | 8 | 10 | 13 | 14 |

**Why a direct argument?** Recent preprints on CM abelian varieties by [OpenAI](https://doi.org/10.83295/cp55-5mkb) and [van Hoften and Sempliner](https://hexagonmath.org/2610.00259v2), if accepted, already imply the rational Hodge conjecture for Fermat hypersurfaces in every dimension and degree. Section 1 explains the implication. The direct argument focuses on explicit arithmetic and geometric constructions in small dimension.

## Run the checks

Use Python 3.10 or later. The verification programs need only the standard library, run offline and use exact arithmetic. Run these commands from this preprint directory, using an unmodified copy with LF line endings. The runner checks [SHA256SUMS](SHA256SUMS) before it starts.

```sh
python3 -B -I reproduce.py --quick
python3 -B -I reproduce.py
```

The first command checks the tables, certificates, sample projections and regression tests. The second also runs the finite search through degree 420. To regenerate the PDF with pdfLaTeX and the packages in [paper.tex](paper.tex), use `python3 -B -I reproduce.py --quick --pdf`. The PDF is included for readers who do not have TeX installed.

| Check | Expected result |
| --- | --- |
| [Geometric inputs](verify.py) | 14 levels, 12 incidence tables, lattice indices $2\to1$, Newton sum at 55 |
| [Length witnesses](check_lengths.py) | 14 integer identities and a length-nine example |
| [Projection samples](check_layers.py) | 13,215 distribution identities and 2,490 prime-separation checks |
| [Small exhaustive search](tests.py) | 3,360 balanced lists after removing pairs and halves, $2\le d\le24$ |
| [Separate finite calculation](check_range.py) | 656 nonzero cosets over $2\le d\le420$, including 127 at $d=420$ |

The default programs check finite statements. Optionally run `python3 -B -I reproduce.py --quick --lean` to compile three [Lean files](proofs/) with a local Lean 4.20.0 installation. They use only `Init`. The kernel checks numerical witnesses, selected residual contradictions and a counting implication for arbitrary lists under stated projection hypotheses. The [review guide](REVIEW.md) lists the assumptions. No code here verifies the full argument for unbounded degrees, the geometric implications or the general conjecture.

Download [the Chinese interactive guide](guide-zh.html) to try the examples offline. Keep `paper.pdf` beside it to use the links into the manuscript. GitHub shows the HTML source.

### Try one example

```sh
python3 -B -I decompose.py 204 25 49 89 101 121 137 145 149 > example.json
python3 -B -I check_certificate.py example.json
```

This gives an exact identity using the generator at 68. The [saved certificate](examples/degree204.json) includes the coefficients of all distribution, inverse-pair and half terms. The [degree 138 example](examples/degree138.json) illustrates an obstruction to this list of generators at that degree. It says nothing against algebraicity.

## Sources and review

The manuscript and scripts were produced with OpenAI Codex. They draw on Shioda, Shioda–Katsura, Aoki and other work, including the [length question of Miranda, Movasati, Rufino and Villaflor](https://arxiv.org/abs/2609.27301v2), [Barez's fourfold argument](https://hexagonmath.org/2612.02750v1), the quotient constructions of [lelong_ridge](https://rstation.ai/problems/hodge_conjecture/papers/117/v3) and the [six-curve strategy at 68 described by Geiger](https://doi.org/10.5281/zenodo.25271436). Several sources are preprints. The bibliography distinguishes sources consulted only in abstract or documentation form.

The [review guide](REVIEW.md) identifies the steps that require mathematical scrutiny. A useful issue report gives a section, equation or file, the precise objection, and a small example if available.
