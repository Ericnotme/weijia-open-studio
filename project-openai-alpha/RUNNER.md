# Runner — v1.0.1

Pure Python standard-library implementation. No third-party packages, network calls, API keys, private endpoints, or exchange credentials.

## Local command

From the root of the extracted `fanbao-alpha-lab` directory:

```bash
python3 project-openai-alpha/src/openai_alpha_v1.py --data-root . --phase discovery --out project-openai-alpha/results/discovery-v1
```

After the discovery result ledger is committed and reviewed, run the unchanged frozen code for historical validation:

```bash
python3 project-openai-alpha/src/openai_alpha_v1.py --data-root . --phase validation --out project-openai-alpha/results/validation-v1
```

The validation phase replays the full history to preserve portfolio state across the Discovery/Validation boundary, but only the preregistered split labels are used for inference. It does not read `data/holdout_sealed/`.

## Bootstrap implementation

The 2,000-draw ISO-week grouped bootstrap matches the project's frozen `weekly_block_bootstrap_b3` semantics for CI and diagnostic p2k. The 10,000-draw extension uses the same block grouping and seed=532 for the p-value entering BH-FDR across M=450. See [Erratum v1.0.1](ERRATA_v1.0.1.md).

## Outputs

- `results_450.csv`: one row per registered configuration.
- `results_450.json`: full split metrics and diagnostic fields.
- `summary.json`: run counts, elapsed time, and isolation flag.

Every registered test remains in the result matrix. Degraded or unavailable configurations receive p=1.0.
