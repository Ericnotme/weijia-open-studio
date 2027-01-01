# Project OpenAI Alpha — Discovery Round 1

**Protocol:** v1.0 + errata v1.0.1/v1.0.2  
**Runner SHA-256:** `3770a6f48648fbf82a5c66d6138b9210e889a657af8c3d6c1f08080c6c3435ac`  
**Execution:** 2026-12-04 UTC  
**Phase:** Discovery only (2023-01-01 through 2024-12-31 UTC)  
**Registered configurations:** 450 / 450  
**Degraded configurations:** 0  
**Validation phase:** NOT RUN YET  
**Sealed holdout:** NOT READ

## Result

- 450 configurations completed.
- 174/450 had positive cumulative net return in Discovery.
- 13/450 had a positive 95% ISO-week block-bootstrap lower confidence bound.
- 19/450 had unadjusted 10,000-draw one-sided p < 0.05.
- **0/450 passed full-family BH-FDR q ≤ 0.10.**
- Minimum adjusted q: 0.7842; minimum raw p: 0.00290.
- One configuration had fewer than 30 Discovery periods and cannot qualify as a stage candidate.

This is not a negative verdict on the entire research programme. It means no Discovery configuration has yet cleared the preregistered full-family multiple-testing gate. We will still run all 450 frozen configurations on the Historical Validation split; no subset will be selected based on these results.

## Ten smallest unadjusted p-values (descriptive only)

| Configuration | Periods | Cumulative net return | 95% CI lower (bp/period) | p (10k) | BH q |
|---|---:|---:|---:|---:|---:|
| `C03_H336_U05_ALT43` | 50 | 205.67% | 69.61bp | 0.00290 | 0.784 |
| `C25_H240_U03_TOP30` | 70 | 163.93% | 39.57bp | 0.00400 | 0.784 |
| `C03_H336_U04_TOP45` | 50 | 158.04% | 40.46bp | 0.00670 | 0.784 |
| `C02_H336_U01_CORE15` | 50 | 203.18% | 41.04bp | 0.00960 | 0.784 |
| `C02_H336_U02_TOP15` | 50 | 258.39% | 52.56bp | 0.01030 | 0.784 |
| `C14_H336_U03_TOP30` | 50 | 151.06% | 27.88bp | 0.01090 | 0.784 |
| `C25_H168_U03_TOP30` | 100 | 95.93% | 10.79bp | 0.01270 | 0.784 |
| `C13_H336_U03_TOP30` | 50 | 125.79% | 18.64bp | 0.01740 | 0.784 |
| `C14_H336_U05_ALT43` | 50 | 118.60% | 10.35bp | 0.01990 | 0.784 |
| `C21_H336_U02_TOP15` | 50 | 198.93% | 14.91bp | 0.02090 | 0.784 |

The table is sorted by unadjusted p-value, not by final candidate status. None of these are stage candidates.

## Family-level descriptive summary

| Factor | Positive configs | CI lower > 0 | min raw p | min BH q |
| C03 | 12/15 | 3/15 | 0.00290 | 0.784 |
| C25 | 14/15 | 2/15 | 0.00400 | 0.784 |
| C02 | 14/15 | 2/15 | 0.00960 | 0.784 |
| C14 | 9/15 | 3/15 | 0.01090 | 0.784 |
| C13 | 10/15 | 1/15 | 0.01740 | 0.784 |
| C21 | 14/15 | 1/15 | 0.02090 | 0.784 |
| C01 | 8/15 | 1/15 | 0.02440 | 0.784 |
| C23 | 10/15 | 0/15 | 0.05099 | 0.860 |
| C19 | 10/15 | 0/15 | 0.05449 | 0.860 |
| C06 | 3/15 | 0/15 | 0.05629 | 0.860 |
| C05 | 8/15 | 0/15 | 0.05869 | 0.860 |
| C12 | 13/15 | 0/15 | 0.07739 | 0.860 |

## Interpretation

The strongest raw Discovery signals came from candle body-to-range conversion (C03), contrarian funding-sign persistence (C25), close-location strength (C02), and relative trade-count market-share growth (C14). These are exploratory rankings only. They may reflect correlated configurations, regime dependence, or selection noise; the BH results do not support promoting any as a stage candidate.

## What happens next

The next run evaluates the same 450 configurations on 2025-01-01 through 2026-08-31. This is historical validation, not a pristine blind holdout: the archive's 2025–2026 market history was previously examined by Gemini-led research. No factor formula or parameter will change. Any candidate must still pass prospective shadow evaluation on data published after 2026-12-04.