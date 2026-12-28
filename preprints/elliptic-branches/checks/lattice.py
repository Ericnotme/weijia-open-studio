"""Direct integer calculations with tensor coordinates. Python 3.10+.
The underlying Smith reduction is reused from Notes XI and XII. No valuations
predicted by the new construction are used in computing these lists.
"""
from functools import cache
from itertools import combinations, product
from math import gcd, comb


def vp(a, p):
    if not a:
        return float('inf')
    if p == 2:
        return (a & -a).bit_length()-1
    # Divide blocks of powers at once for large discriminants.
    if a % p:
        return 0
    a //= p
    v, jump = 1, 1
    while a % (p**jump) == 0:
        a //= p**jump
        v += jump
        jump *= 2
    jump //= 2
    while jump:
        if a % (p**jump) == 0:
            a //= p**jump
            v += jump
        jump //= 2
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
