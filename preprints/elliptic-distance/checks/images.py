"""Exact tests of the homomorphisms and the common-degree family.
Enumerates all maximal minors for small m. For larger m uses unimodular
column operations, tests the stated image degree and checks the linear
identity on arbitrary integer vectors. Standard library only.
"""
from itertools import combinations, product
from math import factorial, gcd, comb, prod
from random import Random

from lattices import Model, standard, ordered, estimate, smith, cat, vp, det


def degree(columns):
    # Reduce to a triangular basis by unimodular column operations.
    # A verified nonzero maximal minor B implies B Z^d lies in the
    # column lattice, by the adjugate formula. At step i the columns B e_j
    # for j>i only have zeroes in positions 0 through i, so they stay in
    # the projected kernel. Re-add them and reduce modulo B to bound sizes.
    B = abs(determinant(columns[::2]))
    assert B > 0
    active = [list(c) for c in columns]
    ans = 1
    for i in range(len(columns[0])):
        active = [[x % B for x in c] for c in active]
        pivot = [B*int(k == i) for k in range(len(columns[0]))]
        for j, v in enumerate(active):
            while v[i]:
                q = pivot[i] // v[i]
                pivot, v = v, [a-b*q if h == i else (a-b*q) % B
                               for h, (a, b) in enumerate(zip(pivot, v))]
            active[j] = v
        ans *= pivot[i]
    return abs(ans)


def maximal(columns):
    # All minors on the first d rows from those on the first d-1.
    table = {(): 1}
    for d in range(len(columns[0])):
        larger = {}
        for s in combinations(range(len(columns)), d+1):
            a = 0
            for i, index in enumerate(s):
                x = columns[index][d]
                if x:
                    y = x * table[s[:i]+s[i+1:]]
                    a += -y if (i+d) % 2 else y
            larger[s] = a
        table = larger
    return table


def tensor(u, w):
    return tuple(a*b for a in u for b in w)


def polynomial(roots, m):
    p = [1]
    for t in roots:
        p = [a-t*b for a, b in zip([0]+p, p+[0])]
    return tuple(p+[0]*(m+1-len(p)))


def vandermonde(s):
    return prod(y-x for x, y in combinations(s, 2))


def slopes(m, N):
    return [i*N for i in range(m+1)]


def data(m, N, spaced):
    t = slopes(m, N)
    Q = N**m*factorial(m)
    orders = [Q*(factorial(m)**(2*i) if spaced else 1) for i in range(m+1)]
    roots = [polynomial([0]*j if spaced or j == 1 else [0]*(j-1)+[N], m)
             for j in range(1, m)]
    ell = [polynomial(t[:i]+t[i+1:], m) for i in range(m+1)]
    pairs = [standard(x, b) for x, b in zip(t, orders)]
    pairs += [standard(0, 1)]*(m-1)
    cols = [tensor(u[1:], x) for u, pair in zip(ell, pairs) for x in pair]
    cols += [tensor(d[1:], u) for d in roots for u in [(Q, 0), (0, Q)]]
    return t, Q, Q**(m-1)*vandermonde(t), roots, ell, pairs, cols


def determinant(cols):
    """Signed fraction-free elimination."""
    n = len(cols)
    a = list(map(list, cols))
    sign = old = 1
    for i in range(n-1):
        if not a[i][i]:
            j = next((k for k in range(i+1, n) if a[k][i]), None)
            if j is None:
                return 0
            a[j], a[i] = a[i], a[j]
            sign *= -1
        for j in range(i+1, n):
            for k in range(i+1, n):
                x = a[j][k]*a[i][i]-a[j][i]*a[i][k]
                assert x % old == 0
                a[j][k] = x//old
        old = a[i][i]
    return sign*a[-1][-1]


def identity(m, N, rng):
    t, Q, D, roots, ell, pairs, cols = data(m, N, False)
    # Test on the specified external and repeated root lattices.
    def letter(pair):
        c, d = rng.randint(-4, 4), rng.choice([-2, -1, 1, 2])
        return tuple(c*x+d*y for x, y in zip(*pair))
    w = [letter(basis) for basis in pairs]
    F = determinant([tensor(u[1:], j) for u, j in zip(ell+roots, w)])
    V = vandermonde(t)
    assert F % V == 0
    one = polynomial([], m)

    def B(z):
        f = polynomial([z], m)
        return determinant([tensor(u, j) for u, j in zip(ell+[one]+roots[1:], w)]
                           + [tensor(f, (1, 0)), tensor(f, (0, 1))])

    a, b = B(0), B(N)
    assert b-a == N*F
    assert B(-N) == 2*a-b
    for idx, value in enumerate((a, b)):
        s = t[:idx]+t[idx+1:]
        small = [polynomial(s[:i]+s[i+1:], m-1) for i in range(m)]
        small += [polynomial([0]*i+[t[1-idx]], m-1) for i in range(m-2)]
        x = w[:idx]+w[idx+1:m+1]+w[m+2:]
        R = determinant([tensor(u[1:], j) for u, j in zip(small, x)])
        assert R % vandermonde(s) == 0
        g = prod(t[idx]-u for u in s)
        assert abs(value) == abs(det(w[idx], w[m+1])*g*R)
    return F != 0


def run():
    rng = Random(262626)
    ntests = minors = replays = 0
    for m in range(2, 14):
        for N in (1, 2, 3, 6, 12, 35, 128, 1001):
            for spaced in (False, True):
                t, Q, D, roots, ell, pairs, cols = data(m, N, spaced)
                assert degree(cols) == D
                assert abs(determinant(cols[::2])) == D
                ntests += 1
                if spaced:
                    for p in (2, 3, 5, 7, 11, 13):
                        marks = [0]*(m-1)+t
                        heights = [0]*(m-1)+[vp(b[1][1], p) for b in pairs[:m+1]]
                        assert ordered(p, marks, heights)
                        assert estimate(p, marks, heights) == vp(N, p)
                if m <= 3 or (m == 4 and N in (2, 6, 35)):
                    table = maximal(cols)
                    assert len(table) == comb(4*m, 2*m)
                    assert gcd(*table.values()) == D
                    minors += len(table)
                    # All transversals supply the image's projected class.
                    y = {}
                    for w in product((0, 1), repeat=2*m):
                        k = tuple(2*j+e for j, e in enumerate(w))
                        if table[k]:
                            y[sum(e << j for j, e in enumerate(w))] = table[k]//D
                    for p in (2, 3, 5, 7):
                        model = Model(p, pairs)
                        rows = list(model.lower())
                        # Only the spaced series needs the cyclic equality.
                        if spaced:
                            assert smith(rows, p)[0] == (0,)*(cat(m)-1)+(vp(N, p),)
                            assert smith(rows+[y], p)[0] == (0,)*cat(m)
                        else:
                            sy = {k: N*u for k, u in y.items()}
                            assert smith(rows+[sy], p)[0] == smith(rows, p)[0]
                        replays += 1
    print("Image degrees:", ntests, "through dimension 13")
    print("Individual maximal minors:", minors, "local image comparisons:", replays)
    ident = [identity(m, n, rng) for m in range(2, 14)
             for n in (2, 3, 10, 60, 128) for _ in range(4)]
    assert sum(ident) > len(ident)*3//4
    print("Affine determinant identities:", len(ident), "with nonzero slope:", sum(ident))


if __name__ == "__main__":
    run()
