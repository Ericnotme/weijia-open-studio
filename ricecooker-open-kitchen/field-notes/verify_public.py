"""Verify the public evidence without private files or network access."""
import csv
import hashlib
from collections import Counter
from datetime import date
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def rows(name):
    with (DATA / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check(ok, label):
    if not ok:
        raise ValueError(label)


def main():
    samples = rows("../../data/c2-oos-periods.csv")
    dates = [date.fromisoformat(row["entry_date_utc"]) for row in samples]
    check(len(dates) == 42 and dates == sorted(set(dates)), "42 unique chronological periods")
    series = [Decimal(row["net_bp_ledger_rounded"]) for row in samples]
    total = sum(series)
    top = sorted(zip(series, dates), reverse=True)[:2]
    check(total == Decimal("3283.5878") and sum(series[:2]) == Decimal("364.6213"), "chronological sum")
    check(sum(value for value, _ in top) == Decimal("1456.4161"), "largest two")
    print(f"C2-F03 OOS: {total} bp. First two {100*sum(series[:2])/total:.2f}%; largest two {100*sum(value for value, _ in top)/total:.2f}%")
    inventory = rows("candidate-index.csv")
    check(len({(r['family'], r['reference']) for r in inventory}) == len(inventory), "duplicate trial label")
    for unit, expected in [("hypothesis", {"KILL": 16, "INCONCLUSIVE": 3}),
                           ("configuration", {"KILL": 42, "PASS_CANDIDATE": 2})]:
        check(Counter(r["archived_verdict"] for r in inventory if r["unit"] == unit) == expected, unit)
    digests = rows("source-digests.csv")
    check(len(digests) == 8 and all(r["published_sha256"] == r["reread_sha256"] for r in digests), "digest receipt")
    manifest = ROOT / "SHA256SUMS"
    if manifest.exists():
        for line in manifest.read_text().splitlines():
            digest, name = line.split("  ", 1)
            check(hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, name)
    print("PASS — candidate units, paired source-digest receipts and available release manifest.")


if __name__ == "__main__":
    main()
