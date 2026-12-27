"""Concrete quotients E_i and maps E^m to their product.

Print audited sample data with --emit. All entries of the column
matrices and period-lattice parameters are integers. The integer
columns are given as lists of length m, indexed by the output curves.
"""
import json
import sys
from itertools import combinations
from math import prod

from audit import Audit
from nested import Nested, standard, vp
from determinants import columns, determinant, balance, veronese, bits
from coupled import joined
from branches import Staircase


def crt(values):
    """One integer lifting residues given as pairs (modulus, value)."""
    r, modulus = 0, 1
    for m, x in values:
        r += modulus*((x-r)*pow(modulus, -1, m) % m)
        modulus *= m
    assert 0 <= r < modulus and all((r-x) % m == 0 for m, x in values)
    return r


def primitive_inputs(ex):
    # Choose one unit coordinate on each desired local generator.
    a = Audit(ex)
    a.basic()
    data = []
    if ex.u:
        data.append((ex.u, a.first[a.I], a.contents[a.I],
                     veronese(ex.I, ex.bases)))
    for i, S, X, Y in a.canonical(a.I):
        # Marginal of the last ordinary red in Y. Works also when
        # different choices of P within one group have different orders.
        prefix = Y[:len(Y)//2-2]
        margin = a.contents[bits(Y)]-a.cost(bits(Y), bits(prefix))
        power = ex.v-margin
        if not power:
            continue
        U = joined(X, Y, [b[0] for b in ex.bases])
        c = a.contents[bits(X)]+a.contents[bits(Y)]+ex.u+power
        data.append((power, S, c, U))
    data.sort(key=lambda x: (x[0], x[1]))
    assert tuple(e for e, S, c, U in data) == ex.target()
    return data


def pad(ex):
    # A direct sum for the partition into adjacent pairs, including
    # the special pair. Its primitive normalization is a lower product.
    U = {i: tuple(int(j == i//2) for j in range(ex.m)) for i in ex.I}
    return (0, 0, sum(vp(ex.t[i]-ex.t[i+1], ex.p)
                      for i in range(0, len(ex.I), 2)), U)


def value(W, mask):
    return determinant(W[i][(mask >> i) & 1] for i in range(len(W)))


def scale(ex, item):
    e, S, c, U = item
    z = value(columns(U, ex.bases), S)
    assert vp(z, ex.p) == c
    # The proof supplies the minimizing transversal S. All exchanges
    # are checked below, over the simultaneous integral lattices.
    shifts = balance(U, ex.bases, ex.p, {S: z})
    expected = c+sum(shifts)
    new = [[x*ex.p**shifts[i] for x in U[i]] for i in ex.I]
    return expected, new


def exchanges(A, B):
    """Fraction-free Gauss-Jordan on [A | B] with column inputs.
    Return det(A) and the single replacement determinants in adj(A) B.
    """
    n = len(A)
    table = [list(row) for row in zip(*(A+B))]
    sign = previous = 1
    for j in range(n):
        k = next(i for i in range(j, n) if table[i][j])
        if k != j:
            table[j], table[k] = table[k], table[j]
            sign = -sign
        pivot = table[j][j]
        for i in range(n):
            if i == j:
                continue
            val = table[i][j]
            for l in range(2*n):
                if l != j:
                    z, r = divmod(pivot*table[i][l]-val*table[j][l], previous)
                    assert not r
                    table[i][l] = z
            table[i][j] = 0
        previous = pivot
    assert all(table[i][j] == previous*int(i == j)
               for i in range(n) for j in range(n))
    return sign*previous, [[sign*z for z in row[n:]] for row in table]


def audit_index(U, bases, p, S, expected):
    """Direct comparison of a chosen basis against every unused column.
    By Cramer's rule, this tests the valuation of the maximal-minor ideal
    and therefore the p-part of the degree onto the image.
    """
    W = columns(U, bases)
    A = [W[i][(S >> i) & 1] for i in range(len(W))]
    B = [W[i][1-((S >> i) & 1)] for i in range(len(W))]
    d, E = exchanges(A, B)
    assert d == determinant(A) and vp(d, p) == expected
    for i in range(len(W)):
        for j in range(len(W)):
            assert vp(E[i][j], p) >= expected
            if (i+j) % len(W) == 0:
                assert E[i][j] == determinant(A[:i]+[B[j]]+A[i+1:])
    return W


def produce(local, verbose=False):
    m = local[0].m
    I = local[0].I
    assert all(x.m == m for x in local)
    assert len(set(x.p for x in local)) == len(local)
    D = [prod(x.p**x.r[i] for x in local) for i in I]
    T = [crt([(x.p**x.r[i], x.t[i]) for x in local]) for i in I]
    actual = [standard(t, d) for t, d in zip(T, D)]
    assert len(set(zip(T, D))) == len(D)
    for x in local:
        for i, j in combinations(I, 2):
            r = min(x.r[i], x.r[j], vp(T[i]-T[j], x.p))
            assert r == vp(x.t[i]-x.t[j], x.p)
            assert x.r[i]+x.r[j] > 2*r
    items = [primitive_inputs(x) for x in local]
    d = max(map(len, items))
    lists = [[pad(x)]*(d-len(L))+L for x, L in zip(local, items)]
    cycles = []
    for l in range(d):
        scaled = [scale(x, L[l]) for x, L in zip(local, lists)]
        moduli = [x.p**(c+x.M) for x, (c, _) in zip(local, scaled)]
        U = {i: tuple(crt([(mod, B[i][j]) for mod, (_, B) in zip(moduli, scaled)])
                      for j in range(m)) for i in I}
        order = prod(x.p**L[l][0] for x, L in zip(local, lists))
        degrees = {}
        for x, (c, B), L in zip(local, scaled, lists):
            p = x.p
            e, S, _, _ = L[l]
            W = audit_index(U, actual, p, S, c)
            degrees[str(p)] = c
            # CRT used the output columns, without changing the inputs.
            # Test the original local bases against the predicted maps.
            W0 = columns(U, x.bases)
            assert vp(value(W0, S), p) == c
            for j, (a, mask, _, _) in enumerate(L):
                if not a:
                    continue
                v = vp(value(W0, mask), p)
                if j == l:
                    assert e and v == c
                else:
                    assert v >= c+a
            assert all((U[i][j]-B[i][j]) % (p**(c+x.M)) == 0
                       for i in I for j in range(m))
        cycles.append({'order': order, 'degree_valuations': degrees,
                       'columns': [[str(z) for z in U[i]] for i in I]})
    orders = [row['order'] for row in cycles]
    assert all(b % a == 0 for a, b in zip(orders, orders[1:]))
    if verbose:
        print('Primes', tuple(x.p for x in local), 'slots', len(I),
              'orders', tuple(orders))
        print('Output maps', d, 'degree valuations',
              tuple(tuple(cycle['degree_valuations'].values()) for cycle in cycles))
        print('Single-column exchanges', d*len(I)**2*len(local), flush=True)
    return dict(m=m, slots=['alpha', 'beta']+list(range(1, 2*m-1)),
                local=[dict(p=x.p, u=x.u, w=x.w, q=x.cut-x.s)
                       if isinstance(x, Nested) else dict(p=x.p, case='staircase')
                       for x in local],
                periods=[dict(T=str(t), D=str(d)) for t, d in zip(T, D)],
                cycles=cycles)


def run(emit):
    examples = [[Nested(2, 1, [1, 1, 1])],
                [Nested(2, 2, [0, 0, 4], skip=2),
                 Nested(3, 0, [0, 3, 1], skip=1)],
                [Staircase(2)]]
    rows = [produce(local, not emit) for local in examples]
    assert [r['order'] for r in rows[0]['cycles']] == [2]*8
    assert [r['order'] for r in rows[1]['cycles']] == [3, 27, 108, 432]
    assert [r['order'] for r in rows[2]['cycles']] == [2**i for i in range(1, 9)]
    if emit:
        print(json.dumps(rows, indent=2))


if __name__ == '__main__':
    if not __debug__ or sys.argv[1:] not in ([], ['--emit']):
        raise SystemExit('Usage: python3 -B cycles.py [--emit]')
    run(bool(sys.argv[1:]))
