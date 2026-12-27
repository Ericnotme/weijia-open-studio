"""A separate arithmetic audit for Hodge Note XII (Python 3.10+).

There are no imports from the paper's package. Compute rational
invariants by the weight and both Lie algebra equations in a common
plane. Transport onto the actual lattices, enlarge by dividing the
mod-p relations one layer at a time, and measure the ranks of the
successive layers of the product lattice. The final comparison uses
fixed expected lists. No matching or determinant basis is constructed.
"""
from fractions import Fraction as F
from functools import cache
from itertools import combinations, product
from math import comb, lcm
from random import Random


def rank_full(n):
    l = n//2
    return comb(n, l)-comb(n, l-1)


@cache
def invariant_equations(n):
    # Weight zero leaves n/2 copies of the second basis vector.
    l = n//2
    mid = [i for i in range(1 << n) if i.bit_count() == l]
    high = [i for i in range(1 << n) if i.bit_count() == l+1]
    low = [i for i in range(1 << n) if i.bit_count() == l-1]
    # Apply the infinitesimal map that sends e_2 to e_1.
    rows = [[F(int((mask & s) == s)) for s in mid] for mask in high]
    active = {}
    for row in rows:
        for j, pivot in active.items():
            if row[j]:
                factor = row[j]
                row = [x-factor*y for x, y in zip(row, pivot)]
        pos = next(j for j, x in enumerate(row) if x)
        active[pos] = [x/row[pos] for x in row]
    basis = []
    for c in range(len(mid)):
        if c in active:
            continue
        w = [F(int(i == c)) for i in range(len(mid))]
        for i, row in reversed(list(active.items())):
            assert w[i] == 0
            w[i] = -sum(a*b for a, b in zip(w, row))
        denom = lcm(*(x.denominator for x in w))
        v = [0]*(1 << n)
        for s, x in zip(mid, w):
            v[s] = int(x*denom)
        # Verify both the raising and lowering equations exactly.
        for mask in high+low:
            assert sum(v[s] for s in mid if (mask ^ s).bit_count() == 1) == 0
        basis.append(v)
    assert len(basis) == rank_full(n)
    return basis


def express(columns, raw):
    v = raw[:]
    for i, ((a, b), (c, d)) in enumerate(columns):
        delta = 1 << i
        for j in range(len(v)):
            if not j & delta:
                x, y = v[j], v[j+delta]
                v[j], v[j+delta] = a*x+b*y, c*x+d*y
    return {i: x for i, x in enumerate(v) if x}


def layer(rows, p, modulus=0):
    # At each layer record the independent mod-p vectors. All other
    # vectors can be reduced to multiples of p by integral operations.
    # Divide those residual vectors by p. The span of pivots and
    # divided vectors is (L intersect pA)/p, inside the ambient A.
    pivots, residual = {}, []
    for source in rows:
        v = source.copy()
        for j, u in pivots.items():
            if v.get(j, 0) % p:
                z = v[j]*pow(u[j], -1, p) % p
                if z > p//2:
                    z -= p
                for i, t in u.items():
                    q = v.get(i, 0)-z*t
                    if modulus:
                        q %= modulus
                    if q:
                        v[i] = q
                    else:
                        v.pop(i, None)
                assert v.get(j, 0) % p == 0
        key = next((i for i, q in v.items() if q % p), None)
        if key is not None:
            pivots[key] = v
        elif v:
            residual.append({i: q//p for i, q in v.items() if q})
    return list(pivots.values()), residual


def saturated(columns, p):
    data = [express(columns, v) for v in invariant_equations(len(columns))]
    while True:
        pivot, more = layer(data, p)
        assert len(pivot)+len(more) == rank_full(len(columns))
        if not more:
            return pivot
        data = pivot+more


def lift(v, places, mod):
    return {sum(1 << x for t, x in enumerate(places) if i >> t & 1): q % mod
            for i, q in v.items() if q % mod}


def products(columns, p, mod):
    n = len(columns)
    for l in range(2, n, 2):
        for t in combinations(range(1, n), l-1):
            A = (0,)+t
            B = tuple(i for i in range(n) if i not in A)
            left, right = [[lift(v, places, mod) for v in
                            saturated([columns[i] for i in places], p)]
                           for places in (A, B)]
            for a, b in product(left, right):
                yield {i | j: x*y % mod for i, x in a.items() for j, y in b.items()
                       if x*y % mod}


def compute(columns, p, bound=12):
    n = len(columns)
    target = rank_full(n)
    mod = p**bound
    data = products(columns, p, mod)
    out, sizes = [], []
    for e in range(bound):
        pivots, more = layer(data, p, mod)
        r = len(pivots)
        assert len(out) <= r <= target
        sizes.append(r)
        out.extend([e]*(r-len(out)))
        if r == target:
            return tuple(t for t in out if t), sizes
        mod //= p
        data = pivots+more
    raise ArithmeticError('More precision required')


def planes(p, h, x, y, depths, seed):
    rng = Random(seed)
    def affine(b, d):
        return (1, b), (0, p**d)
    cols = [affine(0, x), affine((1+p)*p**h, y)]
    starts = list(range(1 if h else 2, p))+[None]
    rng.shuffle(starts)
    for d in depths:
        if d == 0:
            cols.append(((1, 0), (0, 1)))
            continue
        b = starts.pop()
        cols.append(affine(b+p*rng.randint(-2, 3), d) if b is not None
                    else ((0, 1), (p**d, 0)))
    for i, (u, v) in enumerate(cols):
        for _ in range(rng.randrange(3)):
            z = rng.randint(-2, 2)
            u, v = v, (u[0]+z*v[0], u[1]+z*v[1])
        cols[i] = u, v
    rng.shuffle(cols)
    return cols


CASES = [
    (2, 3, 4, 6, [3, 7], (1,)),
    (3, 1, 4, 4, [0, 3, 4, 5], ()),
    (5, 2, 3, 3, [2, 4, 4, 5], (1,)),
    (5, 6, 8, 9, [11, 12, 13, 13], (4,)),
    (7, 0, 3, 5, [1, 2, 4, 5, 5, 6], (1,)),
    (7, 6, 8, 9, [4, 12, 12, 13, 14, 15], (2, 4)),
    (7, 6, 6, 6, [3, 3, 9, 9, 9, 9], (3,)),
    (7, 8, 10, 12, [6, 6, 16, 16, 16, 16], (2, 4)),
    (7, 6, 8, 10, [6, 7, 10, 11, 12, 13], (2,)),
    (7, 6, 8, 10, [2, 2, 12, 12, 12, 12], (2,)),
    (7, 4, 6, 7, [3, 4, 9, 10, 11, 12], (1, 2)),
    (7, 4, 6, 7, [4, 5, 10, 10, 11, 12], (1, 2)),
    (2, 4, 6, 7, [0, 0, 0, 0, 2, 3], ()),
    (11, 7, 8, 9, [0, 4, 6, 12, 13, 14, 14, 15], ()),
    (11, 7, 8, 9, [1, 4, 6, 12, 13, 14, 14, 15], (1, 1)),
    (11, 7, 8, 9, [2, 4, 6, 12, 13, 14, 14, 15], (1, 1, 1, 2))
]


if __name__ == '__main__':
    import sys
    if not __debug__:
        raise SystemExit('Enable assertions.')
    checked = 0
    for seed, (p, h, x, y, a, expected) in enumerate(CASES):
        if '--small' in sys.argv and len(a)>6:
            continue
        result, ranks = compute(planes(p, h, x, y, a, seed), p)
        print('case', seed+1, 'p', p, 'slots', len(a)+2,
              'layer ranks', ranks, 'positive exponents', result, flush=True)
        assert result == expected, (p, h, x, y, a, result, expected)
        checked += 1
    print('Lie equation checks passed:', checked)
