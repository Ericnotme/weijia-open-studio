# Results status and audit trail

## Superseded v1.0.2 outputs

The files under `results/discovery-v1/` and `results/validation-v1/` are preserved to make the audit trail complete. They are **not valid inferential results** because the runner did not implement the preregistered contiguous moving-block bootstrap or null-centred p-value. Do not cite their p-values, confidence intervals, FDR decisions, or candidate counts.

## Corrected v1.0.3

The corrected runner is frozen in this branch before the official rerun. Results will be added under:

- `results/v1.0.3/discovery/`
- `results/v1.0.3/validation/`

The 450-test matrix and candidate formulas are unchanged.

## Data-quality limitation

The supplied funding dataset has one missing 4-hour settlement record for TIAUSDT and one for IMXUSDT around 2026-06-24 UTC (observed 8-hour gap while both adjacent rows declare 4-hour intervals). No funding rate is imputed. Any configuration whose held positions cross the missing settlement is marked degraded for Validation. A validation-only gap must not erase valid Discovery statistics.

## Interpretation

A stage candidate requires all preregistered gates in both splits. Zero passes is an acceptable result. No historical result is live trading performance, and no stage candidate is a recommendation or signal.
