# Round 3 implementation freeze — 2026-12-05

This record commits the exact runner hash before the first outcome evaluation, not a claim of successful backtesting. The registered C61–C90 definitions, directions, 450 IDs, 24h/72h availability assumptions, evaluation splits, costs and gates in PROTOCOL.md are unchanged.

- Runner SHA-256: 8e1f1ce31cf5241940d5740f14fcffff0fee16b7e72a27ce8fdf36cd333b110b
- Runner Git blob hash: bbc2bb44f0f4cb573fba80438ca73fc0804ef0cb
- Round 2 execution module SHA-256: 84e5ec8a064a78b6e8411cf35404bacf87bba72e7f924e30372a1a03755d1154
- Legacy module SHA-256: 4c5c073c936578a19ba6eb639772887fba52ca862a41bbd351f476949124a99c
- Execution source manifest SHA-256: 5a2e10aaf9528999968dcc44c29be0b97460284467d38ff55ee8814fec9bd36e (3894 files, every path and digest matches reconstructed allowed archive entries)
- Positioning manifest SHA-256: 922798ef9d22d8a491f58176a3f864da235119742d85ef4e329eaf6d1e5d79a6 (30 allowed daily CSVs; rows dated on/after September 1 2026 excluded from signals)
- Original 900 result CSV SHA-256: 22dca81cc08f2b769967ed70b70a0aee0e85e25cff42831b073a27a880f86caf; Git blob 30d72e8e0590e58d918248ffd035e325aa8a2eef, verified identical to published result.
- Registered matrix Git blob: fcaa9ecd9fdc9981cbdacf252696c8134a7352b5.

Before outcomes, clarify that 31 consecutive daily snapshots refers to consecutive UTC calendar dates with actual row timestamps, not an assumption that every daily observation has the same minute. C66 selects the last fully closed hourly bar at or before the metric timestamp. Eligibility and funding gap checks follow the original evaluator; old results are not changed. The stress-lag rows are separately labeled scenarios for the same 450 configurations, not 450 new factor hypotheses. New family BH/BY for each scenario, cumulative 1350 primary BH/BY descriptive; old Monte Carlo precision retained. Gate uses cumulative primary BH and registered 72h lag conditions. If any implementation correction becomes necessary it will be versioned, and results superseded explicitly. Data-only precheck inspected timestamps, row counts and input hashes; no positioning-strategy outcomes computed. No sealed holdout read or order placement.
