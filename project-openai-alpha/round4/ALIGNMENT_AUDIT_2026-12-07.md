# Round 4 cross-venue alignment audit — 2026-12-07

Status: DATA_PREFLIGHT_ADVANCED / EXECUTION_BLOCKED. No Round 4 configuration has been registered or evaluated. 1,350 cumulative historical configurations, zero stage candidates, as confirmed by the Round 3 published summary and report. Do not rerun Round 3. Read the complete Round 3 registry (30 unique factors) and matrix (450 unique IDs), Round 2 report and summary, Round 3 protocol, implementation freeze, Round 4 scope/readiness and existing shadow protocol/log. No change to old results or frozen shadow arms.

## Revalidated inputs

Archive materialized (198,405,523 bytes); Python 3.13.5 / NumPy 2.3.5 / pandas 2.2.3. Recomputed 3,894 execution CSV path/byte digests using the original eight-prefix order; SHA-256 of manifest exactly 5a2e10aaf9528999968dcc44c29be0b97460284467d38ff55ee8814fec9bd36e. Recomputed 68 approved Round 4 data CSV digests in lexicographic relative-path order; manifest SHA-256 exactly 84a405a701c155e1c3131077eb82ee9173da100eae95d37f32cd24ca89ddf2be. Same two inputs as previous audit. Only allowed market data inspected; no sealed holdout payload or proprietary formulas, no private accounts or orders. A first header inspection included an AppleDouble sidecar of an approved public CSV and encountered a Unicode decoding error; reran excluding __MACOSX and ._ names. No outcomes read from it.

## New actual data-only diagnostics

Exclusive cutoff 2026-09-01 UTC. All results below are coverage or data-validity counts, not a factor return calculation.

- Bybit funding: 59,888 settled rows across 15 symbols, all labeled 8h interval. Every consecutive settlement gap exactly 8h; raw calculation and settlement timestamps equal in this archive. No interior missing event detected by this check. This does not establish actual publication/receipt timestamps or independently verify exchange interval metadata.
- Bybit 4h OHLCV: 119,760 bars, all reported close-minus-open exactly 4h, all positive base volume; 0 turnover/volume implied VWAP outside low/high with a 1bp relative tolerance.
- Binance hourly core15 (existing eight-prefix execution allowlist): 479,096 distinct pre-cutoff hourly open timestamps across symbols, zero duplicate timestamps. Binance inclusive close is open + 1h - 1ms. 19 rows failed the new diagnostic: 15 zero-volume rows at 2024-10-28 20:00 UTC, one per core asset; 4 implied VWAP outside low/high by more than 1bp (SUI 2, DOT 1, XRP 1). This is a data-quality finding for a possible new volume-based cross-venue family, not evidence of a venue outage or demonstrated prior evaluator defect. The ratio test supports internal unit consistency, not independent proof of cross-venue contract metadata or of comparable volume definitions.
- Exact 4h close alignment: for each Bybit close T require Binance hourly open times T-4h, T-3h, T-2h, T-1h, not just matching date or a forward-filled bar. 119,759/119,760 Bybit bars match all four timestamps; the unmatched one is SUI. After removing 4h windows with any of the 19 Binance diagnostic flags, 119,740/119,760 pass. No bar imputation.

### Conservative prospective Round 4 design precheck (not a registered factor gate)

For each of the 297 unique decision entries from the unchanged 168/240/336h calendar, use cutoff floor((entry_ms - 1 - lag*3600000)/(4*3600000))*4*3600000. Require 181 consecutive completed aligned 4h bars ending exactly at cutoff (30 days of changes). Count raw asset coverage after exclusions above. This is a conservative volume-family availability diagnostic; actual price-only factor eligibility would need to be separately specified before outcomes. No selection of windows using returns.

| assumed lag | decision dates | below 8 assets | min/max breadth | minimum validation breadth |
|---|---:|---:|---|---:|
| 24h |297|8|0–15|15|
| 72h |297|8|0–15|15|

24h breadth histogram: 0:8, 12:3, 13:4, 14:39, 15:243. 72h: 0:8, 12:4, 13:3, 14:39, 15:243. Both have 1 early unavailable decision (2023-01-31) and 7 affected discovery decisions around the shared zero-volume hour. Validation breadth is measured at entry >= 2025-01-01 UTC; raw source coverage is an upper bound before common execution/funding eligibility. Do not replace the 30d window, shorten lag, or impute to rescue any future result. If this diagnostic becomes a registered eligibility gate, missing scores must stay unavailable and insufficient breadth must go flat under common liquidation cost convention.

## Next tranche design and execution blocker

The coverage supports exploring cross-venue price dislocation, lead/lag and funding disagreement on core15, plus separate premium mechanisms on the broader 30-symbol pool. No score formulas, directions, test IDs, or outcome gates are frozen today. Do not inflate the family with 5 nominal views when only 15 symbols have cross-venue data. Choose a smaller genuinely distinct family if appropriate, freeze exact definitions, adapter and executable code before any outcome computation, and retain unavailable cases. No claim that these mechanisms are pristine relative to prior Gemini research.

Execution blocker: the shell execution interface returned ClientError; Python works, but the working runtime does not have the exact public common evaluator files mounted. GitHub connector read the public source and blob identifiers; attempts to retrieve runner_v2.py, legacy_v1.py and fast_runner_v3.py through public raw URLs were inaccessible; container download of the runner also failed. Need a verified exact byte transfer of the public evaluator and hash parity before evaluating Round 4; do not substitute an unverified rewritten simulator. Round 4 code/input execution freeze not yet completed. This is an environment/transfer blocker, not a claim of permanent impossibility; keep recoverable. No additional configurations counted. No money spent.

The earlier run's reported commit 6259fe085cdb99eff7fe449e269f34af5653b6c could not be fetched (GitHub 422 no commit found). Its readiness report itself was retrieved successfully on the named branch (blob 034f956859369dac90edcadddfb5826de43f19c8); rely on verified file content, not the unverified commit ID.

Existing shadow log reports zero completed common observations and G1/G2/P1 NOT_READY following the first decision cutoff. This audit does not alter that ledger, fabricate receipts or backfill any prospective observation. Historical lags remain assumptions, and no superiority claim is made.
