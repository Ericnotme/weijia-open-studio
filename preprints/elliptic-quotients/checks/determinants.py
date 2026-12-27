"""Direct computations with determinant tensors and image degrees.

A row stores the nonzero coefficients of a multilinear form. Masks are
integers. Only coefficients with nonnegative valuations are reduced.
"""
from itertools import combinations, product
from math import gcd, comb
from lattice import vp


def bits(labels):
    return sum(1 << i for i in labels)


def difference(X, c, Y, d):
    return {i: z for i in X.keys() | Y.keys()
            if (z := X.get(i, 0)*c - Y.get(i, 0)*d)}


def determinant(A):
    """Bareiss elimination, in integers."""
    A = [list(row) for row in A]
    n = len(A)
    sign = prev = 1
    for j in range(n-1):
        k = next((i for i in range(j, n) if A[i][j]), None)
        if k is None:
            return 0
        if k != j:
            A[k], A[j] = A[j], A[k]
            sign *= -1
        for i in range(j+1, n):
            for l in range(j+1, n):
                q, r = divmod(A[i][l]*A[j][j]-A[i][j]*A[j][l], prev)
                assert not r
                A[i][l] = q
        prev = A[j][j]
    return sign*A[-1][-1]


def columns(U, bases):
    return {i: tuple(tuple(x*y for x in v for y in b)
                     for b in bases[i]) for i, v in U.items()}


def transversal(pair_columns):
    slots = sorted(pair_columns)
    out = {}
    for S in product(range(2), repeat=len(slots)):
        val = determinant(pair_columns[i][s] for i, s in zip(slots, S))
        if val:
            out[sum(s << i for i, s in zip(slots, S))] = val
    return out


def veronese(J, bases):
    k = len(J)//2-1
    return {i: tuple(bases[i][0][0]**(k-z)*bases[i][0][1]**z
                     for z in range(k+1)) for i in J}


def balance(U, bases, p, row):
    """Apply integer rescalings to target maps. Return exponents for the
    multipliers and check all single exchanges with all other columns.
    The latter suffice for the lattice statement by Cramer's rule.
    """
    pairs = columns(U, bases)
    n = len(bases)
    assert sorted(pairs) == list(range(n))
    m = min(row, key=lambda mask: vp(row[mask], p))
    v = vp(row[m], p)
    A = [pairs[i][(m >> i) & 1] for i in range(n)]
    edges = []
    for j in range(n):
        w = pairs[j][1-((m >> j) & 1)]
        for i in range(n):
            c = determinant(A[:i]+[w]+A[i+1:])
            if c:
                edges.append((j, i, vp(c, p)-v))
    dist = [0]*n
    for _ in range(n-1):
        for j, i, x in edges:
            dist[i] = min(dist[i], dist[j]+x)
    assert all(x+dist[j] >= dist[i] for j, i, x in edges)
    return tuple(u-min(dist) for u in dist)


def verify_minors(U, bases, weights, p, raw):
    """Compute all maximal minors by expansion in the last coordinate.
    No assumption about the minimum being transversal is made.
    """
    pairs = columns(U, bases)
    n = len(bases)
    cols = [w for i in range(n) for w in pairs[i]]
    tbl = {(): 1}
    for d in range(n):
        next_table = {}
        for S in combinations(range(2*n), d+1):
            next_table[S] = sum((-1)**(i+d)*cols[k][d]*tbl[S[:i]+S[i+1:]]
                                for i, k in enumerate(S) if cols[k][d])
        tbl = next_table
    assert len(tbl) == comb(2*n, n)
    for m in range(1 << n):
        assert raw.get(m, 0) == tbl[tuple(2*i+((m >> i) & 1) for i in range(n))]
    tx = vp(gcd(*raw.values()), p)
    old = min(vp(z, p) for z in tbl.values() if z)
    new = min(vp(z, p)+sum(weights[i//2] for i in S)
              for S, z in tbl.items() if z)
    assert old <= tx and new == tx+sum(weights)
    return tx-old
