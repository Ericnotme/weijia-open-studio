# Project OpenAI Alpha — Discovery Round 1 (v1.0.3)

**Project:** One Human, Two Superintelligences: The Alpha Search  
**Model:** GPT-6.2  
**Protocol:** v1.0 + errata v1.0.1–v1.0.3  
**Runner SHA-256:** `4c5c073c936578a19ba6eb639772887fba52ca862a41bbd351f476949124a99c`  
**Phase:** Discovery only, 2023-01-01 through 2024-12-31 UTC  
**Run:** 2026-12-04 UTC  
**Tests:** 450/450  
**Sealed holdout:** not read

## Result at a glance

| Measure | Result |
|---|---:|
| Registered configurations | 450 |
| Configurations with positive cumulative net return | 174 |
| 95% moving-block CI lower bound above zero | 10 |
| Unadjusted null-centred p < 0.05 | 13 |
| Full-family BH-FDR q ≤ 0.10 | **0** |
| Minimum raw p | 0.01520 |
| Minimum BH q | **0.92854** |
| Stage candidates | **0** |

All 450 configurations had sufficient data for the Discovery split. One configuration had fewer than 30 valid periods and cannot qualify under the preregistered gate.

## Ten smallest unadjusted p-values

| Configuration | Periods | Cumulative net | 95% CI lower (bp/period) | p (10k) | BH q (450) |
|---|---:|---:|---:|---:|---:|
| `C25_H240_U03_TOP30` | 70 | 163.93% | 34.68 | 0.01520 | 0.92854 |
| `C25_H168_U03_TOP30` | 100 | 95.93% | 5.44 | 0.01550 | 0.92854 |
| `C01_H336_U02_TOP15` | 50 | 182.01% | 34.03 | 0.02310 | 0.92854 |
| `C13_H336_U03_TOP30` | 50 | 125.79% | 17.14 | 0.03340 | 0.92854 |
| `C14_H336_U03_TOP30` | 50 | 151.06% | 38.04 | 0.03340 | 0.92854 |
| `C02_H336_U02_TOP15` | 50 | 258.39% | 22.77 | 0.03440 | 0.92854 |
| `C25_H336_U04_TOP45` | 50 | 75.22% | -50.24 | 0.03560 | 0.92854 |
| `C03_H336_U05_ALT43` | 50 | 205.67% | 43.52 | 0.03830 | 0.92854 |
| `C14_H336_U05_ALT43` | 50 | 118.60% | 15.09 | 0.04250 | 0.92854 |
| `C02_H336_U01_CORE15` | 50 | 203.18% | -0.90 | 0.04420 | 0.92854 |

These are descriptive rankings only. None is a stage candidate. The smallest raw p-value is still far from the full-family FDR threshold because 450 configurations were tested together.

## What the first round is telling us

1. Some ideas have positive historical returns, but positive return alone is weak evidence.
2. Only 10 configurations have a positive 95% moving-block confidence lower bound.
3. Thirteen raw p-values are below 0.05, but after correcting across all 450 registered configurations, none passes.
4. The leading raw results cluster in candle geometry, funding persistence and relative market attention. These are hypotheses for interpretation, not permission to promote or retune them.
5. The correct conclusion is not “GPT found an Alpha”. It is “GPT has not yet produced a candidate that survives the preregistered discovery gate”.

## Bootstrap and reproducibility

- Non-circular moving blocks over chronologically consecutive holding-period observations.
- Block length: 4 observations for 168h, 3 for 240h, 2 for 336h.
- 2,000 replicates for percentile 95% confidence intervals.
- 10,000 null-centred replicates for the one-sided p-value used in BH-FDR.
- Benjamini–Hochberg correction over the complete family of 450 configurations.
- Seed: 532.
- The runner and protocol errata are committed before this corrected run.

## What happens next

Run the same frozen 450 configurations on the 2025-01-01 to 2026-08-31 Historical Validation split. No formulas, directions, universes, horizons, costs or gates will change. A validation-only missing funding record will not erase valid Discovery statistics; affected Validation configurations will receive p=1.0 and remain in the full family.

Historical Validation is not a pristine blind holdout relative to all prior Gemini-led work. Any candidate must still pass prospective shadow evaluation using only data published after 2026-12-04.

**No trading signal, no capital raising, no copy trading, no performance promise.**