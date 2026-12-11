"""Rebuild the historical illustrations from two public sources. No wallet access."""
import argparse
import json
import math
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from time import sleep
from urllib.error import URLError
from urllib.request import Request, urlopen

START = date(2018, 2, 1)
CUTOFF = date(2026, 12, 10)
GAPS = {date(2018, 4, i) for i in (14, 15, 16)} | {date(2024, 10, 26)}
HORIZON = 1095
DAY = timedelta(days=1)
FNG = "https://api.alternative.me/fng/?limit=0"
BTC = "https://api.exchange.coinbase.com/products/BTC-USD/candles"
OUTPUT = Path(__file__).with_name("research.js")


def download(url):
    for attempt in range(3):
        try:
            req = Request(url, headers={"User-Agent": "Holdfast-Historical-Replay/1.0"})
            with urlopen(req, timeout=30) as response:
                return json.load(response)
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
            sleep(2 ** attempt)


def candles():
    start = START
    while start <= CUTOFF:
        end = min(start + 290 * DAY, CUTOFF + DAY)
        rows = download(f"{BTC}?start={start}&end={end}&granularity=86400")
        for row in rows:
            if start <= utc_day(row[0]) < end:
                yield row
        start = end
        sleep(0.4)


def utc_day(seconds):
    seconds = int(seconds)
    if seconds % 86400:
        raise ValueError("Expected a UTC midnight timestamp")
    return datetime.fromtimestamp(seconds, timezone.utc).date()


def load(folder):
    if folder:
        source = json.loads((folder / "fng.json").read_text(encoding="utf8"))
        bars = json.loads((folder / "candles.json").read_text(encoding="utf8")).values()
    else:
        source, bars = download(FNG), candles()
    scores, prices = {}, {}
    for row in source["data"]:
        d = utc_day(row["timestamp"])
        if START <= d <= CUTOFF:
            score = int(row["value"])
            if d in scores or not 0 <= score <= 100:
                raise ValueError(f"Bad or duplicate sentiment value at {d}")
            scores[d] = score
    for stamp, low, high, opened, close, _ in bars:
        d = utc_day(stamp)
        if START <= d <= CUTOFF:
            if (d in prices or not 0 < low <= opened <= high
                    or not low <= close <= high or not math.isfinite(high)):
                raise ValueError(f"Bad or duplicate candle at {d}")
            prices[d] = (low, opened, close)
    expected = {START + DAY * i for i in range((CUTOFF - START).days + 1)}
    if set(prices) != expected or expected - set(scores) != GAPS:
        raise ValueError("Input coverage changed. Check the providers before rebuilding.")
    return scores, prices


def episodes(scores):
    previous = None
    for d in sorted(scores):
        if scores[d] <= 10:
            if previous is None or (d - previous).days > 30:
                yield d
            previous = d  # the previous qualifying day, not the previous purchase


def replay(start, prices):
    """Price tuple = (intraday low, open, close). Entry at UTC day zero close."""
    bars = [prices[start + i * DAY] for i in range(HORIZON + 1)]
    entry = bars[0][2]

    def change(price):
        return round(price / entry - 1, 8)

    # An entry-day low could have occurred before entry. Never use it.
    worst = min(range(1, HORIZON + 1), key=lambda i: bars[i][0])
    floor = min(range(HORIZON + 1), key=lambda i: bars[i][2])
    sell = next((i + 1 for i in range(1, HORIZON)
                 if round(100 * bars[i][2]) * 5 <= round(100 * entry) * 3), None)
    points = set(range(0, HORIZON + 1, 7)) | {HORIZON, floor, worst}
    if sell is not None:
        points.update((sell - 1, sell))
    return {
        "date": start.isoformat(), "price": entry, "end": change(bars[-1][2]),
        "worst": change(bars[worst][0]), "worstDay": worst,
        "exit": change(bars[sell][1]) if sell is not None else None, "exitDay": sell,
        "path": [[i, change(bars[i][2])] for i in sorted(points)],
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--local", type=Path, help="Folder with fng.json and candles.json")
    cli.add_argument("--check", action="store_true", help="Compare with research.js without writing")
    options = cli.parse_args()
    scores, prices = load(options.local)
    all_starts = [d for d in scores if d + HORIZON * DAY <= CUTOFF]
    baseline_wins = sum(prices[d + HORIZON * DAY][2] > prices[d][2] for d in all_starts)
    sample = [replay(d, prices) for d in episodes(scores) if d + HORIZON * DAY <= CUTOFF]
    body = ",\n".join(json.dumps(row, separators=(",", ":"), allow_nan=False) for row in sample)
    js = ("// Alternative.me Fear & Greed Index + Coinbase Exchange BTC-USD. See README.md.\n"
          "window.HOLD_HISTORY = [\n" + body + "\n];\n")
    if options.check:
        if OUTPUT.read_text(encoding="utf8") != js:
            raise SystemExit("History differs. Review source revisions and replay rules.")
    else:
        OUTPUT.write_text(js, encoding="utf8")
    print(f"Alternative.me × Coinbase Exchange, through {CUTOFF} UTC")
    print(f"All eligible dates ending above cost: {baseline_wins}/{len(all_starts)}")
    print(f"Completed episodes: {len(sample)}, early sales: "
          f"{sum(row['exit'] is not None for row in sample)}")


if __name__ == "__main__":
    main()
