# Runner — v1.0.2

Pure Python 3.9 standard-library implementation. No third-party packages, network calls, API keys, private endpoints, or exchange credentials.

From the root of the extracted `fanbao-alpha-lab` directory:

```bash
python3 project-openai-alpha/src/openai_alpha_v1.py --data-root . --phase discovery --out project-openai-alpha/results/discovery-v1
```

Only after the Discovery ledger is committed:

```bash
python3 project-openai-alpha/src/openai_alpha_v1.py --data-root . --phase validation --out project-openai-alpha/results/validation-v1
```

The validation phase replays earlier periods to preserve portfolio state, but split labels are frozen. It does not read `data/holdout_sealed/`.

## Bootstrap

The runner matches the existing `weekly_block_bootstrap_b3` ISO-week grouping for the 2,000-draw CI and diagnostic p2k. It uses 10,000 draws with the same ISO-week grouping and seed=532 for the p-value entering BH-FDR across M=450. See [Erratum v1.0.1](ERRATA_v1.0.1.md) and [Erratum v1.0.2](ERRATA_v1.0.2.md).

## Outputs

- `results_450.csv`: one row per registered configuration.
- `results_450.json`: full split metrics and diagnostic fields.
- `summary.json`: run counts, elapsed time, and isolation flag.

Every registered test remains in the result matrix. Degraded or unavailable configurations receive p=1.0.
