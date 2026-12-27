"""Nonuniform orders in the addendum to Note XII.

No formula for the quotient is used in computing the Smith pivots.
The determinant route uses unit rank to certify all proper bases.
"""
from itertools import combinations
from math import prod, comb
from random import Random
import sys

from nested import cat, standard, vp, matching, truncated
from certificate import parts, unit_echelon, tensor


class Case:
    def start(self, p, m, u, t):
        self.p, self.m, self.u = p, m, u
        self.n = n = 2*m-2
        self.k = m-3
        self.s = self.cut = m-2
        self.I = tuple(range(2*m))
        self.ordinary = t
        assert len(t) == n and all(z % p for z in t)
        assert len(set(t)) == n
        self.d = d = [[0]*(n+1) for _ in range(n+1)]
        for i, j in combinations(range(1, n+1), 2):
            d[i][j] = d[j][i] = vp(t[i-1]-t[j-1], p)
        self.H = [sum(row) for row in d]

    def end(self, h, a, gap=1):
        self.h, self.x, self.y = h, h+self.u, h+self.u+gap
        self.v = self.y+h
        self.a = a
        self.r = [self.x, self.y]+a[1:]
        self.t = [0, self.p**h]+self.ordinary
        self.bases = [standard(t, self.p**z) for t, z in zip(self.t, self.r)]
        self.blocks = []
        for i in range(1, self.k+1):
            j = i+self.s
            x = self.v-a[j]+sum(self.d[j][j+1:])
            powers = [x-sum(self.d[j][l] for l in P)
                      for P in combinations(range(i+1, j), self.k-i)]
            self.blocks.append(powers)
            assert len(powers) == comb(self.k, i) and 0 <= min(powers) <= max(powers) <= self.M
        for i in range(1, self.n+1):
            assert a[i]-self.H[i] > self.u+self.M+self.C
            if i <= self.s:
                assert a[i]+self.H[i] < self.x-self.M
            else:
                assert a[i]-self.H[i] > self.y+self.M

    def target(self):
        out = [self.u]+sum(self.blocks, [])
        assert len(out) == 2**self.k
        return tuple(sorted(z for z in out if z))


class Separated(Case):
    def __init__(self, p, m, t):
        self.start(p, m, 1, t)
        H = max(self.H)
        step = 2*H+2
        self.M = self.C = M = m*step+H
        a = [0]+[2+2*M+H+i*(M+step) for i in range(self.s)]
        h = a[-1]+H+2*M+m*step+1
        v = 2*h+2
        a.extend(v-(self.n+1-j)*step for j in range(self.s+1, self.n+1))
        self.end(h, a)
        for j in range(1, self.n):
            assert (a[j+1]-self.H[j+1] >
                    a[j]+self.H[j]+(M if j <= self.s else 0))
        assert max(a[j]+self.H[j] for j in range(self.s+1, self.n-2)) < v-1


class Staircase(Case):
    def __init__(self, p, scale=1):
        assert scale >= 1
        # One set of slopes and depths that works at every p.
        u = 7*scale
        rho = [r*scale for r in [10, 9, 6, 5, 8, 7, 4, 3, 2, 1]]
        self.start(p, 6, u, [1+p**z for z in rho])
        self.M = 8*scale
        self.C = 3*scale+sum(max(8*scale-t, 0) for t in rho)
        a = [0, 92, 101, 116, 129, 338, 341, 345, 345, 344, 342]
        self.end(166*scale, [b*scale for b in a], gap=scale)
        for i, j in combinations(range(1, 5), 2):
            loss = sum(abs(self.d[i][t]-self.d[j][t])
                       for t in range(1, 11) if t not in (i, j))
            assert self.a[j]-self.a[i]-loss == 9*(j-i)*scale > self.M
        for j in range(5, 11):
            lam = self.a[j]-sum(rho[j:])+(10-j-3)*rho[j-1]
            assert lam == self.v-scale*[3, 2, 1, 1, 1, 1][j-5]
        assert self.blocks == [[scale*e for e in L] for L in [[5, 6, 8], [3, 4, 2], [1]]]


def variation(m, p=2):
    # Shorter heights than the binary construction in the paper.
    if m == 6:
        rho = list(range(1, 11))
    elif m == 7:
        rho = [1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 6]
    else:
        rho = [1 << j for j in range(2*m-2)]
    ex = Separated(p, m, [1+p**z for z in rho])
    assert len(set(ex.target())) == 2**(m-3)
    return ex


class Filtered:
    """Retain enough p-adic digits after removing the depth factors.
    Compute the determinant coefficients before selecting any unit basis.
    """
    def __init__(self, ex, precision):
        self.ex, self.p = ex, ex.p
        self.precision = precision
        self.Q = ex.p**precision
        self.R = self.Q*self.Q
        self.H = [[0]*len(ex.I) for _ in ex.I]
        self.U = [[0]*len(ex.I) for _ in ex.I]
        for i, j in combinations(ex.I, 2):
            a = ex.t[j]-ex.t[i]
            e = vp(a, ex.p)
            self.H[i][j] = e
            self.U[i][j] = (a//ex.p**e) % self.R
        self.cache = {}
        self.deltas = {}
        self.joins = self.count = self.maxloss = 0

    def delta(self, A):
        if A not in self.deltas:
            length, unit = 0, 1
            for i, j in combinations(A, 2):
                length += self.H[i][j]
                unit = unit*self.U[i][j] % self.R
            self.deltas[A] = (length, unit)
        return self.deltas[A]

    def raw(self, J):
        if J not in self.cache:
            assert tuple(sorted(J)) == J
            entries = []
            for k in [len(J)//2-1, len(J)//2]:
                for S in combinations(J, k):
                    A = tuple(i for i in J if i not in S)
                    d, f = self.delta(S)
                    e, g = self.delta(A)
                    val = d+e+sum(self.ex.r[i] for i in S)
                    sign = (-1)**(k+sum(J.index(i) for i in S))
                    entries.append((val, S, sign*f*g))
            c = min(v for v, S, x in entries)
            row = {sum(1 << i for i in S): x*self.p**(v-c) % self.R
                   for v, S, x in entries if v-c < 2*self.precision}
            self.cache[J] = c, row
        return self.cache[J]

    def join(self, X, Y):
        c, A = self.raw((0, 1)+X)
        d, B = self.raw(Y)
        e, C = self.raw(X)
        f, D = self.raw((0, 1)+Y)
        a, b = tensor(A, B), tensor(C, D)
        # Moving the pair to the front preserves the determinant sign.
        r = min(c+d, e+f)
        bY = prod(self.ex.t[i] for i in Y)*pow(self.p, c+d-r, self.R)
        bX = prod(self.ex.t[i] for i in X)*pow(self.p, e+f-r, self.R)
        z = {i: x for i in a.keys() | b.keys()
             if (x := (a.get(i, 0)*bY-b.get(i, 0)*bX) % self.R)}
        loss = min(vp(x, self.p) for x in z.values())
        assert loss <= self.precision
        self.joins += 1
        self.maxloss = max(loss, self.maxloss)
        return {i: u for i, x in z.items() if (u := x//self.p**loss % self.Q)}

    def candidates(self, J):
        yield self.raw(J)[1]
        if len(J) < 8 or J[:2] != (0, 1):
            return
        k, O = len(J)//2-3, J[2:]
        for i in range(1, k+1):
            j = i+k+1
            if O[i-1] > self.ex.s+1 or O[j-1] <= self.ex.s+1:
                continue
            for P in combinations(O[i:j-1], k-i):
                X = tuple(t for t in O[:j-1] if t not in P)
                Y = P+O[j-1:]
                yield self.join(X, Y)

    def lower(self):
        basis = {}
        I = self.ex.I
        for r in range(2, len(I), 2):
            for J in combinations(I, r):
                rows = (tensor(x, y) for A, B in parts(J)
                        for x in basis[A] for y in basis[B])
                pivots = unit_echelon(rows, self.p, self.Q)
                if len(pivots) < cat(r//2):
                    pivots.extend(self.candidates(J))
                    pivots = unit_echelon(pivots, self.p, self.Q)
                assert len(pivots) == cat(r//2), J
                basis[J] = pivots
                self.count += 1
        for A, B in parts(I):
            for x in basis[A]:
                for y in basis[B]:
                    yield tensor(x, y)


def check(ex, precision, direct=False):
    if direct:
        result, count = matching(ex, bound=precision)
        print('Matching calculation, precision', precision, end=' ')
    else:
        Z = Filtered(ex, precision)
        output, count = truncated(Z.lower(), ex.p, precision)
        assert len(output) == cat(ex.m)
        result = tuple(t for t in output if t)
        assert Z.count == 2**(2*ex.m-1)-2
        print('Determinant bases, precision', precision, 'blocks', Z.count,
              'joins', Z.joins, 'max loss', Z.maxloss, end=' ')
    print('p', ex.p, 'slots', 2*ex.m, 'rows', count, 'positive', result, flush=True)
    assert result == ex.target()


def run():
    for p in (2, 3):
        check(Staircase(p), 48)
    check(Staircase(2, 3), 100)
    check(Staircase(5, 2), 70)
    check(variation(6), 700)
    rng = Random(89207)
    for p in (2, 3, 7):
        for m in (4, 5):
            units = rng.sample([i for i in range(1, 100) if i % p], 2*m-2)
            ex = Separated(p, m, units)
            check(ex, ex.M+7)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    if not sys.argv[1:]:
        run()
    elif sys.argv[1:] == ['--fourteen']:
        check(variation(7), 1100)
        # Regression. Two paths give equal distances from ordinary
        # label 8. These heights do not yield sixteen distinct orders.
        rho = [1, 2, 3, 4, 5, 7, 8, 6, 9, 10, 11, 12]
        old = Separated(2, 7, [1+2**t for t in rho])
        assert old.target().count(688) == 2 and len(set(old.target())) == 15
        check(old, 1100)
    elif sys.argv[1:] == ['--matching']:
        for p in (2, 3):
            check(Staircase(p), 10, True)
    else:
        raise SystemExit('Usage: python3 -B branches.py [--fourteen | --matching]')
