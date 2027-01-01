# Erratum v1.0.2 — funding interval transitions and final Discovery runner

**Freeze:** 2026-12-04 UTC, before the official Discovery rerun.  
**Changes:** execution/data-coverage handling only. The 30 factors, 450-row matrix, horizons, universes, sample splits, costs, statistical gates, and stage-candidate definition remain unchanged.

## Why v1.0.1 was not scored

The v1.0.1 Discovery attempt was excluded. It correctly used ISO-week bootstrap and the higher-resolution p-value, but 89/450 configurations were degraded. Inspection showed this was a false data-coverage alarm caused by using the median funding interval to estimate expected settlements.

Example: IMXUSDT changed from 8-hour to 4-hour funding intervals during a 240-hour holding period. There were 47 observed settlements; the median interval was 4h (which implied 60 expected events), while the mean declared interval was 5.106h (which implied approximately 47). No settlement-price marks were missing. The median-based rule incorrectly rejected the period.

## v1.0.2 correction

- Estimate expected funding events as window_hours / mean(declared funding_interval_hours) over the observed events.
- Additionally check each observed inter-settlement gap against 1.5 × the larger of the two adjacent declared intervals. This handles 8h↔4h schedule transitions while still flagging missing settlements.
- For funding PnL, retain the same event-by-event cash-flow calculation and require a valid price mark at each settlement.
- No missing funding payment is imputed as zero. If a true settlement gap or missing settlement price remains, the affected configuration is degraded and receives p=1.0.

## Pilot disposition

The v1.0.1 run is invalid and excluded. The v1.0.2 runner is the first implementation used for the official Discovery result. No 2025–2026 validation metrics have been examined in this project. The sealed holdout remains untouched.
