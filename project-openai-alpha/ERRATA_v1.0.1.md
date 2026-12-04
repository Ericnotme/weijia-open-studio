# Erratum v1.0.1 — implementation corrections before the official discovery run

**Timestamp:** 2026-12-04 UTC  
**Applies to:** Project OpenAI Alpha preregistration v1.0  
**Status:** Frozen before the official discovery rerun. Factor definitions, 450-row matrix, split dates, horizons, universes, cost assumptions, and stage-candidate gates are unchanged.

## Why this erratum is necessary

A preliminary, non-scored implementation pilot was run after v1.0 was committed. It was not a valid v1.0 result and is explicitly excluded from the experiment. The pilot exposed three implementation issues:

1. The pilot used circular fixed-length blocks rather than the source project's frozen ISO-week grouped bootstrap `weekly_block_bootstrap_b3`.
2. The pilot required every intermediate hourly candle to be present throughout a holding period, even though the strategy's period return is open-to-open and funding marks are checked at actual settlement timestamps. This incorrectly degraded otherwise priceable periods.
3. With M=450 and only 2,000 bootstrap draws, the smallest attainable one-sided p-value is 1/2001 ≈ 0.000500. Under ordinary BH across 450 tests, even the smallest possible adjusted q is 450/2001 ≈ 0.225, so q≤0.10 is mathematically unattainable. This is a resolution problem, not evidence that the factors fail.

## Corrections

- Use the exact ISO-week grouping and resampling order of the existing `weekly_block_bootstrap_b3` implementation.
- Preserve 2,000 bootstrap replicates for the 95% CI and legacy 2k p-value diagnostic.
- Add 10,000 replicates using the same ISO-week grouped bootstrap and seed=532 for the p-value used in full-family BH-FDR. This gives p resolution 1/10001 and a minimum attainable BH q of about 0.045 for rank 1. The 2k p-value remains visible in the result ledger.
- For open-to-open holding-period PnL, require valid entry and exit open prices plus valid price marks for every funding settlement event. Intermediate non-settlement hourly candles are not required if they are not used in the return or funding calculation. No missing price or funding event is imputed as zero.
- The exact code hash is committed before the official discovery rerun.

## Pilot disposition

The preliminary pilot used the wrong bootstrap and an over-strict intermediate-bar completeness rule. Its 450-row output is **invalid, non-scored, not a source of candidate selection, and not a result of Project OpenAI Alpha v1.0.1**. No factor formula, sign, universe, horizon, or gate was changed after the pilot. The official discovery rerun starts from the frozen v1.0 candidate matrix using this erratum and the committed runner.

The pilot only used the Discovery split; the 2025–2026 historical validation split was not evaluated. The sealed holdout directory was not read.
