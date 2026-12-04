# Pilot invalidation record

Two preliminary implementation attempts were run and excluded from all research claims:

- **Pilot 1:** used circular fixed-length blocks instead of the frozen ISO-week grouped bootstrap; also required every intermediate hourly candle to be present. Invalid.
- **Pilot 2 / v1.0.1:** used the correct ISO-week bootstrap but estimated expected funding events from the median funding interval. This falsely degraded 89 configurations when funding intervals transitioned between 8h and 4h. Invalid.

No pilot returns or p-values are used for candidate selection. No factor formula, direction, horizon, universe, cost assumption, or stage gate was changed after these pilots. The v1.0.2 runner handles interval transitions using mean declared intervals plus an adjacent-gap check.

Only the official v1.0.2 Discovery rerun is eligible for publication. Historical Validation has not been evaluated in this project. `data/holdout_sealed/` has not been read.
