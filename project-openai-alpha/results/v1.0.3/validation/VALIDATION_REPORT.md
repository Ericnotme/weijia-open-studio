# Project OpenAI Alpha — Historical Validation Round 1 (v1.0.3)

**Project:** One Human, Two Superintelligences: The Alpha Search  
**Model:** GPT-6.2  
**Protocol:** v1.0 + errata v1.0.1–v1.0.3  
**Runner SHA-256:** `4c5c073c936578a19ba6eb639772887fba52ca862a41bbd351f476949124a99c`  
**Phase:** Historical Validation, 2025-01-01 through 2026-08-31 UTC  
**Run:** 2026-12-04 UTC  
**Tests:** 450/450  
**Sealed holdout:** not read

## Result at a glance

| Measure | Result |
|---|---:|
| Registered configurations | 450 |
| Data-valid Validation configurations | 181 |
| Degraded Validation configurations | 269 |
| Valid configurations with positive cumulative net return | 72 |
| Valid configurations with 95% CI lower bound above zero | 3 |
| Valid configurations with raw p < 0.05 | 9 |
| Full-family BH-FDR q ≤ 0.10 | **0** |
| Minimum raw p among valid tests | 0.00390 |
| Minimum BH q across all 450 | **1.00000** |
| Stage candidates | **0** |

Discovery statistics were preserved for all 450 configurations; the 269 Validation data gaps did not erase valid Discovery results. The Discovery minimum q remains 0.92854.

## Data-quality limitation: two missing funding settlements

The supplied funding archive contains an 8-hour gap around 2026-06-24 UTC for both TIAUSDT and IMXUSDT, while the adjacent records declare 4-hour funding intervals. Each symbol therefore has one missing 4-hour settlement record in the supplied snapshot. The missing funding rates are not reconstructed or imputed.

Configurations whose held positions crossed the missing settlement are marked degraded for Validation and assigned p=1.0 in the full 450-test family. The 269 affected configurations begin their first failed holding period on 2026-06-16 (90 configurations), 2026-06-23 (90), or 2026-06-24 (89), reflecting the different holding horizons. This is a data-coverage limitation, not proof those factors have zero predictive value.

## Ten smallest raw p-values among the 181 data-valid configurations

| Configuration | Periods | Cumulative net | 95% CI lower (bp/period) | p (10k) | BH q (450) | Max DD |
|---|---:|---:|---:|---:|---:|---:|
| `C02_H336_U02_TOP15` | 42 | 70.83% | 21.75 | 0.00390 | 1.00000 | 12.59% |
| `C02_H240_U02_TOP15` | 59 | 130.06% | 23.44 | 0.00550 | 1.00000 | 15.64% |
| `C01_H240_U02_TOP15` | 59 | 100.15% | 4.79 | 0.00690 | 1.00000 | 17.13% |
| `C21_H240_U02_TOP15` | 59 | 94.37% | -4.44 | 0.01180 | 1.00000 | 16.58% |
| `C04_H336_U02_TOP15` | 42 | 47.93% | -5.63 | 0.01570 | 1.00000 | 14.75% |
| `C21_H336_U02_TOP15` | 42 | 62.47% | -5.92 | 0.01950 | 1.00000 | 14.09% |
| `C02_H240_U01_CORE15` | 59 | 39.77% | -12.83 | 0.03320 | 1.00000 | 13.33% |
| `C18_H240_U01_CORE15` | 59 | 52.92% | -23.29 | 0.04260 | 1.00000 | 24.74% |
| `C14_H336_U01_CORE15` | 42 | 55.14% | -31.09 | 0.04540 | 1.00000 | 22.74% |
| `C28_H336_U02_TOP15` | 42 | 56.89% | -8.17 | 0.05889 | 1.00000 | 14.59% |

These are descriptive rankings, not candidates. The leading raw-p configuration, `C02_H336_U02_TOP15`, had +70.83% cumulative net return in Validation, 95% CI lower bound +21.75bp/period, and raw p=0.00390. But its full-family q is 1.000. It also fails other joint gates in Discovery: 33.18% maximum drawdown and BTC beta 0.474, both above the preregistered limits.

## Decision

**No GPT-generated configuration achieved `PASS_STAGE_CANDIDATE`.** The Discovery family had no FDR pass (minimum q=0.92854); the Validation family had no FDR pass (minimum q=1.00000). We will not promote raw winners, retune formulas, or combine them after seeing these results.

## Next scientific step

The sealed holdout was not read. Historical data are not a pristine blind holdout relative to earlier Gemini-led research. The only genuinely new test is prospective shadow evaluation on data published after 2026-12-04, under a separately frozen protocol. The cocktail/ensemble idea must also be registered as a separate family before any combination is evaluated.

**No live trading, no copy trading, no signals, no investment recommendation.**

## Exploratory sensitivity (not part of the preregistered decision)

If the 269 data-degraded configurations are omitted and BH is recomputed only across the 181 data-valid Validation configurations, the minimum q is approximately **0.4163**. This is a post hoc sensitivity calculation, not the primary registered family correction and not a candidate gate. It indicates that excluding the funding-gap cases would still not produce a q≤0.10 result.
