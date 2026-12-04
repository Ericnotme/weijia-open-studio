"""Check the released aggregates offline with the Python standard library."""
import csv
import json
import re
from collections import Counter
from datetime import date, datetime
from decimal import Decimal as D
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def require(ok, subject):
    if not ok:
        raise ValueError(subject)


def rows(name):
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def decimal_column(records, key):
    return [D(r[key]) for r in records]


def check_account():
    monthly = rows("2022-monthly.csv")
    require([r["month"] for r in monthly] == [f"2022-{i:02d}" for i in range(1, 13)], "calendar")
    observed = [r for r in monthly if r["pnl_records_present"] == "true"]
    require([r["month"] for r in monthly if r not in observed] == ["2022-09", "2022-10"], "missing months")
    fields = ["realized_gross_usdt", "commission_usdt", "recorded_funding_usdt", "recorded_net_realized_usdt", "recorded_commission_bnb"]
    require(all(r["pnl_records_present"] == "false" and all(r[k] == "" for k in fields) for r in monthly if r not in observed), "blank values")
    for r in observed:
        require(sum(D(r[k]) for k in fields[:3]) == D(r[fields[3]]), "monthly net")
    totals = [sum(decimal_column(observed, k)) for k in fields]
    require(totals == list(map(D, ["24347.93307895", "-18031.23353285", "-64.83289077", "6251.86665533", "-15.50129162"])), "totals")
    receipt = json.loads((ROOT / "audit/account-check.json").read_text())
    require(D(receipt["end"]) == totals[3], "statement reconciliation")
    require(D(receipt["peak"]) - D(receipt["subsequent_trough"]) == D("41730.38762682"), "peak to trough")
    require(sum(D(r[fields[3]]) for r in observed if r["month"] >= "2022-10") == D("-8841.86028178"), "Q4")
    require((-100 * totals[1] / totals[0]).quantize(D(".01")) == D("74.06"), "fee share")
    daily = rows("2022-daily.csv")
    dates = [r["date_utc8"] for r in daily]
    require(len(dates) == 120 and dates == sorted(set(dates)), "distinct days in order")
    require({d[:7] for d in dates} == {r["month"] for r in observed}, "daily coverage")
    cumulative = D(0)
    for m in observed:
        cumulative += D(m[fields[3]])
        day = [r for r in daily if r["date_utc8"][:7] == m["month"]][-1]
        require(abs(D(day["cumulative_recorded_net_realized_usdt"]) - cumulative) <= D(".005"), "month-end")
    # Match the coordinates to the scale printed on the legacy SVG.
    svg = ET.parse(ROOT / "charts/2022-recorded-pnl.svg")
    lines = svg.findall(".//{*}polyline")
    segments = [[r for r in daily if r["date_utc8"] < "2022-09"], [r for r in daily if r["date_utc8"] > "2022-10"]]
    for line, segment in zip(lines, segments, strict=True):
        for point, r in zip(line.attrib["points"].split(), segment, strict=True):
            x, y = map(float, point.split(","))
            days = (date.fromisoformat(r["date_utc8"]) - date(2022, 1, 1)).days
            require(abs(x - (62 + 812 * days / 364)) < .051, "SVG x")
            require(abs(y - (331.5 - .0059 * float(r["cumulative_recorded_net_realized_usdt"]))) < .051, "SVG y")


def check_research():
    records = rows("candidate-index.csv")
    require(len({r["public_id"] for r in records}) == len(records) == 169, "index coverage")
    require(Counter(r["source_verdict"] for r in records) == {"KILL": 157, "INCONCLUSIVE": 9, "PASS_CANDIDATE": 2, "PASS_3YR_READY_FOR_HOLDOUT": 1}, "all verdicts")
    groups = {"C1": "Campaign 1", "C2": "Campaign 2", **{f"B{n:02}": f"Batch {n:02}" for n in (9,10,11,12)}}
    old = {r["research_family"]: r for r in rows("research-families.csv")}
    for key, name in groups.items():
        subset = [r for r in records if r["family"] == key]
        counts = Counter(r["source_verdict"] for r in subset)
        require([len(subset), counts["KILL"], counts["PASS_CANDIDATE"]] == [int(old[name][k]) for k in ("configs", "kill", "pass_candidate")], "old family")
    snapshot = rows("shadow-snapshot.csv")
    receipt = json.loads((ROOT / "audit/mac-replay.json").read_text())
    for family, verdicts in receipt["primary_verdict_counts_by_family"].items():
        require(Counter(r["source_verdict"] for r in records if r["family"] == family) == verdicts, "family receipt")
    require({r["public_strategy"] for r in snapshot} == {"F09", "B7_2", "B9_CORE5"} and len(snapshot) == 3, "paper portfolios")
    for r in snapshot:
        span = datetime.fromisoformat(r["last_mark_utc"]) - datetime.fromisoformat(r["init_utc"])
        require(r["completed_periods"] == "0" and span.total_seconds() == 26*3600, "paper snapshot scope")
    c2 = rows("c2-oos-periods.csv")
    dates = [r["entry_date_utc"] for r in c2]
    require(dates == sorted(set(dates)) and len(c2) == 42, "OOS dates")
    values = decimal_column(c2, "net_bp_ledger_rounded")
    require((sum(values), sum(values[:2]), sum(sorted(values)[-2:])) == tuple(map(D, ["3283.5878", "364.6213", "1456.4161"])), "chronological vs largest")
    holds = rows("holdout-periods.csv")
    for name, n, days, total in [("AUTO_R3_F09_336h", 3, 14, "571.36"), ("B7_2", 8, 7, "-438.34")]:
        block = [r for r in holds if r["strategy"] == name]
        require(len(block) == n, "holdout count")
        for i, r in enumerate(block):
            require((date.fromisoformat(r["exit_utc"]) - date.fromisoformat(r["entry_utc"])).days == days, "holding period")
            if i:
                require(block[i-1]["exit_utc"] == r["entry_utc"], "period continuity")
        require(abs(sum(decimal_column(block, "net_bp_report_rounded")) - D(total)) <= D(".005") * n, "rounded holdout total")
    public_hashes = json.loads((ROOT / "audit/source-fingerprints.json").read_text())
    methods = (ROOT / "METHODS.md").read_text()
    matches = re.findall(r"\| ([\w.]+) \| ([\da-f]{64}) \|", methods)
    require(len(matches) == 8 and all(public_hashes.get(k) == v for k,v in matches), "reported digests")


if __name__ == "__main__":
    check_account()
    check_research()
    print("PASS: public cash, chart, family counts, C2 order statistics and holdout arithmetic. Source authentication and execution remain separate.")
