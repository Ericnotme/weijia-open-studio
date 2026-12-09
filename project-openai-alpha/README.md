# Project OpenAI Alpha

**One Human, Two Superintelligences: The Alpha Search**  
GPT-6.2 vs Gemini 4 Neon High — preregistered search for cross-sectional research candidates.

This is a research experiment, not a trading service. No signals, capital raising, copy trading, or performance promises.

- [Frozen protocol v1.0](PREREGISTRATION_v1.md)
- [Erratum v1.0.3](ERRATA_v1.0.3.md)
- [30-factor registry](candidate_registry.csv)
- [All 450 registered configurations](test_matrix.csv)
- [v1.0.3 runner](src/openai_alpha_v1.py)
- [Runner instructions](RUNNER.md)
- [Source-data manifest](SOURCE_DATA_MANIFEST.json)
- [Results status and audit trail](RESULTS_STATUS.md)

The fixed budget is 30 factor families × 3 holding horizons × 5 universe views = 450 configurations. The family is frozen before discovery. Failures and unavailable tests remain in the ledger.

**Audit note:** v1.0.2 result files are preserved but superseded after a bootstrap implementation mismatch was discovered. Corrected v1.0.3 results will be published separately.

**Independence caveat:** GPT's hypothesis generation is separate from Gemini's earlier work, but the archive and 2025–2026 history have been examined in previous Gemini-led research. This is not a pristine blind holdout. Any candidate requires prospective shadow evaluation on data published after 2026-12-04.

The raw data archive is not redistributed. Only protocol, derived results, audit metadata, and code are published.


## Latest result

- [Discovery Round 1 — v1.0.3](results/v1.0.3/discovery/DISCOVERY_REPORT.md)
- [All 450 Discovery results (CSV)](results/v1.0.3/discovery/results_450.csv)
- [Discovery summary chart](results/v1.0.3/discovery/discovery-summary.svg)

- [Historical Validation Round 1 — v1.0.3](results/v1.0.3/validation/VALIDATION_REPORT.md)
- [All 450 Validation results (CSV)](results/v1.0.3/validation/results_450.csv)
- [Validation summary chart](results/v1.0.3/validation/validation-summary.svg)

## Round 2 registrations — 2026-12-04

- [Round 1 public result (Chinese)](ROUND1_PUBLIC_RESULT_CN.md)
- [Project COCKTAIL (18 fixed configurations)](next/COCKTAIL_PROTOCOL.md)
- [Prospective Shadow (registered, not yet operational)](next/SHADOW_PROTOCOL.md)
- [Expansion to 900 configurations](next/EXPANSION_900.md) · [full registry matrix](next/matrix_900.csv)

Results of Round 1 are preserved verbatim. These registrations are exploratory extensions, not new results.

## Round 2 — historical run completed

**900 configurations + 18 COCKTAIL combinations; zero stage candidates in both families.** [Full report](round2/REPORT.md) · [all 900 raw rows](round2/outputs/all900/results.csv) · [all 18 cocktail rows](round2/outputs/cocktail/results.csv). Round 1 original results remain unchanged. Shadow remains registered/readiness monitoring only; 0 new observations.

## Round 3 — historical run completed (2026-12-05)

**1,350 cumulative configurations; zero stage candidates.** The 450 new positioning-structure configurations were evaluated at both registered 24h and 72h assumed availability lags. [Protocol](round3/PROTOCOL.md) · [report](round3/REPORT.md) · [all scenario rows](round3/outputs/results.csv) · [cumulative p/q ledger](round3/outputs/cumulative_p_q.csv). Primary validation: 361 valid and 89 degraded. No new forward observations or claim of superiority.
