# Round 2 / COCKTAIL — results, 2026-12-04

**No stage candidate passed.** All 900 single-factor configurations (60 registered factor definitions × three horizons × five universe views) and all 18 separately registered COCKTAIL combinations have been evaluated. These are exploratory historical simulations, not independent fresh validation or actual trading. Original Round 1 v1.0.3.1 files are preserved verbatim. The old 450 were replayed in the amended common evaluator; the additional 450 were designed after seeing Round 1, so joint BH is descriptive, not a guarantee of ex-ante error control. The sealed holdout was not used.

| Family / split | Registered | Valid | Degraded | Positive net among valid | CI low > 0 | Raw p < .05 | BH q <= .10 | Minimum BH q |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original 450, published Discovery |450|450|0|174|10|13|0|0.92854|
| Original 450, published Validation |450|181|269|72|3|9|0|1.00000|
| Common replay 900, Discovery |900|900|0|326|15|20|0|0.9773216|
| Common replay 900, Validation |900|368|532|157|5|20|0|1.00000|
| COCKTAIL 18, Discovery |18|18|0|18|6|6|6|0.0562444|
| COCKTAIL 18, Validation |18|18|0|9|0|0|0|0.8169547|

Replayed original 450: Discovery 176 positive, 14 CI-low positive, 18 raw p<.05; Validation 187 valid, 263 degraded, 73 positive, 3 CI-low positive, 8 raw p<.05. Additional 450: Discovery 150 positive, 1 CI-low positive, 2 raw p<.05; Validation 181 valid, 269 degraded, 84 positive, 2 CI-low positive, 12 raw p<.05. No pass in either separate round BH family. No pass on BY sensitivity. All 918 rows preserved, not only the best results.

COCKTAIL comparison examples (validation, descriptive and not multiplicity-corrected selection): 240h TOP15 equal allocation +5.87%, inverse-vol +15.21%, correlation-penalized +21.23%. CORRPEN8 paired mean difference vs EQ5 +23.61 bp per common holding period (59 periods); full cocktail family validation min q=0.817, no positive CI lower bound, no candidate. 168h CORE15 all three allocations negative. Do not select a strategy based on these examples.

Audit: runner hash was committed before outcome calculations; initial data-only precheck aborted because observed funding timestamp jitter reached 29ms; registered erratum tolerance 30ms before rerun. Normalized 64,956 unique funding timestamps, no conflicts. Funding gaps still degrade configurations, no imputation. Amendments to ties, cost-specific drift, BTC benchmark, and full drawdown explain changes vs published first round. Some old/new configurations use correlated economic mechanisms and overlapping samples. All output is produced by the local runner, not independently replicated. Historical results do not authorize trading or prove persistent alpha. Portfolio stress results and missing data statuses are in the CSV; sampled-period drawdown is not intraperiod drawdown. Legacy evaluator and data provenance are retained. Input data manifest of 3,894 public-market CSVs has SHA256 5a2e10aaf9528999968dcc44c29be0b97460284467d38ff55ee8814fec9bd36e; raw source archive and proprietary Gemini formula files are not redistributed. No private account data or positions.

## Files

- [900 exact output rows](outputs/all900/results.csv) · [summary](outputs/all900/summary.json)
- [18 exact combination rows](outputs/cocktail/results.csv) · [summary](outputs/cocktail/summary.json) · [paired comparisons](outputs/cocktail/paired_vs_equal.json)
- [Runner](runner_v2.py) · [legacy runner](legacy_v1.py) · [run manifest](outputs/run_manifest.json) · [run log](run.log) · [failed precheck](precheck_failed.log)
- [Protocol and registry](../next/EXPANSION_900.md) · [COCKTAIL](../next/COCKTAIL_PROTOCOL.md) · [Shadow](../next/SHADOW_PROTOCOL.md)

To reproduce with the matching allowlisted data tree and original per-file SHA-256 manifest:
```sh
python runner_v2.py --data /path/to/verified_data_root --manifest /path/to/source_sha256sums.txt --out ./replay --phase all
```

Prospective Shadow has been registered and a daily monitoring task set up; no forward observations or verified operational signals yet. It is not a live trading service.
