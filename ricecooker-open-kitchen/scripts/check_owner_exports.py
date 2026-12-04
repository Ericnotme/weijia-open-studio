"""Local-only cross-check. Prints aggregate results. Inputs never leave the computer."""
import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path

import fitz
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["realized_gross_usdt", "commission_usdt", "recorded_funding_usdt",
          "recorded_net_realized_usdt", "recorded_commission_bnb"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_statement(path):
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        sheet = book.active
        sheet.reset_dimensions()
        stream = iter(sheet.values)
        header = next(row for row in stream if "Time" in row and "Symbol" in row)
        for row in stream:
            item = dict(zip(header, row))
            if re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}", str(item.get("Time"))):
                yield item
    finally:
        book.close()


def public_rows(name):
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def check_cash(path):
    per_month = defaultdict(Counter)
    events = Counter()
    used = {"REALIZED_PNL", "COMMISSION", "FUNDING_FEE"}
    count = 0
    for r in read_statement(path):
        count += 1
        amount = D(r["Amount"])
        month = r["Time"][:7]
        per_month[month][r["Type"], r["Asset"]] += amount
        if r["Type"] in used and r["Asset"] == "USDT":
            events[r["Time"]] += amount
    current = high = D(0)
    low_after_high = None
    daily = {}
    for time, change in sorted(events.items()):
        current += change
        if current > high:
            high = current
            low_after_high = current
        low_after_high = min(low_after_high, current) if low_after_high is not None else current
        daily[time[:10]] = current
    for r in public_rows("2022-monthly.csv"):
        m = r["month"]
        entries = per_month[m]
        has_pnl = any((k, "USDT") in entries for k in used)
        require(has_pnl == (r["pnl_records_present"] == "true"), "month coverage")
        if has_pnl:
            values = [entries[k, "USDT"] for k in ("REALIZED_PNL", "COMMISSION", "FUNDING_FEE")]
            values += [sum(values), entries["COMMISSION", "BNB"]]
            require(values == [D(r[col]) for col in FIELDS], "monthly mismatch")
        else:
            require(all(r[col] == "" for col in FIELDS), "missing month encoded as value")
    published = {r["date_utc8"]: D(r["cumulative_recorded_net_realized_usdt"])
                 for r in public_rows("2022-daily.csv")}
    require(set(published) == set(daily), "daily coverage")
    require(all(abs(value - published[day]) <= D(".005") for day, value in daily.items()), "daily mismatch")
    return dict(cash_rows=count, observed_days=len(daily), peak=str(high),
                subsequent_trough=str(low_after_high), end=str(current))


def check_orders(trade_path, pdf_path):
    fills = defaultdict(list)
    for r in read_statement(trade_path):
        fills[str(r["Order ID"])].append((D(r["Quantity"]), D(r["Amount"])))
    counts = Counter()
    seen = set()
    with fitz.open(pdf_path) as doc:
        for page in doc:
            words = page.get_text("words")
            for x, y, _, _, status, *_ in words:
                if status not in {"FILLED", "EXPIRED", "CANCELED"} or abs(x - 694) > 2:
                    continue
                counts[status] += 1
                if status != "FILLED":
                    continue
                def column(start):
                    tokens = sorted((t[1], t[4]) for t in words
                                    if abs(t[0] - start) < 1 and abs(t[1] - y) < 6)
                    return "".join(v for _, v in tokens)
                oid = column(151.8)
                require(oid in fills and oid not in seen, "order matching")
                seen.add(oid)
                qty, quote = map(sum, zip(*fills[oid]))
                require(qty == D(column(513.3)), "executed quantity")
                require(abs(quote - D(column(581.1))) <= D("0.0000001"), "executed amount")
                avg = D(column(400.3))
                # Average prices in the PDF are displayed to a limited precision.
                require(abs(quote / qty - avg) <= D(1).scaleb(avg.as_tuple().exponent), "average price")
    require(set(fills) == seen, "unmatched fills")
    return dict(fill_rows=sum(map(len, fills.values())), matched_order_ids=len(seen),
                order_status=dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("trades", "cash", "orders"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps({**check_cash(args.cash), **check_orders(args.trades, args.orders)}, indent=2))
