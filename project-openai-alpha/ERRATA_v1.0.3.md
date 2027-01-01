# Erratum v1.0.3 — bootstrap implementation and split-specific degradation

**Freeze:** 2026-12-04 UTC, before the corrected v1.0.3 rerun.  
**No change to:** 30 factor definitions, 450-row test matrix, horizons, universes, split dates, fee/slippage assumptions, or stage-candidate gates.

## Why v1.0.2 results are superseded

A post-run code audit found that the v1.0.2 runner did not implement the inferential method described in the frozen protocol:

1. It grouped returns by ISO week and resampled individual weeks independently. It did not resample contiguous 4/3/2-observation blocks as preregistered.
2. Its one-sided p-value counted uncentred bootstrap means at or below zero. The protocol requires a null-centred one-sided test for positive mean return.
3. If a funding-data gap occurred during Historical Validation, the runner discarded valid Discovery metrics for that configuration as well. This incorrectly mixed the status of the two separate splits.

Therefore, the v1.0.2 Discovery and Historical Validation result tables remain in Git history for audit but are **superseded and must not be cited as inferential results**. No candidate was promoted from them.

## v1.0.3 correction

- Use a non-circular moving-block bootstrap over chronologically consecutive, non-overlapping strategy-period returns.
- Block length is fixed at 4 observations for 168h, 3 for 240h, and 2 for 336h, approximately four calendar weeks.
- Blocks never bridge a missing scheduled holding-period observation.
- 2,000 bootstrap replicates produce the percentile 95% confidence interval and a diagnostic 2k p-value.
- 10,000 replicates use the same block construction and seed=532 for the one-sided **null-centred** p-value entering BH-FDR over all 450 tests. Under the null, each resampled return is centred by subtracting the observed sample mean; the p-value is the fraction of null-centred bootstrap means at least as large as the observed mean (add-one correction).
- A data failure after the Discovery cutoff now leaves the valid Discovery split intact while marking the Historical Validation split degraded. A failure before or across the cutoff invalidates the affected split(s) and prevents state from being carried forward.
- Degraded validation observations are never imputed as zero. Their validation p-value remains 1.0 in the full 450-test family.

## Known source-data gap retained

The supplied public funding archive has an 8-hour gap where adjacent records for TIAUSDT and IMXUSDT declare 4-hour settlement intervals around 2026-06-24 UTC. This represents one missing 4-hour settlement record for each asset in the supplied snapshot. No funding rate is invented or imputed. Configurations holding either asset through that gap remain degraded in Validation.

## Pilot/result disposition

- Preliminary v1.0.2 outputs are retained under `results/discovery-v1` and `results/validation-v1` for audit only.
- Corrected v1.0.3 outputs are stored separately under `results/v1.0.3/`.
- No formula, direction, universe, horizon, cost, sample split, or stage gate is changed after inspecting prior results.
- The sealed holdout directory remains unopened.
