"""Read local deidentified copies and compare them to the public aggregates. No network or writes."""
import argparse
import csv
import re
import subprocess
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal as D
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
CENT = D("0.01")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def excel_rows(path):
    from openpyxl import load_workbook
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        values = iter(book["Records"].values)
        keys = next(values)
        for row in values:
            yield dict(zip(keys, row))
    finally:
        book.close()


def verify(inputs):
    cash = defaultdict(D)
    events = defaultdict(D)
    transaction_ids = set()
    count = Counter()
    for r in excel_rows(inputs / "cashflows_2022_deidentified.xlsx"):
        key = (r["Asset"], r["Type"], r["Transaction ID"])
        require(key not in transaction_ids, "Duplicate cashflow identifier")
        transaction_ids.add(key)
        kind, asset = r["Type"], r["Asset"]
        count[kind, asset] += 1
        if kind == "TRANSFER":
            continue
        require(kind in {"REALIZED_PNL", "COMMISSION", "FUNDING_FEE"}, "Unknown cashflow")
        amount = D(str(r["Amount"]))
        cash[r["Time"].strftime("%Y-%m"), kind, asset] += amount
        if asset == "USDT":
            events[r["Time"]] += amount

    fills = defaultdict(D)
    orders = defaultdict(lambda: [D(0), D(0)])
    trade_ids = set()
    for r in excel_rows(inputs / "trades_2022_deidentified.xlsx"):
        key = (r["Symbol"], r["Trade ID"])
        require(key not in trade_ids, "Duplicate fill identifier")
        trade_ids.add(key)
        month = r["Time"].strftime("%Y-%m")
        fee, unit = r["Fee"].split()
        fills[month, "COMMISSION", unit] -= D(fee)
        fills[month, "REALIZED_PNL", "USDT"] += D(str(r["Realized Profit"]).split()[0])
        order = orders[r["Order ID"]]
        order[0] += D(str(r["Quantity"]))
        order[1] += D(str(r["Amount"]))
    fields = [("realized_gross_usdt", "REALIZED_PNL", "USDT"), ("commission_usdt", "COMMISSION", "USDT"),
              ("recorded_funding_usdt", "FUNDING_FEE", "USDT"), ("recorded_commission_bnb", "COMMISSION", "BNB")]
    daily = {}
    cumulative = D(0)
    high = low = None
    for when, amount in sorted(events.items()):
        cumulative += amount
        daily[when.date()] = cumulative
        if high is None or cumulative > high:
            high = low = cumulative
        low = min(low, cumulative)
    monthly = rows(ROOT / "data/2022-monthly.csv")
    for r in monthly:
        m = r["month"]
        observed = any(day.isoformat().startswith(m) for day in daily)
        require(observed == (r["pnl_records_present"] == "true"), "Month coverage")
        for col, kind, asset in fields:
            actual = cash[m, kind, asset]
            if col != "recorded_funding_usdt":
                require(fills[m, kind, asset] == actual, "Trade/cash cross-check")
            require(D(r[col] or 0) == actual and bool(r[col]) == observed, "Monthly amount or missing value")
        net = sum(cash[m, kind, "USDT"] for kind in ("REALIZED_PNL", "COMMISSION", "FUNDING_FEE"))
        require(D(r["recorded_net_realized_usdt"] or 0) == net, "Monthly net")
    published = {date.fromisoformat(r["date_utc8"]): D(r["cumulative_recorded_net_realized_usdt"]) for r in rows(ROOT / "data/2022-daily.csv")}
    require({k: v.quantize(CENT) for k, v in daily.items()} == published, "Daily curve")
    require((high-low).quantize(CENT) == D("41730.39") and high.quantize(CENT) == D("42468.84") and low.quantize(CENT) == D("738.45"), "Post-peak trough")
    svg = ElementTree.parse(ROOT / "charts/2022-recorded-pnl.svg")
    segments = svg.findall(".//{http://www.w3.org/2000/svg}polyline")
    require(len(segments) == 2, "Expected discontinuity")
    split = [[d for d in sorted(published) if (d.month <= 8) == early] for early in (True, False)]
    for segment, dates in zip(segments, split):
        pts = [tuple(map(float, p.split(","))) for p in segment.attrib["points"].split()]
        require(len(pts) == len(dates), "Point count")
        for day, (x, y) in zip(dates, pts):
            ex = 62 + 812 * (day-date(2022, 1, 1)).days / 364
            ey = 331.5 - 0.0059 * float(published[day])
            require(max(abs(x-ex), abs(y-ey)) <= 0.051, "Plotted point differs from CSV")

    text = subprocess.check_output(["pdftotext", "-layout", str(inputs / "orders_2022_redacted.pdf"), "-"], text=True)
    status = Counter()
    matched = set()
    for line in text.splitlines():
        pattern = re.search(r"\b(O\d+)\b.*?\b(BUY|SELL)\s+(.*?)\s+(FILLED|CANCELED|EXPIRED)\b", line)
        if not pattern:
            continue
        oid, _, numbers, state = pattern.groups()
        status[state] += 1
        if state == "FILLED":
            require(oid in orders and oid not in matched, "Filled order mapping")
            _, avg, _, qty, quote, _ = map(D, numbers.split())
            q, a = orders[oid]
            require(q == qty and abs(a-quote) <= D("0.000000011") and abs(a/q-avg) <= D("0.000000011"), "Filled order quantity, quote or VWAP")
            matched.add(oid)
    require(status == {"FILLED": 285, "CANCELED": 209, "EXPIRED": 43} and matched == set(orders), "Order universe")
    require((len(trade_ids), len(transaction_ids), len(daily)) == (10232, 15578, 120), "Record counts")
    print(f"PASS — {len(trade_ids)} fills, {len(transaction_ids)} cashflows, {sum(status.values())} orders; 285 filled orders matched; 120 daily totals and SVG coordinates; net {cumulative:.8f} USDT.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    verify(parser.parse_args().inputs)
