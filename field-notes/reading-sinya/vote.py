"""七位选民，八个方案。运行 python3 vote.py，或 python3 vote.py --promote 1。"""
import argparse
from collections import Counter
from fractions import Fraction

OTHERS = "ABCDEFG"


def ballots(promote=0):
    """把前 promote 张选票中的 H 从第三名换到第二名，保留完整排名。"""
    if not 0 <= promote <= len(OTHERS):
        raise ValueError("promote 应为 0 至 7")
    rows = []
    for i in range(len(OTHERS)):
        order = OTHERS[i:] + OTHERS[:i]
        j = 1 if i < promote else 2
        rows.append(order[:j] + "H" + order[j:])
    return rows


def chance(rows):
    """只适用于此处八个选项的机制。每人四个等可能分支，前三个给首选。"""
    counts = Counter()
    for row in rows:
        counts[row[0]] += 3
        counts[row[1]] += 1
    return {k: Fraction(counts[k], 4 * len(rows)) for k in OTHERS + "H"}


def duel(rows, opponent):
    yes = sum(row.index("H") < row.index(opponent) for row in rows)
    return yes, len(rows) - yes


def verify():
    for n in range(8):
        rows = ballots(n)
        assert all(sorted(r) == list(OTHERS + "H") for r in rows)
        p = chance(rows)
        assert sum(p.values()) == 1 and p["H"] == Fraction(n, 28)
        assert all(duel(rows, k)[0] >= 5 for k in OTHERS)
    assert all(duel(ballots(), k) == (5, 2) for k in OTHERS)
    assert duel(ballots(1), "B") == (6, 1)
    assert all(chance(ballots())[k] == Fraction(1, 7) for k in OTHERS)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--promote", type=int, default=0, choices=range(8),
                        help="前几张选票把 H 提到第二名")
    args = parser.parse_args()
    verify()
    votes = ballots(args.promote)
    for i, row in enumerate(votes, 1):
        print(i, " > ".join(row))
    for x in OTHERS:
        a, b = duel(votes, x)
        print(f"H vs {x}    {a}∶{b}")
    print("当选概率", "  ".join(f"{k}={p}" for k, p in chance(votes).items()))
