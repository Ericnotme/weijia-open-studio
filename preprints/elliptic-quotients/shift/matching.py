"""A check from full matching tensors with no prescribed sublist bases.

Retain the coefficients for the divided column from the exact integer
representatives. We project only to remove that one power of p and
otherwise use all ambient coordinates. A separate mode applies exact
integer Smith elimination without any column division.
"""
import sys
from itertools import combinations, product
from math import gcd
from families import original
from lattice import standard, Model, smith, cat, primitive, times, vp
from marks import splits
from matrices import fastsmith


def direct(ex):
    M = Model(ex.p, [standard(t, ex.p**r) for t, r in zip(ex.t, ex.r)])
    val, _ = smith(M.lower(), ex.p)
    assert len(val) == cat(ex.m)
    out = tuple(z for z in val if z)
    assert out == ex.exponents()
    print("Exact integer Smith", ex.m, ex.p, ex.s, out, flush=True)


def lower_basis(rows, J, ex, digits):
    # Degree elimination as in checks/restriction.py. Unlike the
    # rank-only test we need higher coefficients on one input.
    p = ex.p
    q = p**digits
    target = ex.top & sum(1 << i for i in J)
    values = {}

    def depth(s):
        if s not in values:
            values[s] = sum(ex.r[i] for i in J if s & (1 << i))
        return values[s]

    data = [primitive(row, p) for row in rows]
    pivots, basis = [], []
    while data:
        degree = min(s.bit_count() for row in data for s in row)
        idx = next(i for i, row in enumerate(data) if any(s.bit_count() == degree for s in row))
        A = data.pop(idx)
        # Minimize over ALL coefficients in the row.
        c, t = min((depth(s) + vp(v, p), s) for s, v in A.items())
        assert t.bit_count() == degree
        body = {}
        extra = None
        for s, v in A.items():
            d = depth(s) - c
            if s == target:
                a = vp(v, p)
                extra = (a + d, v // p**a % q)
            if d >= digits:
                continue
            if d < 0:
                z, rem = divmod(v, p ** (-d))
                assert not rem
            else:
                z = v * p**d
            z %= q
            if z:
                body[s] = z
        assert body[t] % p and all(old not in body for old in pivots)
        pivots.append(t)
        basis.append((body, extra))
        for j, row in enumerate(data):
            if t not in row:
                continue
            a, b = row[t], A[t]
            g = gcd(a, b)
            a, b = a // g, b // g
            C = {s: b * z for s, z in row.items()}
            for s, z in A.items():
                C[s] = C.get(s, 0) - a * z
            data[j] = primitive(C, p)
            assert data[j]
    # Pivot minors are triangular and units. Dimension suffices.
    assert len(basis) == cat(len(J) // 2)
    return basis


def comparison(ex, digits):
    p = ex.p
    q = p**digits
    assert digits < ex.L

    # The designated column is primitive on the full invariant lattice.
    # Verify it at this input using the two degrees of the basic tensor.
    def cost(S):
        return sum(ex.r[i] for i in S) + sum(
            ex.d[i][j] for i, j in combinations(ex.I, 2) if (i in S) == (j in S)
        )

    h = min(cost(S) for r in [ex.m - 1, ex.m] for S in combinations(ex.I, r))
    assert h == cost([i for i in ex.I if ex.top & (1 << i)])
    M = Model(ex.p, [standard(t, 1) for t in ex.t])
    bases = {}
    for A, B in splits(ex.I):
        for J in (A, B):
            assert J not in bases
            bases[J] = lower_basis(M.rational(J), J, ex, digits)
    assert len(bases) == 2 ** (2 * ex.m - 1) - 2

    def stream(divide):
        for A, B in splits(ex.I):
            for (a, x), (b, y) in product(bases[A], bases[B]):
                row = times(a, b)
                assert row.get(ex.top, 0) % q == 0
                if x and y:
                    v = x[0] + y[0] - ex.L
                    assert v >= 0
                    if divide and v < digits:
                        row[ex.top] = p**v * x[1] * y[1] % q
                yield row

    val, n = fastsmith(stream(False), p, digits)
    full, r = fastsmith(stream(True), p, digits)
    assert n == r and len(val) + 1 == len(full) == cat(ex.m)
    out = tuple(z for z in val if z) + (ex.L + sum(full) - sum(val),)
    print(
        "Matching tensors p",
        p,
        "m",
        ex.m,
        "s",
        ex.s,
        "digits",
        digits,
        "blocks",
        len(bases),
        "products",
        n,
        "positive",
        out,
        flush=True,
    )
    assert out == ex.exponents()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    if sys.argv[1:] == ["--twelve"]:
        a = original(6, 2, 1, 4)
        comparison(a, a.B)
    elif sys.argv[1:] == ["--exact"]:
        for m, s in [(3, 0), (4, 1), (4, 2)]:
            direct(original(m, 2, 1, s))
    elif not sys.argv[1:]:
        for s in (0, 1, 2, 3, 6):
            a = original(4, 2, 1, s)
            comparison(a, 4 * a.B)
    else:
        raise SystemExit("Usage: python3 -B matching.py [--twelve | --exact]")
