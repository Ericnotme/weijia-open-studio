# PROJECT OPENAI ALPHA — Pre-registration v1.0

**Title:** One Human, Two Superintelligences: The Alpha Search  
**Freeze:** 2026-12-04 09:40 UTC, before the first discovery run  
**Independent hypothesis generator:** GPT-6.2 (OpenAI)  
**Comparator archive:** Gemini 4 Neon High, as identified by the project owner  
**Repository:** https://github.com/Ericnotme/weijia-open-studio/tree/project-openai-alpha-v1

## 1. Question and target

Can a separately generated set of market-microstructure and funding-dynamics hypotheses produce robust cross-sectional research candidates? Target: up to three stage candidates. This is not a quota: zero candidates is an acceptable result.

## 2. Frozen budget

Exactly **450 configurations**: 30 frozen factor families (C01–C30) × 3 holding horizons (168h, 240h, 336h) × 5 universe views (U01–U05). The complete matrix is in `test_matrix.csv`.

No extra horizons, directions, thresholds, formula variants, universe variants, or post-result tuning. Failed, invalid, or unavailable configurations remain in the 450-test family and receive p=1.0 for multiplicity correction; they are never silently dropped. Changes require a new preregistration version and new disclosed test budget.

## 3. Data and hard isolation

Source: user-provided `fanbao-alpha-lab_副本.zip`, SHA-256 `859519c085586ad31a0071e6ffa613805a834b0bcc2b3524cc198823b9698ad2`, 198,405,523 bytes. The archive contains 4,695 project files excluding macOS metadata.

Permitted data only:
- `data/history_2023_2025/universe_15/um_klines_1h/` and `um_funding/`
- `data/explore/universe_15/um_klines_1h/` and `um_funding/`
- `data/val/universe_15/um_klines_1h/` and `um_funding/`
- `data/universe_45_extra/um_klines_1h/` and `um_funding/`

Never read, list contents, hash, or otherwise inspect `data/holdout_sealed/`. Do not modify `evaluator/`, `reference_gate/`, historical reports, or frozen strategy modules. No network, API keys, private endpoints, exchange accounts, or order/position APIs.

The fixed 45-asset research pool is itself pre-selected. Dynamic liquidity ranking avoids look-ahead within the pool but cannot remove selection/survivorship bias in the original choice of 45 assets. Conclusions are limited to this pool.

## 4. Time splits

- Discovery: 2023-01-01 through 2024-12-31 UTC; include a trade only if `exit_ts <= 2025-01-01 00:00 UTC`.
- Historical validation: 2025-01-01 through 2026-08-31 UTC; include a trade only if `entry_ts >= 2025-01-01 00:00 UTC`.
- A bridge trade with `entry_ts < cutoff < exit_ts` is excluded from both split summaries while portfolio state continues through the bridge.
- No data from 2026-09 onward is used.

**Independence caveat:** the archive and parts of the 2025–2026 history were examined in earlier Gemini-led research. GPT's hypothesis generation is separate, but this is not a pristine blind historical holdout relative to all previous research. Any stage candidate must be evaluated prospectively using only data published after 2026-12-04. Historical validation is not live performance.

## 5. Candidate generation

All 30 exact definitions, directions, lookbacks, and required fields are frozen in `candidate_registry.csv`. High score always means long; low score always means short. No direction reversal or formula changes are permitted.

- Signals use only information available at or before the 1h signal bar close.
- Fixed lookbacks are only those specified in the registry (168h and/or 720h); no lookback grid.
- At least 720 consecutive gap-free hourly bars are required for an asset to enter a signal universe.
- Missing factor values are excluded only for that timestamp; fewer than 8 usable assets makes that configuration-period unavailable, not zero.
- Market-share factors use the then-eligible 45-asset pool as denominator, regardless of portfolio universe view.
- Funding factors require at least 90% of expected settlements in the trailing 720h; otherwise unavailable.

## 6. Universe views

At each signal time, select only assets with 720 consecutive gap-free bars. Liquidity ranking uses trailing 720h quote volume:
- U01_CORE15: fixed original 15-asset universe.
- U02_TOP15: dynamic top 15 of the fixed 45-pool.
- U03_TOP30: dynamic top 30.
- U04_TOP45: all eligible assets in the fixed 45-pool.
- U05_ALT43: dynamic top 43 after excluding BTC and ETH.

No future constituents or future liquidity data.

## 7. Execution and portfolio

- Signal: close of 1h bar t.
- Entry: open of bar t+1.
- Exit: open of bar t+1+H, H ∈ {168,240,336}.
- Rebalance interval equals H; no overlapping positions within a configuration.
- Cross-sectional score → centered rank → inverse 168h realized volatility. Positive and negative legs separately normalized to +1.0 and -1.0 single-side notional.
- Add an ex-ante BTC hedge using trailing-168h OLS beta; normalize gross exposure to 2.0 after hedge.
- No volatility targeting, stop tuning, leverage search, or weight optimization.

## 8. Costs and funding

- Taker fee: 5bp per side.
- Main slippage: 7bp per side.
- Stress slippage: 0, 3, and 15bp per side.
- Charge costs on realized turnover: sum absolute changes from previous drifted weights to new target weights, including the BTC hedge.
- Include actual funding events in (entry,exit]. Positive funding is paid by longs and received by shorts; mark event notional using the bar open at the settlement timestamp or the last open at/before it.
- Missing required price/funding data marks the period degraded; never silently zero-fill. The test remains in the family with p=1.0 if coverage is insufficient.

## 9. Statistical protocol

For all 450 configurations, separately report Discovery and Historical Validation:
- number of valid periods; net/gross cumulative return; mean period return; annualized Sharpe; max drawdown; turnover; realized BTC beta; funding contribution; 0/3/7/15bp results; top-two positive-period contribution.
- ISO contiguous block bootstrap, seed=532, 2,000 replicates. Fixed block duration ≈4 weeks: 4 observations for 168h, 3 for 240h, 2 for 336h.
- 95% percentile interval for mean net period return.
- one-sided null-centred block-bootstrap p-value for positive mean.
- Benjamini–Hochberg FDR across the **entire 450-test family**, separately for Discovery and Validation. Invalid/unavailable tests receive p=1.0.

## 10. Stage-candidate gate

Label `PASS_STAGE_CANDIDATE` only if all conditions hold:
1. ≥30 valid periods in both splits.
2. Positive net cumulative return in both splits.
3. 95% block-bootstrap CI lower bound >0 in both splits.
4. Full-family BH-FDR q≤0.10 in both splits.
5. Validation max drawdown ≤15%; full-period max drawdown ≤20%.
6. Absolute realized BTC beta ≤0.20 in Validation.
7. Validation cumulative net return remains positive at 15bp/side slippage.
8. Top two positive periods contribute ≤40% of total positive-period profits.
9. No more than one negative calendar year.
10. Data/funding coverage checks pass.

A stage candidate is not a validated alpha, not a live strategy, and not an investment recommendation. Do not force three passes.

## 11. Prospective shadow and cocktail stage

Candidates must be frozen with code hash before prospective shadow evaluation. Shadow mode is read-only; no credentials, orders, or copy trading. Prospective evaluation begins no earlier than 2026-12-04; its minimum duration/sample size will be separately preregistered before the first observation.

The user's cocktail/ensemble idea is a separate next-stage hypothesis. It is excluded from the 450 single-factor family. After these results are frozen, a separate protocol must be committed before any combination test, with equal-weight baseline, walk-forward-only weight estimation, correlation constraints, and its own multiple-testing family.

## 12. Comparator fairness and audit

Gemini's previous archive reports 169 main configurations and three stage-level candidates. GPT's 450 tests are a different and larger family; raw pass counts are not directly comparable. Compare yield per 100 tests, full-family FDR-adjusted passes, 15bp robustness, and prospective shadow performance.

Protocol v1.0 and the complete 450-row matrix are committed before discovery. Publish every failure. Corrections are append-only and dated; never silently overwrite historical results.
