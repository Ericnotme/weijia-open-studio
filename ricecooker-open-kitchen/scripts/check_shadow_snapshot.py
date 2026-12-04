"""Check the released paper marks against local shadow files. Print aggregates only."""
import argparse
import csv
import json
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACKS = {
    "theory_7bp": "theory_7bp_mark_bp",
    "binance_0s": "binance_first_quote_mark_bp",
    "binance_60s": "binance_second_quote_mark_bp",
    "bybit_0s": "bybit_first_quote_mark_bp",
    "bybit_60s": "bybit_second_quote_mark_bp",
}


def require(ok, label):
    if not ok:
        raise ValueError(label)


def check(directory):
    state = json.loads((directory / "state.json").read_bytes(), parse_float=Decimal)
    events = [json.loads(line) for line in (directory / "rebalance_ledger.jsonl").read_text().splitlines() if line]
    with (ROOT / "data/shadow-snapshot.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    receipt = json.loads((ROOT / "audit/mac-replay.json").read_bytes())["paper_snapshot"]
    require(len(events) == len(rows) == len(state["strategies"]) == receipt["init_events"], "initializations")
    require(all(e["action"] == "INIT" for e in events), "event type")
    for row in rows:
        alias = row["public_strategy"]
        portfolio, = (v for name, v in state["strategies"].items() if alias in name)
        require(row["mode_reported"] == state["mode"], "quote source")
        require(int(row["completed_periods"]) == portfolio["completed_periods"] == receipt["completed_periods_each"], "completed periods")
        clocks = []
        for field, timestamp in [("init_utc", portfolio["init_ts_ms"]),
                                 ("last_mark_utc", portfolio["latest_mark"]["mark_ts_ms"])]:
            stamp = datetime.fromtimestamp(timestamp / 1000, timezone.utc)
            require(stamp.isoformat() == row[field], "UTC timestamp")
            clocks.append(stamp)
        require((clocks[1] - clocks[0]).total_seconds() == receipt["elapsed_hours"] * 3600, "elapsed time")
        for track, field in TRACKS.items():
            mark = portfolio["tracks"][track]
            total = Decimal(str(mark["total_pnl_bp"]))
            require(total == Decimal(row[field]), "marked portfolio totals")
            require(abs(mark["realized_pnl_bp"] + mark["unrealized_pnl_bp"] - total) <= Decimal("0.00011"),
                    "rounded mark components")
    init = events[0]
    for exchange, recorded in receipt["local_receive_clock_intervals"].items():
        field = exchange + "_recv_ts_ms"
        first, second = init["quote_audit_0s"][field], init["quote_audit_60s"][field]
        require(first - init["event_ts_ms"] == recorded["first_minus_signal_ms"], "first receipt vs signal")
        require(second - first == recorded["second_minus_first_ms"], "second vs first receipt")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shadow_directory", type=Path)
    check(parser.parse_args().shadow_directory)
    print("PASS: archived shadow portfolio marks, elapsed periods and two receive clocks.")
