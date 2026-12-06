# Round 4 data readiness audit — 2026-12-06

Status: DATA_PREFLIGHT_COMPLETE / ROUND4_NOT_EXECUTED. No new configuration registered, no score or portfolio outcome computed. Round 3 was completed on 2026-12-05, as verified in its published summary, report, exit=0 and log (450 configurations x two assumed lags, 1,350 cumulative, zero stage candidates). Do not rerun it.

## Input and environment

The owner-supplied archive was materialized successfully (198,405,523 bytes). Python 3.13.5 / NumPy 2.3.5. Read only the existing 8 execution paths and the four public-market prefixes in DATA_READINESS_SCOPE_2026-12-06.md. Reconstructed 3,894 execution CSV SHA-256 entries; the manifest matches frozen SHA-256 `5a2e10aaf9528999968dcc44c29be0b97460284467d38ff55ee8814fec9bd36e` exactly using original allowlist prefix order, then lexicographic relative path order within each prefix; digest, two spaces, path, LF. A globally lexically sorted manifest has a different digest; the prefix-order match resolves it. 68 newly prechecked CSVs; aggregate manifest SHA-256 `84a405a701c155e1c3131077eb82ee9173da100eae95d37f32cd24ca89ddf2be` using lexicographically sorted relative paths, same line format. No raw CSV content republished.

## Actual data-only checks

Historical exclusive cutoff 2026-09-01 UTC; for 4h klines use reported close time; for daily open/date-stamped bars add 24h to conservatively represent completion; no receipt-time records verified. Count finite numeric required fields, ordering, duplicate timestamps, and interior missing fixed-grid intervals, not predictive performance.

| Data | Files/assets | Rows per file before cutoff | Interior missing intervals | Duplicate / non-increasing timestamps / invalid numeric rows |
|---|---:|---:|---:|---|
| Bybit 4h OHLCV/turnover |15|7298–8033|0|0 / 0 / 0|
| Bybit settled funding |15|3650–4017|not yet checked for variable settlement intervals|0 / 0 / 0|
| Binance daily premium OHLC |30|1035–1369|0|0 / 0 / 0|
| Binance COIN-M daily basis |5|745–1366|14|0 / 0 / 0|
| Spot daily OHLC |3|1369|0|0 / 0 / 0|

Bybit has exactly the fixed core15 symbol set. No archived Bybit OI CSV was found in the approved Bybit prefix; only klines and funding, so do not describe this as a new OI feed. Spot has BTC, ETH, PAXG only. The 30 premium symbols are in the original 45 execution universe. 4h bars extend through 2026-08-31 20:00 UTC and daily data through 2026-08-31 00:00 UTC on the conservative completion convention. Funding timestamps end 2026-08-31 16:00 UTC.

On the existing 297 unique decision timestamps (168/240/336h calendars have 186/130/93 observations respectively), require 181 consecutive 4h closes (30 days of changes) or 31 consecutive daily closes ending at latest grid time at or before signal time minus lag. Both 24h and 72h assumed delays yielded:

| Data | Raw eligible asset count range | Decisions below 8 assets | Validation minimum (decision >= 2025-01-01) |
|---|---:|---:|---:|
| Bybit 4h |0–15|1/297|15|
| Daily premium |25–30|0/297|30|
| COIN-M basis |0–5|297/297|0|
| Spot |3|297/297|3|

These are raw source-calendar coverage upper bounds, not full execution-eligible counts, and do not prove publication availability. Funding event cadence and cross-exchange aligned quote/base volume unit parity remain to be checked. First Bybit snapshot fails the 30-day window after assumed delay; retain it as unavailable, never fill. COIN-M and spot lack the eight-asset breadth for standalone cross-sectional screens, but could be shared context if a new mechanism is explicitly frozen and assessed; no formula approved yet.

## Decision / limitations

Advance a genuinely new cross-venue dispersion/lead-lag or premium/price-dislocation family only after cross-source alignment, unit and settlement checks, and freeze each mechanism before any outcomes. Prefer fewer genuinely distinct configurations over manufacturing 450 near-duplicates. Archive dates and assumed lags are not point-in-time receipt evidence. No new prospective observation or matched G1/G2 comparator run. The historical archive does not extend past the exclusive cutoff. The shell execution interface failed with ClientError; Python runtime worked for this precheck. Round 4 execution and freeze have not been completed; do not count readiness or report an alpha result. No sealed holdout payload, private account, key or order accessed; no expenditure. Existing prospective arms untouched.