"""A second check of the growth examples in small dimension.

This uses the raw tensor coefficients of every non-crossing matching
on every complementary proper block. We isolate homogeneous initial
forms by fraction-free elimination, verifying for the given depth L
that they form a basis modulo p. The cost formula, interpolation, and
the colouring algorithm are not used in finding these bases.
"""
from math import gcd
from itertools import product
from lattice import Model, vp, cat, times, primitive
from marks import Example


def by_degree(rows, p, L, precision, depth):
    """Give rows of weight d the value L*d before normalization.
    The initial degrees are found by elimination, then checked
    against L. Precision is the number of powers of p retained."""
    data = [primitive(row, p) for row in rows]
    basis = []
    degree_seen, pivots = [], []
    smallest_L = 0
    while data:
        d = min(s.bit_count() for row in data for s in row)
        k = next(i for i, row in enumerate(data) if any(
                 s.bit_count() == d for s in row))
        A = data.pop(k)
        e, t = min((vp(z, p)+depth(s), s) for s, z in A.items() if s.bit_count() == d)
        for s, z in A.items():
            h = s.bit_count()-d
            if h:
                need = (precision+e-vp(z, p)-depth(s)+h-1)//h
                smallest_L = max(smallest_L, need)
                assert need <= L
        # Store only the surviving coefficients, with their p-parts removed.
        base = {}
        for s, z in A.items():
            shift = depth(s)-e
            if s.bit_count() == d and shift < precision:
                if shift < 0:
                    scaled, remainder = divmod(z, p**(-shift))
                    assert not remainder
                else:
                    scaled = z*p**shift
                if scaled % p**precision:
                    base[s] = scaled % p**precision
        assert base[t] % p and all(other not in base for other in pivots)
        pivots.append(t)
        basis.append(base)
        degree_seen.append(d)
        for j, row in enumerate(data):
            if t not in row:
                continue
            u, v = row[t], A[t]
            g = gcd(u, v)
            u, v = u//g, v//g
            b = {s: v*z for s, z in row.items()}
            for s, z in A.items():
                b[s] = b.get(s, 0)-u*z
            data[j] = primitive(b, p)
            assert data[j]
    assert degree_seen == sorted(degree_seen)
    return basis, smallest_L, degree_seen


class Rank:
    def __init__(self, p):
        self.p = p
        self.rows = {}

    def insert(self, row):
        p = self.p
        r = {s: z % p for s, z in row.items() if z % p}
        while r:
            t = min(r)
            if t not in self.rows:
                f = pow(r[t], -1, p)
                self.rows[t] = {s: f*z % p for s, z in r.items()}
                return True
            c = r[t]
            for s, z in self.rows[t].items():
                w = (r.get(s, 0) - c*z) % p
                if w:
                    r[s] = w
                else:
                    r.pop(s, None)
        return False


def inspect(ex):
    base = Model(ex.p, ex.bases)
    threshold = comparisons = blocks = 0
    indices = ex.indices
    pi = Rank(ex.p)
    for A, B in ex.splits():
        tables = []
        for J in (A, B):
            rows = base.rational(J)
            coeffs, q, degrees = by_degree(rows, ex.p, ex.L, ex.a, ex.depth)
            threshold = max(q, threshold)
            assert len(coeffs) == cat(len(J)//2)
            rank = Rank(ex.p)
            assert all(rank.insert(u) for u in coeffs)
            assert degrees.count(len(J)//2-1) == 1 and max(degrees) == len(J)//2-1
            tables.append(coeffs)
            blocks += 1
        for x, y in product(*tables):
            z = times(x, y)
            assert all(z.get(s, 0) % ex.p**ex.a == 0 for s in indices)
            pi.insert(z)
            comparisons += 1
    deficiency = cat(ex.m)-len(pi.rows)
    assert blocks == 2**(2*ex.m-1)-2
    assert deficiency == len(indices)
    print('m =', ex.m, 's =', ex.s, 'p =', ex.p, 'a =', ex.a,
          'blocks', blocks, 'products', comparisons, 'sufficient shift', threshold,
          'rank mod p', len(pi.rows), 'codimension', deficiency, flush=True)


if __name__ == '__main__':
    import sys
    configs = [(4, 2, 1), (4, 3, 3), (5, 2, 2), (5, 11, 1), (6, 13, 1)]
    if '--cuts' in sys.argv:
        configs = [(6, 13, 1, s) for s in range(11)]
    if '--dyadic' in sys.argv:
        configs = [(6, 2, 1, 4)]
    for config in configs:
        inspect(Example(*config))
