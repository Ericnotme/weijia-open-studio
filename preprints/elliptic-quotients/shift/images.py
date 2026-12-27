"""Standalone reader of generators.json and profiles.json.

Check all proposed local maps by exact cofactor expansions, independent
of the construction code. To expand a global integer matrix in hexadecimal
use, for example, python3 -B images.py --matrix 4 1. Positions start at 1.
Each of the twelve columns gives the map to the indicated output curve.
"""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
LABELS = list(range(12))
SIZES = [495, 924, 677, 198, 8]


def val(x, p):
    if not x:
        return float("inf")
    if p == 2:
        return (x & -x).bit_length() - 1
    n = 0
    while x % 3 == 0:
        x //= 3
        n += 1
    return n


def bits(I):
    return sum(1 << j for j in I)


def support(w):
    return [i for i in LABELS if w & (1 << i)]


def geometry(p):
    s, E = (2, 47) if p == 2 else (3, 22)
    B = 13 * E
    T = [0, p ** (4 * B)] + list(range(1, 11))
    R = [70 * B, 72 * B] + [(68 if i <= s else 75) * B + i * E for i in range(1, 11)]
    return T, R


def columns(p, m, item):
    # Use the last 12-2m coordinates of the source on the unused factors.
    # A missing item means m origins followed by the remaining factors.
    T, _ = geometry(p)
    if item is None:
        return [[int(j == i - m) for j in range(12 - m)] for i in LABELS]
    order, support_mask, x, target, weights, bare = item
    J = support(support_mask)
    f = x.bit_count() // 2
    g = m - 1 - f
    W = dict(zip(J, weights))
    A = []
    k = m
    for i in LABELS:
        if i not in W:
            A.append([int(l == k) for l in range(12 - m)])
            k += 1
            continue
        t = T[i]
        if x == 0:
            U = [t**j for j in range(m)]
        elif i == 0:
            U = [1] + [0] * (m - 1)
        elif i == 1:
            U = [0] + [t**j for j in range(f)] + [-(t**j) for j in range(g)]
        elif x & (1 << i):
            U = [t**j for j in range(f + 1)] + [0] * g
        else:
            U = [1] + [0] * f + [t**j for j in range(1, g + 1)]
        assert len(U) == m
        A.append([p ** W[i] * y for y in U] + [0] * (12 - 2 * m))
    assert k == 12 - m
    return A


def cofactor(A):
    """Laplace expansion by row subsets, followed by reverse differentiation.
    A is stored as a list of columns. No elimination, pivots or divisions.
    """
    n = len(A)
    N = 1 << n
    d = [1] + [0] * (N - 1)
    for mask in range(1, N):
        i = mask.bit_count() - 1
        u, sign = mask, (-1) ** i
        while u:
            bit = u & -u
            j = bit.bit_length() - 1
            d[mask] += sign * A[i][j] * d[mask - bit]
            u ^= bit
            sign = -sign
    C = [[0] * n for _ in range(n)]
    adj = [0] * (N - 1) + [1]
    for mask in range(N - 1, 0, -1):
        if not adj[mask]:
            continue
        i = mask.bit_count() - 1
        u, sign = mask, (-1) ** i
        while u:
            bit = u & -u
            j = bit.bit_length() - 1
            C[i][j] += sign * adj[mask] * d[mask - bit]
            adj[mask - bit] += sign * adj[mask] * A[i][j]
            u ^= bit
            sign = -sign
    assert adj[0] == d[-1]
    return d[-1], C


def audit_map(p, m, item, stats):
    t, r = geometry(p)
    e, mask, x, S, weights, claimed = item
    J = support(mask)
    n = len(J)
    assert n == 2 * m == len(weights) and min(weights) == 0
    assert mask == bits(J) and S & mask == S
    if x:
        assert x & mask == x and x & 3 == 0 and mask & 3 == 3
    U = columns(p, m, item)
    A, B, a, b = [], [], [], []
    # Exclude the depth powers from the determinant computation.
    # Weight multipliers are then restored by simple valuation shifts.
    for i, w in zip(J, weights):
        red = bool(S & (1 << i))
        unit = p**w
        assert not any(U[i][m:]) and all(y % unit == 0 for y in U[i][:m])
        col = [y // unit for y in U[i][:m]]
        first = [z for y in col for z in (y, t[i] * y)]
        second = [z for y in col for z in (0, y)]
        A.append(second if red else first)
        B.append(first if red else second)
        a.append(w + (r[i] if red else 0))
        b.append(w + (0 if red else r[i]))
    det, C = cofactor(A)
    h = val(det, p)
    assert det and h == claimed
    # Each exchange ratio is integral, so the chosen basis minimizes
    # the valuation among ALL maximal minors. Acyclic zero-cost edges
    # imply uniqueness among transversals of minimum valuation.
    zeros = [set() for _ in J]
    for i, row in enumerate(C):
        for j, col in enumerate(B):
            z = sum(c * y for c, y in zip(row, col))
            price = val(z, p) - h + b[j] - a[i]
            assert price >= 0, (p, m, mask, x, i, j, price)
            stats["exchanges"] += 1
            if price == 0:
                zeros[j].add(i)
    active = set(range(n))
    while active:
        sink = next((i for i in active if not active & zeros[i]), None)
        assert sink is not None
        active.remove(sink)
    stats["maps"] += 1
    stats["transversals"] += 2**n
    stats["joined"] += bool(x)
    return h + max(a)


def check_indices(p, m, rows, records, cut):
    """Verify that ALL marked supports occur with exactly the indicated
    basic and joined generators, in the order specified by the spectra.
    """
    t, r = geometry(p)
    by_support = {mask: values for mask, *values in records}
    assert set(by_support) == {bits(J) for J in combinations(LABELS, 2 * m)}
    assert len(records) == len(by_support)
    targets = {}
    for mask, values in by_support.items():
        J = support(mask)
        assert 0 < min(values) and sorted(values) == values
        paired = mask & 3 == 3
        main = [0] + J[2:m] if paired else sorted(J, key=r.__getitem__)[: m - 1]
        targets[mask, 0] = (values[-1], bits(main))
        others = []
        if paired:
            O = J[2:]
            s = sum(i <= cut + 1 for i in O)
            for i in range(1, m - 2):
                j = i + m - 2
                if not i <= s < j:
                    continue
                for P in combinations(O[i : j - 1], m - 3 - i):
                    pivot = O[j - 1]
                    e = r[1] + val(t[1], p) - r[pivot] - val(t[pivot], p)
                    for z in O[j:]:
                        e += val(t[pivot] - t[z], p) - val(t[z], p)
                    for z in P:
                        e += val(t[z], p) - val(t[pivot] - t[z], p)
                    others.append(e)
                    X = bits(O[: j - 1]) ^ bits(P)
                    targets[mask, X] = (e, 3 | bits(O[: i - 1]) | bits(P))
        assert sorted(others) == values[:-1]
    real = [a for a in rows if a]
    assert rows == [None] * (len(rows) - len(real)) + sorted(real)
    assert len(real) == len(targets)
    for e, J, X, S, w, c in real:
        assert (e, S) == targets.pop((J, X))
    assert not targets


def check(data, profiles):
    a, b = data["local"]
    total = Counter()
    for side, record, p in zip((a, b), profiles["local"], (2, 3)):
        assert side["p"] == p == record["prime"]
        assert side["cut"] == p == record["cut"]
        t, r = geometry(p)
        assert r == record["depths"] and t[1] == p ** record["second_slope_exponent"]
        assert list(map(len, side["by_degree"])) == SIZES
        stats = Counter()
        H, precision = max(r), 0
        for m, rows in enumerate(side["by_degree"], 2):
            check_indices(p, m, rows, record["by_support"][m - 2], side["cut"])
            for item in rows:
                if item is not None:
                    precision = max(precision, item[0])
                    H = max(H, audit_map(p, m, item, stats))
        assert (side["H"], side["precision"]) == (H, precision)
        print(
            "p",
            p,
            "maps",
            stats["maps"],
            "joins",
            stats["joined"],
            "single exchanges",
            stats["exchanges"],
            "transversals covered",
            stats["transversals"],
            "lift exponent",
            H + precision,
            flush=True,
        )
        total.update(stats)
    different = 0
    groups = {}
    for m, (A, B) in enumerate(zip(a["by_degree"], b["by_degree"]), 2):
        values = Counter()
        for i, (u, v) in enumerate(zip(A, B), 1):
            e, f = (u[0] if u else 0), (v[0] if v else 0)
            assert e or f
            values[e, f] += 1
            groups[m, i] = (e, f)
            if u and v and u[1] != v[1]:
                different += 1
        assert sorted([e, f, n] for (e, f), n in values.items()) == profiles["graded"][m - 2]
    print("Simultaneous images", len(groups), "different nonempty supports", different)
    assert len(groups) == 2302 and different == 2154 and total["maps"] == 4573
    paired = []
    for x, y in data["mixed"]:
        assert x[0] != y[0]
        u, v = groups.pop(tuple(x))
        w, z = groups.pop(tuple(y))
        assert u and z and not (v or w)
        paired.append((u, z))
    assert len(paired) == 14 and len(paired) + len(groups) == 2288
    final = list(groups.values()) + paired
    spectra = [sorted(row) for row in zip(*final)]
    inv = Counter(zip(*spectra))
    assert [[i, j, k] for (i, j), k in sorted(inv.items())] == profiles["ungraded"]
    print(
        "Divisors 78 single higher classes",
        len(groups),
        "mixed",
        len(paired),
        "total",
        len(final) + 78,
    )


def lifted(data, m, index):
    assert 2 <= m <= 6 and 1 <= index <= SIZES[m - 2]
    U = [columns(s["p"], m, s["by_degree"][m - 2][index - 1]) for s in data["local"]]
    P, Q = [s["p"] ** (s["H"] + s["precision"]) for s in data["local"]]
    return [[Q * x + P * y for x, y in zip(u, v)] for u, v in zip(*U)]


def all_lifts(data):
    seen = 0
    for m in range(2, 7):
        for index in range(1, SIZES[m - 2] + 1):
            U = lifted(data, m, index)
            assert len(U) == 12 and all(len(u) == 12 - m for u in U)
            for side, other in (data["local"], data["local"][::-1]):
                p = side["p"]
                q = p ** (side["H"] + side["precision"])
                unit = other["p"] ** (other["H"] + other["precision"])
                V = columns(p, m, side["by_degree"][m - 2][index - 1])
                assert unit % p
                for u, v in zip(U, V):
                    assert all((z - unit * t) % q == 0 for z, t in zip(u, v))
            seen += 1
    assert seen == 2302
    print("Expanded matrices checked at both primes", seen)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    data = json.loads((ROOT / "generators.json").read_text(encoding="utf-8"))
    if sys.argv[1:] == ["--lifts"]:
        all_lifts(data)
    elif len(sys.argv) == 4 and sys.argv[1] == "--matrix":
        U = lifted(data, int(sys.argv[2]), int(sys.argv[3]))
        print(json.dumps([[hex(y) for y in v] for v in U]))
    elif not sys.argv[1:]:
        check(data, json.loads((ROOT / "profiles.json").read_text(encoding="utf-8")))
    else:
        raise SystemExit("Usage: python3 -B images.py [--lifts | --matrix m index]")
