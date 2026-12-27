"""Ring generator counts. Standard library only. Supports are sized 2m.
This script also checks the two-codimension argument in the paper.
"""
from itertools import combinations
from math import comb
import sys


def choose(n, r):
    return comb(n, r) if 0 <= r <= n else 0


def extras(k):
    # Start and stop each binomial contribution at its two endpoints.
    diff = [0] * (2 * k + 5)
    for i in range(1, k + 1):
        v = comb(k, i)
        diff[i] += v
        diff[i + k + 1] -= v
    for i in range(1, len(diff)):
        diff[i] += diff[i - 1]
    return diff


def rank(M, s, m):
    assert 0 <= s <= 2 * M - 2 and 1 <= m <= M
    if m == 1:
        return comb(2 * M + 1, 2)
    b = comb(2 * M, 2 * m)
    if m >= 4:
        n = 2 * M - 2
        for a, v in enumerate(extras(m - 3)):
            b += v * choose(s, a) * choose(n - s, 2 * m - 2 - a)
    return b


def table(M, s):
    return [rank(M, s, m) for m in range(1, M + 1)]


def minimum(columns):
    homogeneous = sum(map(max, zip(*columns)))
    unrestricted = max(map(sum, columns))
    assert homogeneous >= unrestricted
    return homogeneous, unrestricted


def enumerate_small(M):
    # Traverse all supports, all cuts and the defining inequalities.
    n = 2 * M - 2
    expected = [[comb(2 * M + 1, 2)] + [0] * (M - 1) for s in range(n + 1)]
    total = 0
    for m in range(2, M + 1):
        for labels in combinations(range(2 * M), 2 * m):
            for s, t in enumerate(expected):
                t[m - 1] += 1
                total += 1
                if labels[:2] != (0, 1):
                    continue
                a = sum(2 <= i <= s + 1 for i in labels)
                t[m - 1] += sum(comb(m - 3, i) for i in range(1, m - 2) if i <= a < i + m - 2)
    assert expected == [table(M, s) for s in range(n + 1)]
    return total


def gap(h):
    assert h >= 30
    M = 4 * h
    b = 7 * h - 7
    k = h + 2
    q = 2 * h + 8
    assert b - q + 1 >= 2 * q
    high = rank(M, b, M) - rank(M, h, M)
    assert high == 1 + comb(M - 3, h + 1) and high > 3 ** (h + 1)
    e = extras(k)
    lower = rank(M, h, h + 5) - rank(M, b, h + 5)
    positive = negative = P = 0
    for a in range(h + 1):
        for c in range(6):
            z = comb(h, a) * comb(b, q - a - c)
            d = e[a] - e[q - a - c]
            if c == 0 and a:
                assert d >= comb(k, a)
                P += z * comb(k, a)
            if c <= 3:
                assert d >= 0
                positive += comb(5, c) * z * d
            else:
                assert d == (-1 if c == 4 else -1 - comb(k, a + 1))
                negative -= comb(5, c) * z * d
    assert lower == positive - negative
    assert 3 * negative < 2 * P and 3 * lower > P > 3 * high
    return high, lower


def run():
    print("Support and cut pairs", sum(enumerate_small(M) for M in range(2, 9)))
    rows = [table(6, s) for s in range(11)]
    for s, row in enumerate(rows):
        print("cut", s, row, sum(row))
    assert minimum(rows[2:4]) == minimum(rows) == (2380, 2366)
    for M in range(2, 31):
        lines = [table(M, s) for s in range(2 * M - 1)]
        for a, b in combinations(lines, 2):
            more = sum(max(0, u - v) for u, v in zip(a, b))
            less = sum(max(0, v - u) for u, v in zip(a, b))
            g, w = minimum([a, b])
            assert g - w == min(more, less)
    print("All two-cut gap identities through 60 factors")
    for h in range(30, 121):
        a, b = gap(h)
        if h == 30:
            print("240 factors, high and low differences", a, b)
    print("Two-codimension estimates passed for 30 through 120")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    if len(sys.argv) == 1:
        run()
    elif len(sys.argv) >= 3:
        M, *cuts = map(int, sys.argv[1:])
        cols = [table(M, s) for s in cuts]
        for s, a in zip(cuts, cols):
            print(s, a)
        h, g = minimum(cols)
        print("Homogeneous", h, "unrestricted", g, "difference", h - g)
    else:
        raise SystemExit("Usage: python3 -B counts.py [M s1 s2 ...]")
