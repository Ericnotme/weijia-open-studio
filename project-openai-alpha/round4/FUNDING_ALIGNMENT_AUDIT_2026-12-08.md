# Round 4 funding alignment and evaluator integrity — 2026-12-08

Status: DATA_PREFLIGHT_ADVANCED / EXECUTION_BLOCKED (transfer). Round 3 remains completed, 450 configurations under both lags, cumulative 1,350 historical configurations, zero stage candidates. Verified README, Round 2 report/summary, Round 3 protocol, registry, matrix, implementation freeze, erratum, completed log, summary, Round 4 prior scope/readiness/alignment reports and current shadow protocol/log on the designated branch. No prior results or frozen shadow arms changed. No new factor IDs, score formulas, or portfolio outcomes today.

## Actual input and code integrity

Materialized the specified library archive, 198,405,523 bytes. Python 3.13.5 / NumPy 2.3.5 / pandas 2.2.3. Recomputed all 3,894 permitted execution CSV digests and all 68 Round 4 permitted CSV digests; grouped original eight-prefix order and lexicographic path order within prefix respectively; Round 4 globally sorted. Manifest SHA-256s match earlier freezes exactly:
- execution: 5a2e10aaf9528999968dcc44c29be0b97460284467d38ff55ee8814fec9bd36e
- Round 4: 84a405a701c155e1c3131077eb82ee9173da100eae95d37f32cd24ca89ddf2be

Newly verified **actual public remote file bytes** through GitHub base64 fetch, decoded and hashed in the connector's computation environment (SHA-256 implementation self-tested with standard 'abc' digest). All four agree with published execution freeze, final run manifest and erratum.

| Path | Bytes | SHA-256 |
|---|---:|---|
| round2/runner_v2.py | 18372 | 84e5ec8a064a78b6e8411cf35404bacf87bba72e7f924e30372a1a03755d1154 |
| round2/legacy_v1.py | 36477 | 4c5c073c936578a19ba6eb639772887fba52ca862a41bbd351f476949124a99c |
| round3/runner_v3.py | 10441 | 8e1f1ce31cf5241940d5740f14fcffff0fee16b7e72a27ce8fdf36cd333b110b |
| round3/fast_runner_v3.py | 1505 | 29ffe638df6354b0b63572af1d9cb9ad62b4885288f2eed5f06a2b8979eeb461 |

This verifies remote source identity, not independent reproduction or local import parity. The earlier initial Round 2 freeze hash refers to the pre-erratum runner; the final run manifest is the comparator for runner_v2.py.

## New actual data-only cross-venue funding diagnostic

Historical window [2023-01-01, 2026-09-01) UTC. Read only allowed Binance core15 funding CSVs in history/explore/val and Bybit core15 funding CSVs. Snap Binance timestamps to nearest hour only if within 30ms (registered tolerance); check conflicts of rate or interval for identical normalized timestamp; deduplicate exact timestamps. Join the two exchanges by symbol and exact normalized settlement timestamp; require both interval labels equal 8h. No nearest-time join or imputation.

- Bybit 59,888 records, Binance 59,887 unique records, exact matched 8h settlements 59,887 (99.99833% of Bybit).
- Fourteen symbols each have 4,017 matched records and zero unmatched Bybit timestamps. SUIUSDT has 3,650 Bybit and 3,649 Binance records, with one unmatched Bybit timestamp 2023-05-03 08:00 UTC.
- Zero conflicting Binance normalized duplicates; zero Binance non-8h interval labels in these core15 rows. This confirms archive cadence/label alignment, not independently verified exchange contract terms, funding calculation comparability, or receipt time.
- Conservative new design diagnostic: for each unchanged 297 unique signal entry dates, cut at entry_ms - 1 - lag_hours * 3600000, floor to 8h UTC grid; require all 90 consecutive exact matched 8h settlements ending at that cutoff (30 days of funding events). At both 24h and 72h assumed lags, raw breadth histogram is 0:1, 14:28, 15:268; 1/297 dates below eight assets; validation minimum 15 (entry >= 2025-01-01 UTC). The first decision 2023-01-31 is unavailable. Retain unavailable cases, never backfill. This is coverage only, not an execution-eligibility or registered factor gate.

The funding-disagreement mechanism is supported by more complete raw calendar coverage than the previously inspected joint volume family (8 dates below eight assets); no return-based ranking, score evaluation, direction selection or factor registration occurred. It remains possible that prior Gemini research explored these mechanisms. Actual receipt timestamps remain unverified.

## Blocker and resume condition

Shell worked for one call (Python 3.13.5; raw.githubusercontent.com DNS resolution failed); subsequent shell call returned ClientError. Python archive analysis worked. Public raw web fetch failed for all three attempted modules, and container download was rejected because the raw URL was not accessible through browsing. Connector can fetch and verify exact public bytes, but the evaluator files have not been transferred into the Python execution runtime. Do not substitute a handwritten unverified evaluator or count readiness as completed tests. An attempted in-memory lossless compression sizing check was not a transfer or execution. Next action: recover exact byte transfer and verify local SHA-256s and imports; only then freeze genuinely distinct funding/price-dislocation/premium definitions, views and adapter before outcomes. No need to repeat unchanged coverage diagnostics unless inputs change. Keep the research recoverable; pause new configurations until transfer works.

Current separate shadow log records G1/G2/P1 MISSED for 2026-12-07, zero common completed periods, no timely commitments or execution, next scheduled cutoff 2026-12-21 00:00 UTC. This audit does not alter that log. Historical lags are assumptions, not prospective receipt evidence. No sealed holdout payload, private formulas, private accounts, credentials, or orders accessed; no expenditure. No new configurations completed and no superiority claim.
