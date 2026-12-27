"""Independent check of the three integral examples, using only cycles.json.

No imports from the construction or the Smith and Lie programs. Generate
the proper invariant lattices by determinants and products, checking each
by rank. Compute the multilinear part of each actual image by saturating
the full pullback. Test membership of multiples and generation by comparing
successive pivot ranks for the augmented and unaugmented lattices.
"""
from itertools import combinations, product
from math import comb, gcd, prod
from pathlib import Path
import json


def ordp(x, p):
    assert x
    e = 0
    while x % p == 0:
        x //= p
        e += 1
    return e


def catalan(size):
    return comb(size, size//2)//(size//2+1)


def reduced(V, p, digits):
    """Row echelon reduction over the local ring. Perform invertible
    row operations, then divide all remaining rows when all are divisible.
    Retain the already selected rows. A rectangular matrix of full row
    rank will yield the valuation of the maximal-minor ideal.
    """
    Q = p**digits
    R = [[x % Q for x in row] for row in V]
    n, m = len(R), len(R[0])
    e = cost = 0
    r = 0
    while r < n:
        a = next(((i, j) for i in range(r, n)
                  for j, x in enumerate(R[i]) if x % p), None)
        if a is None:
            assert Q > p
            Q //= p
            e += 1
            for i in range(r, n):
                R[i] = [x//p for x in R[i]]
            continue
        i, j = a
        R[i], R[r] = R[r], R[i]
        inv = pow(R[r][j], -1, Q)
        R[r] = [x*inv % Q for x in R[r]]
        for i in range(r+1, n):
            y = R[i][j]
            if y:
                R[i] = [(R[i][l]-y*R[r][l]) % Q for l in range(m)]
        cost += e
        r += 1
    return R, cost, Q


def minor(M, p, Q):
    # Compute a determinant modulo a prime power using unit pivots.
    n = len(M)
    factor = 1
    for j in range(n):
        while True:
            a = next(((r, s) for r in range(j, n) for s in range(j, n)
                      if M[r][s] % p), None)
            if a is not None:
                break
            factor *= p**(n-j)
            if factor % Q == 0:
                return 0
            for r in range(j, n):
                for s in range(j, n):
                    M[r][s] //= p
        r, s = a
        if j != r:
            M[j], M[r] = M[r], M[j]
            factor = -factor
        if j != s:
            for i in range(j, n):
                M[i][j], M[i][s] = M[i][s], M[i][j]
            factor = -factor
        v = M[j][j]
        factor *= v
        inv = pow(v, -1, Q)
        for i in range(j+1, n):
            c = M[i][j]*inv % Q
            if c:
                for l in range(j+1, n):
                    M[i][l] = (M[i][l]-c*M[j][l]) % Q
    return factor % Q


def image(U, T, D, p, Q):
    # Two pullback columns for each output factor. Use its actual pair
    # of period parameters T,D without choosing preferred local lifts.
    n = len(T)
    cols = []
    for i in range(n):
        cols.extend([[z for x in U[i] for z in (x, x*T[i])],
                     [z for x in U[i] for z in (0, x*D[i])]])
    W, e, available = reduced(list(zip(*cols)), p, 1536)
    assert available >= Q
    W = [[v % Q for v in row] for row in W]
    Wt = list(zip(*W))
    row = {}
    for S in range(1 << n):
        M = [list(Wt[2*i+((S >> i) & 1)]) for i in range(n)]
        z = minor(M, p, Q)
        if z:
            row[S] = z
    assert any(t % p for t in row.values())
    return row, e


def tensor(x, y):
    return {i | j: a*b for i, a in x.items() for j, b in y.items()}


def combine(x, a, y, b):
    return {i: z for i in x.keys() | y.keys()
            if (z := x.get(i, 0)*a-y.get(i, 0)*b)}


def primitive(row, Q):
    g = gcd(*row.values())
    assert g
    return {i: v for i, x in row.items() if (v := x//g % Q)}


def parts(A):
    for r in range(2, len(A), 2):
        for S in combinations(A[1:], r-1):
            yield (A[0],)+S, tuple(a for a in A[1:] if a not in S)


def unit_echelon(rows, p, Q):
    # Reduce modulo the chosen prime power before each elimination.
    pivots = {}
    for x in rows:
        v = {i: b for i, a in x.items() if (b := a % Q)}
        for i, w in pivots.items():
            if i in v:
                a = v[i]
                for j, z in w.items():
                    u = (v.get(j, 0)-a*z) % Q
                    if u:
                        v[j] = u
                    else:
                        v.pop(j, None)
        key = next((i for i, z in v.items() if z % p), None)
        if key is not None:
            c = pow(v[key], -1, Q)
            pivots[key] = {i: a*c % Q for i, a in v.items()}
    return list(pivots.values())


def levels(rows, p, Q, rank):
    # Recompute a full echelon at every level. If L has elementary
    # valuations a_i the next lattice has max(a_i-1,0).
    ranks = []
    while Q > 1:
        pivots = unit_echelon(rows, p, Q)
        ranks.append(len(pivots))
        if ranks[-1] == rank:
            return ranks
        assert ranks[-1] < rank
        more = []
        for x in rows:
            v = x.copy()
            for w in pivots:
                key = next(i for i, c in w.items() if c % p)
                # The key is the first unit in insertion order.
                if key in v:
                    a = v[key] % p
                    if a:
                        for j, z in w.items():
                            v[j] = (v.get(j, 0)-a*z) % Q
            assert all(a % p == 0 for a in v.values())
            v = {j: u for j, a in v.items() if (u := (a % Q)//p)}
            if v:
                more.append(v)
        Q //= p
        rows = pivots+more
    raise ValueError('No full rank at the available precision')


class Proper:
    def __init__(self, T, D, p, Q):
        self.T, self.D, self.p, self.Q = T, D, p, Q
        assert T[0] == 0 and T[1] != 0
        self.cache = {}
        self.joins = self.blocks = 0

    def raw(self, A):
        # Both possible degrees of the basic determinant. Use exact
        # integers on the actual period bases, in the supplied order.
        if A not in self.cache:
            def det(S):
                return prod(self.T[j]-self.T[i] for i, j in combinations(S, 2))
            row = {}
            for k in (len(A)//2-1, len(A)//2):
                for S in combinations(A, k):
                    C = tuple(i for i in A if i not in S)
                    z = (-1)**(k+sum(A.index(t) for t in S))
                    z *= prod(self.D[t] for t in S)*det(S)*det(C)
                    row[sum(1 << i for i in S)] = z
            self.cache[A] = row
        return self.cache[A]

    def candidates(self, A):
        yield primitive(self.raw(A), self.Q)
        if len(A) < 8 or A[:2] != (0, 1):
            return
        # Try the indicated shapes for ALL cuts without consulting
        # the exponent list. A missing direction fails the rank check.
        k = len(A)//2-3
        J = A[2:]
        for i in range(1, k+1):
            j = i+k+1
            for P in combinations(J[i:j-1], k-i):
                X = tuple(a for a in J[:j-1] if a not in P)
                Y = P+J[j-1:]
                a = tensor(self.raw(X+(0, 1)), self.raw(Y))
                b = tensor(self.raw(X), self.raw(Y+(0, 1)))
                z = combine(a, prod(self.T[l] for l in Y), b, prod(self.T[l] for l in X))
                self.joins += 1
                yield primitive(z, self.Q)

    def lower(self, I):
        basis = {}
        for r in range(2, len(I)+1, 2):
            for A in combinations(I, r):
                products = [tensor(x, y) for B, C in parts(A)
                            for x in basis[B] for y in basis[C]]
                if r == len(I):
                    return products
                others = unit_echelon(products, self.p, self.Q)
                if len(others) < catalan(r):
                    others.extend(self.candidates(A))
                    others = unit_echelon(others, self.p, self.Q)
                assert len(others) == catalan(r)
                self.blocks += 1
                basis[A] = others


def verify(data, p):
    T = [int(c['T']) for c in data['periods']]
    D = [int(c['D']) for c in data['periods']]
    n = len(T)
    Q = p**10
    rank = catalan(n)
    G = Proper(T, D, p, Q)
    lower = G.lower(tuple(range(n)))
    assert n == 12 and G.blocks == 2046 and len(lower) == 28182
    baseline = levels(lower, p, Q, rank)
    print('p', p, 'blocks', G.blocks, 'joins tried', G.joins,
          'products', len(lower), 'ranks', baseline, flush=True)
    additions = []
    for item in data['cycles']:
        U = [list(map(int, a)) for a in item['columns']]
        row, deg = image(U, T, D, p, Q)
        assert deg == item['degree_valuations'][str(p)]
        e = ordp(item['order'], p)
        additions.append((row, e))
    killed = [{i: z*p**e for i, z in row.items()} for row, e in additions]
    assert levels(lower+killed, p, Q, rank) == baseline
    assert levels(lower+[v for v, e in additions], p, Q, rank) == [rank]
    assert sum(rank-r for r in baseline) == sum(e for v, e in additions)
    print('Image tensors', len(additions), 'transversals', len(additions)*(1 << n),
          'generation, annihilation and total length passed.', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    examples = json.loads(Path(__file__).with_name('cycles.json').read_text())
    assert [[c['order'] for c in d['cycles']] for d in examples] == [
        [2]*8, [3, 27, 108, 432], [2**i for i in range(1, 9)]]
    for record in examples:
        for prime in record['local']:
            verify(record, prime['p'])
