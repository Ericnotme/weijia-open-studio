"""Exhaustive paired-deletion checks on the original 42 F09 test rows."""
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from check import read_data


def run(rows):
    dates = [r[0] for r in rows]
    gaps = [f09 - vol for _, f09, vol in rows]
    n = len(gaps)
    if dates != sorted(dates):
        raise ValueError("Periods must be ordered.")
    from datetime import date
    if any((date.fromisoformat(y) - date.fromisoformat(x)).days != 14
           for x, y in zip(dates, dates[1:])):
        raise ValueError("Expected consecutive fortnights.")
    total = sum(gaps)
    if total <= 0:
        raise ValueError("This exercise assumes an initial positive gap.")
    for rule, choices in [("any", combinations(range(n), 2)),
                          ("adjacent", zip(range(n - 1), range(1, n)))]:
        losses = [(gaps[i] + gaps[j], dates[i], dates[j]) for i, j in choices]
        loss, first, second = max(losses)
        print(f"{rule}: {len(losses)} pairs, {first} + {second}, "
              f"removed {loss * 100 / total:.2f}%, left {total - loss:.7f} pp, "
              f"at least half removed in {sum(2 * s >= total for s, _, _ in losses)} pairs")
    for rule in ("any", "one block"):
        for target in ("halve total", "halve mean", "zero or below"):
            for k in range(1, n):  # keep at least one observation
                loss = (sum(sorted(gaps, reverse=True)[:k]) if rule == "any"
                        else max(sum(gaps[i:i+k]) for i in range(n-k+1)))
                left = total - loss
                hit = {"halve total": 2 * left <= total,
                       "halve mean": 2 * left * n <= total * (n-k),
                       "zero or below": left <= Decimal(0)}[target]
                if hit:
                    print(f"{rule}, {target}: delete {k}. Remaining sum {left:.7f} pp")
                    break
            else:
                print(f"{rule}, {target}: unreachable with at least one row retained")


if __name__ == "__main__":
    run(read_data(Path(__file__).with_name("history.csv")))
