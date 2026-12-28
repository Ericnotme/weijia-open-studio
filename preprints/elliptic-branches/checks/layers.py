"""Note XIII. A second arithmetic route for the worked examples.

Adapted from Note XII's checks/lie.py. No other code in this package is
imported. Solve the weight-zero and raising/lowering equations on each
needed support. Compute primitive pair spaces by saturation, then multiply
them recursively. Compute ranks of successive layers of each lattice by
dividing mod-p relations instead of taking Smith pivots. All ranks must
be exhausted inside the prescribed precision. The numbers to compare
against are used only after the calculation.
"""
from fractions import Fraction as F
from functools import cache
from itertools import combinations, product
from math import comb, lcm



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

def divisors(columns, p, mod):
    # First compute every pair space from the Lie equations. The possible
    # partners of the least unused index give a recursion with no repeats.
    sites = tuple(range(len(columns)))
    generators = {}
    for i, j in combinations(sites, 2):
        v, = saturated([columns[i], columns[j]], p)
        generators[i,j] = lift(v, (i,j), mod)
    def multiply(rest, row):
        if not rest:
            yield row
            return
        i = rest[0]
        for t in range(1, len(rest)):
            g = generators[i,rest[t]]
            yield from multiply(rest[1:t]+rest[t+1:], {
                u | v: x*y % mod for u,x in g.items()
                for v,y in row.items() if x*y % mod})
    yield from multiply(sites, {0:1})


def compute(L, p, make, bound=13):
    goal = rank_full(len(L))
    mod = p**bound
    rows = list(make(L,p,mod))
    assert len(rows) == (105 if make is divisors else 280)
    ranks = []
    out = []
    for e in range(bound):
        piv, quot = layer(rows,p,mod)
        assert len(out) <= len(piv) <= goal
        ranks.append(len(piv))
        out.extend([e]*(len(piv)-len(out)))
        if len(out) == goal:
            return out, ranks
        rows = piv+quot
        mod //= p
    raise ArithmeticError('More precision required')


def planes(t, r, p):
    return [((1,z),(0,p**d)) for z,d in zip(t,r)]


def test():
    fixed = [0,1,2,3,3,4,4,5,5]
    changing = [
        [5,6,6,7,6], [5,6,6,7,6], [5,6,6,7,6], [4,5,6,7,6],
        [3,4,5,6,6], [2,3,4,5,5], [1,2,3,4,4], [0,1,2,3,3]]
    for h in range(8):
        L = planes([1,2,3,4,5,6,0,7**h], range(1,9), 7)
        if not h:
            L[-1] = ((0,1),(7**8,0))
        D, r = compute(L, 7, divisors)
        Pi, s = compute(L, 7, products)
        assert D == sorted(fixed + changing[h])
        assert Pi == [0]*13 + [int(h<7)]
        print('h',h,'ranks',r,s,'index valuations',sum(D),sum(Pi))
    L = planes([27,5,86,13,662,48,120,40], [5,4,10,4,10,8,7,6], 2)
    D, r = compute(L, 2, divisors)
    assert D == [0,1,2,3,3,4,4,5,5,5,6,7,7,7]
    print('p = 2, tied example, ranks',r,'index valuation',sum(D))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    test()
