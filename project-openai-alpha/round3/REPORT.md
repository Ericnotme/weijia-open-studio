# Round 3 results — configurations 901–1350 (2026-12-05)

**Zero stage candidates.** All 450 new registered positioning-structure configurations were evaluated under 24h and 72h assumed data-availability delays. Both scenarios are retained; 900 scenario rows are not 900 new hypotheses. Total registered historical budget is now 1,350 configurations. No sealed holdout used; no trades; no evidence of superiority to the Gemini candidates.

| Lag / split | Registered | Valid | Degraded | Positive net | CI lower > 0 | Raw p < .05 | BH q min (450) | BH q <= .10 | BY passes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 24h discovery |450|450|0|172|6|11|0.97412245|0|0|
| 24h validation |450|361|89|138|16|24|0.49497525|0|0|
| 72h discovery |450|450|0|126|2|6|0.98890942|0|0|
| 72h validation |450|360|90|131|22|25|0.39935503|0|0|

Cumulative primary historical BH over 1350 p-values: discovery minimum q=0.99990001; validation q=1.0; zero BH or BY passes in either split. Previous 900 results are unchanged; their 10,000-draw p resolution differs from the new 20,000-draw resolution. This cumulative comparison is descriptive because search was adaptive. Degraded rows remain in the denominator with p=1, not imputed or treated as negative observed returns.

Illustrative raw historical result, NOT a candidate or recommendation: C62_H336_M01_CORE15 (24h lag) had compounded discovery return +38.71%, validation +95.76%, validation annualized Sharpe 1.931, validation sampled-period drawdown 18.05%, discovery raw p=0.145743, validation raw p=0.003800, round-specific q=0.974122 and 0.494975 respectively, and cumulative validation q=1.0. It fails inference and risk gates. No selection, retuning, or superiority assertion is warranted. Identical/nested mechanism configurations and reused samples do not constitute independent evidence.

## Audit

The data-only input check matched all 3,894 execution CSV paths/hashes to the earlier frozen manifest, plus 30 positioning CSVs. In each lag, 297 scheduled signal snapshots had 25–30 eligible assets in the full metrics pool. Per-universe/per-factor availability and portfolio-path degradation are retained in the result rows. 24/72h availability lags are assumptions, not evidence of point-in-time historical receipt. Dates at/after 2026-09-01 excluded from historical signals; sealed holdout unread. A first attempt exceeded the single-call execution limit after 300 primary configurations; no complete output was produced. Before rerun, the numerical acceleration was registered; four synthetic equivalence checks matched p-values exactly and CI within 1e-12. Completed accelerated run exited 0 in approximately 31.93 seconds. The same factor definitions, calendars, risk, costs, data and gate were used. Results are local computations, not independent replication. The report and input hashes preserve the limitations of the original evaluator.

## Reproduction

Use the existing verified source data root and source_sha256sums.txt, along with the positioning manifest in this directory and exact prior Round 2 CSV. NumPy 2.3.5 is required for the accelerated wrapper. From this directory:

```sh
python fast_runner_v3.py --data /path/to/verified_data_root --source-manifest /path/to/source_sha256sums.txt --metrics-manifest metrics_sha256sums.txt --old-results ../round2/outputs/all900/results.csv --out round3_outputs
```

Output files are published under outputs/; the original local directory name round3_outputs/ in ROUND3_SHA256SUMS.txt corresponds to outputs/. The published file blobs match the original local bytes. See [registered protocol](PROTOCOL.md), [implementation freeze](IMPLEMENTATION_FREEZE.md), [execution erratum](EXECUTION_ERRATUM.md), [all 900 scenario rows](outputs/results.csv), [cumulative 1350 primary p/q ledger](outputs/cumulative_p_q.csv), [summary](outputs/summary.json), [checksums](ROUND3_SHA256SUMS.txt). Round 4 must be registered only after verifying new data/novel mechanisms, without changing past rules. Existing prospective cohort remains unchanged. A genuine superior factor has not been established.
