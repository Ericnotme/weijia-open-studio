# Output hotfix — v1.0.3.1

The first v1.0.3 Discovery calculation completed all 450 configurations and wrote the complete `results_450.json`, but the CSV export raised a schema-key error (`validation_weeks` remained after the schema was renamed to moving-block fields). No calculation or metric was changed.

The runner was corrected to emit `validation_blocks` and `validation_block_length`. The JSON output from the completed run is retained and is the source for the Discovery CSV/summary export. The official Validation run will use this corrected runner. SHA-256 of the corrected runner: `4c5c073c936578a19ba6eb639772887fba52ca862a41bbd351f476949124a99c`.
