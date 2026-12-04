# Runner — v1.0.3

Pure Python standard-library runner. No network calls, API keys, exchange credentials, private endpoints, or order placement.

## Commands

From the root of the extracted `fanbao-alpha-lab` data directory:

```bash
python3 project-openai-alpha/src/openai_alpha_v1.py --data-root . --phase discovery --out project-openai-alpha/results/v1.0.3/discovery
```

After the complete Discovery output is committed and checked:

```bash
python3 project-openai-alpha/src/openai_alpha_v1.py --data-root . --phase validation --out project-openai-alpha/results/v1.0.3/validation
```

The Validation phase replays the same frozen schedule from 2023 to preserve portfolio state, then calculates the Discovery and Validation split metrics separately. It never reads `data/holdout_sealed/`.

## Statistical method

- Non-circular moving-block bootstrap on chronologically consecutive strategy-period returns.
- Fixed block lengths: 4 observations for 168h, 3 for 240h, 2 for 336h.
- 2,000 draws for percentile CI; 10,000 draws for the null-centred one-sided p-value used in BH-FDR.
- BH correction includes all 450 registered configurations. Unavailable/degraded tests remain p=1.0.
- A block may not cross a missing scheduled holding-period observation.

See [Erratum v1.0.3](ERRATA_v1.0.3.md). The v1.0.2 outputs are superseded.
