# Negative-Result Meta-Learning v0.1

Date: 2026-12-10. Status: retrospective exploratory research only. No orders, signal publication, sealed holdout use, or changes to existing prospective shadow, Round 4a registration, original gates, or histories.

## Question

Can prior failed research experiments improve the allocation of a fixed later research budget? The target is not predicting prices or reviving rejected factors. It is learning which *research configurations* are less likely to waste further evaluation effort, relative to simple alternatives.

## Canonical observations

Use the 900 common-evaluator rows (C01–C60) from Round 2, then append the 450 distinct Round 3 primary (24h assumed lag) rows (C61–C90). Each factor definition has 15 correlated variants. Do not append the duplicate original Round 1 results, the invalidated pilot, the 72h stress scenarios, cocktail combinations, or unfinished Round 4a configurations. Join canonical identifiers to frozen registries/matrices; input file hashes identify exact source versions.

A row is not a positive classification example merely because its raw p, historical return, or Sharpe looks attractive. All 1,350 registered primary configurations failed the stage gate. A supervised classifier of genuine stage success is therefore not identifiable from these data. Validation status is separate: DEGRADED is unavailable, not a zero or negative return.

## Exploratory surrogate and temporal order

The first evaluation simulates research-order transfer from C01–C30 to C31–C60, and the second from C01–C60 to C61–C90. These are *hypothesis-round* holdouts, not calendar-time holdouts: all rounds reused historical market windows and later hypotheses were designed adaptively. Round 3 changes both mechanism inputs and universe definitions. Report both holdouts regardless of whether the model wins.

Fit a fixed, regularized, simple meta-model using only discovery-side metrics, with all preprocessing fitted on prior rounds; predict validation Sharpe on prior OK paired rows. Factor definitions get equal training weight rather than rewarding their repeated variants. Do not use validation quantities, cumulative q-values, full-period drawdown, negative-year count, or degradation timestamps as predictive features. Compare against the unlearned discovery-Sharpe baseline and all definitions. Aggregate predictions across all registered configurations to prioritize entire definitions (not individual variants), selecting the top 6 of 30. Selection must precede access to validation outcome/status; summarize total selected configurations, usable validation coverage, conditional positive net, positive-net count divided by all selected configurations, and factor-balanced valid validation Sharpe. This is a descriptive proxy, not a trading strategy and not proof of statistical significance. No model/hyperparameter choice based on results; any revision is a new version.

Failure diagnostics: distinguish missingness, sign instability, inference gate, and cost/risk failures. Do not infer that missingness is caused by weak economic ideas. Report the original gates unchanged.

## Prospective validation is required before any use

After the current frozen cohort is complete or independently evaluated, preregister a NEW research-allocation experiment on future, timestamped observations: compare a frozen meta ranker vs a stratified random benchmark with equal research budgets, same mechanism breadth, same data readiness gates, same execution assumptions and original success gates. Log all allocated hypotheses, including unavailable, rejected and inconclusive results. Retain a fixed exploration budget (at least 30%) for genuinely novel mechanisms; never suppress an entire family because of correlated historical misses. Test only against pre-specified outcome/coverage metrics, retain failures, and do not reopen the existing sealed holdout. The existing shadow arms, their schedule and success criteria are unaffected.

Nothing in this project implies improved future returns, tradable alpha, A-share validity, or superiority over Gemini. The source data here are historical crypto derivatives.
