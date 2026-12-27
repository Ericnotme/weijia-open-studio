"""Encode 2302 maps giving the homogeneous generators beyond divisors.
Run with --emit to reconstruct generators.json. See images.py for an
independent reader, a minor test and expansion of individual matrices.
"""
import json
import sys
from itertools import combinations
from pathlib import Path

from families import original
from determinants import bits, columns, veronese
from coupled import joined
from cycles import exchanges
from lattice import standard, vp


def prepare(t, J, S, X=(), Y=()):
    # Coordinates use ORIGINAL slots in the twelve-factor product.
    # Calculate replacement determinants BEFORE adding the two sets
    # of depth powers. Every omitted power is a column multiplier.
    p = t.p
    n = len(J)
    pos = [int(i in S) for i in J]
    bases = [standard(z, 1) for z in t.t]
    if X:
        U = joined(X, Y, [b[0] for b in bases])
    else:
        U = veronese(J, bases)
    W = columns(U, bases)
    A = [W[i][r] for i, r in zip(J, pos)]
    B = [W[i][1 - r] for i, r in zip(J, pos)]
    det, adjB = exchanges(A, B)
    assert det
    c = vp(det, p)
    u = [t.r[i] * r for i, r in zip(J, pos)]
    v = [t.r[i] * (1 - r) for i, r in zip(J, pos)]
    graph = [
        (j, i, vp(x, p) - c - u[i] + v[j])
        for i, row in enumerate(adjB)
        for j, x in enumerate(row)
        if x
    ]
    dist = [0] * n
    for _ in range(n - 1):
        for j, i, value in graph:
            dist[i] = min(dist[i], dist[j] + value)
    w = [z - min(dist) for z in dist]
    assert all(y + w[j] >= w[i] for j, i, y in graph)
    # c is the valuation of the bare determinant. Use its adjugate
    # to bound the denominators in the inverse of the scaled matrix.
    g = c + max(a + b for a, b in zip(w, u))
    return [bits(J), bits(X), bits(S), w, c], g


def one_prime(p, s, verbose):
    ex = original(6, p, 1, s)
    by_degree = []
    H = max(ex.r)
    precision = 0
    for m in range(2, 7):
        row = []
        for J in combinations(ex.I, 2 * m):
            t = ex.restrict(J)
            loc = list(J) if t.pair else sorted(J, key=ex.r.__getitem__)

            def expand(mask):
                return tuple(i for k, i in enumerate(loc) if mask & (1 << k))

            z, g = prepare(ex, J, expand(t.top))
            H = max(H, g)
            row.append([t.primary(), *z])
            for order, mask, X, Y in t.secondaries():
                assert loc == list(J)
                x, y = [tuple(J[l] for l in block) for block in (X, Y)]
                z, g = prepare(ex, J, expand(mask), x, y)
                H = max(H, g)
                row.append([order, *z])
        row.sort()
        assert len(set((a[1], a[2]) for a in row)) == len(row)
        by_degree.append(row)
        precision = max(precision, row[-1][0])
        if verbose:
            print(
                "p",
                p,
                "m",
                m,
                "local generators",
                len(row),
                "joined",
                sum(bool(r[2]) for r in row),
                flush=True,
            )
    return dict(p=p, cut=s, H=H, precision=precision, by_degree=by_degree)


def generate(verbose=False):
    sides = [one_prime(2, 2, verbose), one_prime(3, 3, verbose)]
    mono = []
    for m, (a, b) in enumerate(zip(*(x["by_degree"] for x in sides)), 2):
        # Left pad the shorter side. The paired lists give the actual
        # invariant factors in increasing divisibility order.
        size = max(len(a), len(b))
        for y in (a, b):
            y[:0] = [None] * (size - len(y))
        mono.append(size)
    assert mono == [495, 924, 677, 198, 8]
    pairs = [[[4, i], [5, i]] for i in range(1, 15)]
    if verbose:
        for x in sides:
            print(
                "p",
                x["p"],
                "inverse bound",
                x["H"],
                "order bound",
                x["precision"],
                "other-side multiplier exponent",
                x["H"] + x["precision"],
            )
        print("Maps beyond divisors", sum(mono), "mixed pairs", len(pairs))
    return dict(local=sides, mixed=pairs)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    if sys.argv[1:] not in ([], ["--emit"]):
        raise SystemExit("Usage: python3 -B generators.py [--emit]")
    data = generate(not sys.argv[1:])
    text = json.dumps(data, separators=(",", ":")) + "\n"
    if sys.argv[1:]:
        sys.stdout.write(text)
    else:
        assert Path(__file__).with_name("generators.json").read_text(encoding="utf-8") == text
        print("Map data reproduced.")
