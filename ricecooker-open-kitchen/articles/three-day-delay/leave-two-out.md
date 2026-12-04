# This backtest stayed positive in all 861 leave-two-out checks. When was the signal actually available?

Weijia Xian · December 4, 2026

Two numbers in an early draft of my backtest audit came from the same 42 rows. The first two periods contributed **11.10%** of the net sum. The two *best* periods contributed **44.35%**. I had described the latter as “the first two.” Fixing one word raised a better question. Could any pair of observations account for the entire positive result?

I checked all 861 ways of removing two periods. Every remaining sum was positive. Yet I still cannot establish when the inputs would have been available to someone running the strategy at the time.

## What the 42 rows tell us

The [public ledger, pinned to the version used here](https://github.com/Ericnotme/weijia-open-studio/blob/da0a9173f55569b954f6f6b9ba3e9972dad070f6/ricecooker-open-kitchen/data/c2-oos-periods.csv) contains 42 historical, out-of-sample, two-week observations for one crypto-market research candidate, dated January 14, 2025 through August 11, 2026. Each row gives a period entry date and a simulated net result in basis points (100 bp = one percentage point). The source model included assumptions for fees, slippage and funding. I add the row values throughout. A compounded wealth curve or actual account return would require a different calculation.

| Observations removed | Rows left | Sum of remaining net results |
|---|---:|---:|
| None | 42 | +3,283.59 bp |
| Earliest two, by date | 40 | +2,918.97 bp |
| Best two, by result | 40 | +1,827.17 bp |
| Best seven | 35 | +160.98 bp |
| Best eight | 34 | −116.13 bp |

The biggest contributions came from November 4 and September 23, 2025, in that order. Removing them gives the smallest sum attainable by dropping any two rows. Seven deletions cannot erase the positive sum. Eight can, if I choose the winners after seeing the results. This measures how concentrated the historical result was. In particular, the 861 overlapping subsets provide **one sensitivity check** on the same data. Treating them as 861 independent successes would wildly overstate the evidence.

## The missing clock

The [research audit](../04-three-days.md) identified a different weakness. Across 12,600 relevant input records, none contained the precise publication-time field the study needed. A database can tell me which day a number describes while leaving open when a researcher could first have downloaded it.

The original report put the 95% interval for the mean net result at **+12.73 to +149.65 bp per period**. When the researchers assumed the affected data arrived three days later, the interval became **−12.70 to +119.20 bp**. Three days was a stress assumption. The actual lag remains unknown. These intervals come from the report. The public ledger lets a reader reproduce the deletion arithmetic above, but reconstructing the delayed simulation would require the point-in-time inputs.

What I would change before the next run is the data collection. I would preserve both the date each observation describes and a receipt showing the earliest time my system actually saw it. Removing rows can tell me how much a backtest owes to its winners. It cannot recover a missing receipt.

## Reproduce the deletion audit

Save the following as `audit.py` and run `python3 audit.py`. It downloads the pinned CSV. To use a local copy, run `python3 audit.py periods.csv`. Both paths verify the same file before calculating.

```python
import csv
import hashlib
import io
import sys
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from urllib.request import urlopen

url = (
    "https://raw.githubusercontent.com/Ericnotme/weijia-open-studio/"
    "da0a9173f55569b954f6f6b9ba3e9972dad070f6/"
    "ricecooker-open-kitchen/data/c2-oos-periods.csv"
)
if len(sys.argv) > 1:
    data = Path(sys.argv[1]).read_bytes()
else:
    with urlopen(url, timeout=20) as response:
        data = response.read()
if hashlib.sha256(data).hexdigest() != "9f99d394b8a25949676c5d530dbe5c50c91caf153e7d2135d1d0258385facaef":
    raise ValueError("Input differs from the published ledger")

rows = sorted(csv.DictReader(io.StringIO(data.decode())), key=lambda row: row["entry_date_utc"])
values = [Decimal(row["net_bp_ledger_rounded"]) for row in rows]
total = sum(values)
best = sorted(values, reverse=True)
pairs = [total - a - b for a, b in combinations(values, 2)]

print(f"All {len(values)} rows: {total:+.2f} bp")
for label, removed in [("Earliest two", values[:2]), ("Best two", best[:2]),
                       ("Best seven", best[:7]), ("Best eight", best[:8])]:
    print(f"{label}: remaining {total - sum(removed):+.2f} bp, "
          f"removed share {100 * sum(removed) / total:.2f}%")
print(f"Positive after deleting a pair: {sum(v > 0 for v in pairs)} of {len(pairs)}")
```

[Full illustrated research narrative in Chinese](README.md) · [Correction history](../../audit/2026-12-04.md)

*I chose the research question and supplied the underlying research archive. AI assisted with drafting and code. The calculations above were checked against the public ledger. The underlying factor formula remains private.*

[Contact Weijia Xian or post a correction](https://github.com/Ericnotme/weijia-open-studio/issues/6) · [Author profile and private contact options](https://github.com/Ericnotme)
