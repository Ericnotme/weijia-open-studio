# Preliminary pilot invalidation record

A preliminary Discovery-only implementation pilot was executed after the v1.0 protocol commit. It is excluded from all research claims and will not be used to select, modify, or remove any factor.

Reasons:
- It did not reproduce the frozen ISO-week grouped bootstrap implementation.
- It required every intermediate hourly bar to be present, although only entry/exit opens and funding-settlement marks are required for the open-to-open return calculation.
- Its 2,000-draw p-value resolution was insufficient for ordinary BH-FDR over 450 configurations.

The pilot's coarse run summary was 450 configurations attempted, 361 returned a preliminary result and 89 were marked degraded under the over-strict data rule. These counts are not official discovery results. Its return/p-value table is not published and must not be cited.

No 2025–2026 validation metrics were calculated in the pilot. The sealed holdout directory was not read. The candidate registry, test matrix, formula directions, horizons, universe definitions, cost assumptions, and stage gates remain unchanged.
