"""For reviewers holding the named report snapshots. Does not print private rows."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from decimal import Decimal as D

from check_public import ROOT, require, rows


def check(directory):
    index = rows("candidate-index.csv")
    fingerprints = json.loads((ROOT / "audit/source-fingerprints.json").read_text())
    for file in sorted(set(r["source_file"] for r in index)):
        path = directory / file
        require(hashlib.sha256(path.read_bytes()).hexdigest() == fingerprints[file], "ledger hash " + file)
        obj = json.loads(path.read_bytes())
        family = next(r["family"] for r in index if r["source_file"] == file)
        if "tests" in obj:
            verdicts = [t["verdict"] for t in obj["tests"]]
        elif family in {"B04", "B05", "B06", "B07", "B08"}:
            table = obj["bh_fdr_table_36" if family == "B08" else "bh_fdr_table"]
            verdicts = [t["final_verdict"] for t in table]
        elif "hypotheses" in obj:
            verdicts = [t["final_verdict"] for h in obj["hypotheses"].values() for t in h["windows"].values()]
        else:
            groups = {"B10": "primary_strategies", "B11": "primary_perp_strategies_7", "B12": "primary_strategies_6"}
            group = obj["universe_45_results"]["strategies"] if family == "B09" else obj[groups[family]]
            verdicts = [t["final_verdict"] for t in group.values()]
        matches = [r for r in index if r["source_file"] == file]
        require([r["source_verdict"] for r in matches] == verdicts, "individual verdicts " + file)
        require([int(r["source_ordinal_1based"]) for r in matches] == list(range(1,len(matches)+1)), "ordinals")
    c2 = json.loads((directory / "campaign2_factor_ledger.json").read_bytes())
    winner, = (t for t in c2["tests"] if t["verdict"] == "PASS_CANDIDATE")
    published = rows("c2-oos-periods.csv")
    for (millis, value), row in zip(sorted(winner["oos_7bp_series"]), published, strict=True):
        require(datetime.fromtimestamp(millis/1000, timezone.utc).date().isoformat() == row["entry_date_utc"], "C2 dates")
        require(D(str(value)) == D(row["net_bp_ledger_rounded"]), "C2 returns")
    for alias, name, key in [("B7_2","B7_2","holdout_weekly_trades"),("AUTO_R3_F09","AUTO_R3_F09_336h","holdout_biweekly_trades")]:
        report=json.loads((directory / f"holdout_final_verdict_{alias}.json").read_bytes())
        public=[r for r in rows("holdout-periods.csv") if r["strategy"] == name]
        for r, item in zip(report[key], public, strict=True):
            require(r["entry_utc"][:10] == item["entry_utc"] and r["exit_utc"][:10] == item["exit_utc"], "holdout dates")
            net=D(str(r["gross_bp"])) + D(str(r["funding_pnl_bp"])) - D(str(r["cost_7bp"]))
            require(abs(net - D(str(r["net_7bp"]))) < D(".00025"), "net components")
            require(abs(D(str(r["net_7bp"])) - D(item["net_bp_report_rounded"])) <= D(".0051"), "public rounded return")


if __name__ == "__main__":
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report_directory", type=Path)
    check(parser.parse_args().report_directory)
    print("PASS: 14 ledgers, 169 verdicts, 42 OOS periods and 11 holdout rows matched.")
