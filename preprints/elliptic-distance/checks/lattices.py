"""Integer linear algebra for Note XI. Python 3.10+ with the standard library.
The input is a list of slots. A slot has two columns in a common rational plane.
Columns of the coefficient matrix are bit masks specifying one input per slot.
Smith reduction uses no distance formula. The test harness compares
the independent results with the formula after reduction.
"""
from functools import cache
from itertools import combinations, product
from math import gcd, comb


def vp(a, p):
    if not a:
        return float('inf')
    if p == 2:
        return (a & -a).bit_length()-1
    v = 0
    while a % p == 0:
        a //= p
        v += 1
    return v


def primitive(row, p, saturate=True):
    row = {k: v for k, v in row.items() if v}
    if not row:
        return row
    g = gcd(*row.values())
    if not saturate:
        g //= p**vp(g, p)
    if g == 1:
        return row
    return {k: v//g for k, v in row.items()}


def smith(rows, p, saturate=False):
    """Return exponents and pivot rows. The latter span the requested
    module over Z_(p), or its saturation if saturate=True. Clearing the
    rest of the pivot row by column operations does not affect subsequent
    rows because their pivot entries have already been cleared.
    """
    active = [primitive(a, p, saturate) for a in rows if a]
    pivots, powers = [], []
    while active:
        h = float('inf')
        for i, a in enumerate(active):
            for j, c in a.items():
                k = vp(c, p)
                if k < h:
                    h, u, t = k, i, j
                    if not h:
                        break
            if not h:
                break
        assert h < float('inf') and (not saturate or h == 0)
        a = active.pop(u)
        pivots.append(a)
        powers.append(h)
        rest = []
        for b in active:
            if t not in b:
                rest.append(b)
                continue
            d = gcd(a[t], b[t])
            r, s = a[t]//d, b[t]//d
            assert r % p
            c = {j: v*r for j, v in b.items()}
            for j, v in a.items():
                c[j] = c.get(j, 0)-s*v
            c = primitive(c, p, saturate)
            if c:
                rest.append(c)
        active = rest
    assert sorted(powers) == powers
    return tuple(powers), pivots


def det(u, v):
    return u[0]*v[1]-u[1]*v[0]


def times(a, b):
    # Only for disjoint sets of slots
    return {i+j: x*y for i, x in a.items() for j, y in b.items()}


def project(row, powers):
    ans = {}
    for mask, c in row.items():
        v = sum(s for i, s in enumerate(powers) if mask >> i & 1)
        ans[v] = ans.get(v, 0) + c
    return {i: u for i, u in ans.items() if u}


@cache
def arcs(slots):
    if not slots:
        return [()]
    return [((slots[0], slots[j]),)+a+b
            for j in range(1, len(slots), 2)
            for a in arcs(slots[1:j])
            for b in arcs(slots[j+1:])]


def cat(m):
    return comb(2*m, m)//(m+1)


class Model:
    def __init__(self, p, bases):
        self.p = p
        self.bases = bases
        self.I = tuple(range(len(bases)))
        self.pairs = {}
        self.cache = {}
        for i, j in combinations(self.I, 2):
            self.pairs[i, j] = primitive({
                (a << i)+(b << j): det(bases[i][a], bases[j][b])
                for a, b in product(range(2), repeat=2)}, p, False)

    def match(self, pairing):
        a = {0: 1}
        for pair in pairing:
            a = times(a, self.pairs[tuple(sorted(pair))])
        return a

    def rational(self, slots):
        return [self.match(pairing) for pairing in arcs(slots)]

    def full(self, slots):
        if slots not in self.cache:
            rows = self.rational(slots)
            _, sat = smith(rows, self.p, True)
            assert len(sat) == cat(len(slots)//2)
            self.cache[slots] = sat
        return self.cache[slots]

    def lower(self):
        """All partitions into two proper even parts, counted once."""
        for k in range(2, len(self.I), 2):
            for block in combinations(self.I, k):
                if 0 not in block:
                    continue
                other = tuple(j for j in self.I if j not in block)
                for x, y in product(self.full(block), self.full(other)):
                    yield times(x, y)


def standard(t, m):
    return ((1, t), (0, m))



def estimate(p, t, r):
    """Distance formula. Entries in t are affine slopes."""
    m = len(r)//2
    a, b = range(m-1), range(m-1, 2*m)
    def d(i, j):
        return min(r[i], r[j], vp(t[i]-t[j], p))
    h = min(d(j, k) for j, k in combinations(b, 2))
    return min(r[i]+h-min(d(i, j) for j in b)-max(d(i, j) for j in b)
               for i in a)


def ordered(p, t, r):
    def d(i, j):
        return min(r[i], r[j], vp(t[i]-t[j], p))
    I = range(len(t))
    return all(r[j]-r[i] >= sum(abs(d(i, k)-d(j, k))
                               for k in I if k != i and k != j)
               for i, j in combinations(I, 2))


def random_tree(p, m, rng, mode):
    n = 2*m
    if mode == 0:
        # Repeated copies of one marked vertex with a single long
        # branch containing all the remaining marks.
        h = rng.randint(0, 4)
        k = rng.randrange(m)
        t = [0]*k+[1+i*p**h for i in range(n-k)]
        r = [0]*k
    elif mode == 1:
        t = rng.sample(range(p**6), n)
        r = []
    elif mode == 2:
        # The case of equal depths and no shared edges, if possible.
        if p >= n:
            t = list(range(n))
            return t, [rng.randrange(1, 7)]*n
        k = min(p, n)
        t = [0]*(n-k)+list(range(k))
        return t, [0]*(n-k)+[rng.randrange(1, 7)]*k
    else:
        # All labels at the same vertex.
        return [0]*n, [0]*n
    s = len(r)
    if s == 0:
        rng.shuffle(t)
    # Fix the desired pairwise lengths first. All positive depths
    # must at least reach those vertices.
    def d(i, j):
        return 0 if min(i, j) < s else vp(t[i]-t[j], p)
    for j in range(s, n):
        low = max(d(j, i) for i in range(n) if i != j)
        for i in range(j):
            low = max(low, r[i]+sum(abs(d(i, k)-d(j, k)) for k in range(n)
                                    if k != i and k != j))
        r.append(low+rng.randrange(3))
    return t, r


def run():
    from random import Random
    rng = Random(20261226)
    for m, count in ((2, 500), (3, 300), (4, 100), (5, 6)):
        results = {}
        for j in range(count):
            p = rng.choice([2, 3, 5, 7, 11])
            t, r = random_tree(p, m, rng, j % 4)
            assert ordered(p, t, r)
            e = estimate(p, t, r)
            bases = [standard(z, p**d) for z, d in zip(t, r)]
            got = smith(Model(p, bases).lower(), p)[0]
            assert got == (0,)*(cat(m)-1)+(e,), (p, t, r, e, got)
            results[bool(e)] = results.get(bool(e), 0)+1
        print(2*m, "slots:", count, "full Smith checks,",
              results.get(True, 0), "positive distances", flush=True)


if __name__ == "__main__":
    run()
