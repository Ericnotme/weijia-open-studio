"""Tests for the coefficient functionals in Note XII.

Use 0,1 for the special labels. The i-th ordinary label in the paper
has bit number i+1. All coefficients are exact signed integers. The
functional is assembled modulo its proposed order. A nonzero value on
a lower product or a nonunit determinant on the generators fails.
"""
from functools import lru_cache
from itertools import combinations
from math import prod
from random import Random
from lattice import Model, standard, vp
from determinants import bits, determinant, columns
from coupled import joined
from indices import exponents
from marks import splits


def labels(mask):
    while mask:
        w = mask & -mask
        yield w.bit_length()-1
        mask -= w


class Test:
    def __init__(self, p, h, x, y, a, rng):
        self.p, self.h = p, h
        self.x, self.y, self.a = x, y, sorted(a)
        self.m = len(a)//2+1
        self.k = self.m-3
        self.I = tuple(range(2*self.m))
        self.W = self.I[2:]
        self.O = bits(self.W)
        self.R = [x, y]+self.a
        assert p > len(a)+1 and 0 <= h <= x <= y
        self.t = [0, p**h]+[v+p*rng.randint(-2, 2)
                              for v in rng.sample(range(2, p), len(a))]
        self.base = [standard(t, p**r) for t, r in zip(self.t, self.R)]
        self.depth = lru_cache(None)(lambda s: sum(self.R[i] for i in labels(s)))
        self.delta = lru_cache(None)(lambda s: prod(self.t[j]-self.t[i]
                                      for i, j in combinations(labels(s), 2)))
        self.detectors = []
        self.make_secondary()
        self.make_top()
        assert tuple(sorted(e for e, _, _ in self.detectors)) == exponents(h, x, y, a)

    def raw(self, J, S):
        # All sets are bit masks, in natural order.
        n, r = J.bit_count()//2, S.bit_count()
        if r not in (n-1, n):
            return 0
        sign = (-1)**(r+sum((J % (1 << i)).bit_count() for i in labels(S)))
        return sign*self.delta(S)*self.delta(J ^ S)

    def minimum(self, J):
        marked = J & 3 == 3
        def price(i):
            if marked and i < 2:
                return self.R[i]+(-self.h if i == 0 else self.h)
            return self.R[i]
        return bits(sorted(labels(J), key=price)[:J.bit_count()//2-1])

    def val(self, J):
        S = self.minimum(J)
        return self.depth(S)+vp(self.raw(J, S), self.p)

    def make_top(self):
        a, y, x, u = self.a, self.y, self.x, self.x-self.h
        r = a[self.m-3] if self.m >= 3 else 0
        e = min(a[0], x, u+max(0, r-y))
        if not e:
            return
        terms = {self.minimum(self.O+3): 1}
        if a[0] > u and r >= y+self.h and self.m >= 3:
            terms = {3+bits(self.W[:self.m-3]): 1}
        elif a[0] > u and y < r < y+self.h:
            mask = bits(self.W[:self.m-2])
            terms = {mask+1: 1, mask: self.p**u}
        self.detectors.append((e, terms, None))

    def make_secondary(self):
        a, y, x, h = self.a, self.y, self.x, self.h
        for d in range(self.k):
            i, j = d+2, d+self.k+3
            A, B = self.R[i], self.R[j]
            e = min(a[0], A-x+h, x-A, B-y, y+h-B)
            if e <= 0:
                continue
            mod = self.p**e
            add = A+B < x+y
            prefix, middle = bits(range(2, i)), tuple(range(i+1, j))
            for P in combinations(middle, self.k-1-d):
                X = prefix+(1 << i)+bits(v for v in middle if v not in P)
                Y = self.O ^ X
                if add:
                    S = prefix+(1 << i)+bits(P)+(1 << j)
                    W = (self.O ^ S)+(1 << j)
                    roots = tuple(range(2, i))+tuple(range(j+1, len(self.I)))
                else:
                    S = prefix+bits(P)
                    W = S+(1 << i)
                    roots = tuple(range(2, i))
                terms = {}
                for k, v in enumerate(labels(W)):
                    value = prod(self.t[v]-self.t[l] for l in roots)
                    if not value:
                        continue
                    R = W-(1 << v)
                    T = (self.O ^ R) if add else R
                    denom = self.delta(T if add else bits(range(2, j+1)) ^ T)
                    sign = (-1)**(k+sum(l-1 for l in labels(T)))
                    diff = self.depth(S)-self.depth(T)
                    assert diff >= 0
                    terms[T+(0 if add else 3)] = (
                        sign*value*pow(denom, -1, mod)*self.p**diff) % mod
                assert terms[S+(0 if add else 3)] % self.p
                c = self.depth(prefix+bits(P)+(1 << j))+min(A, x+y-B)
                self.detectors.append((e, terms, (X, Y, c, add)))

    def lower(self, A, B):
        z = self.val(A)+self.val(B)
        def row(S):
            w = self.raw(A, S & A)*self.raw(B, S & B)
            return self.normalize(w, self.depth(S)-z) if w else 0
        return row

    def normalize(self, w, exponent):
        if exponent >= 0:
            return w*self.p**exponent
        z, r = divmod(w, self.p**(-exponent))
        assert r == 0
        return z

    def generator(self, data, direct=False):
        I = self.O+3
        if data is None:
            c = self.val(I)
            return lambda s: self.normalize(self.raw(I, s), self.depth(s)-c)
        X, Y, c, add = data
        fx = prod(self.t[i] for i in labels(X))
        fy = prod(self.t[i] for i in labels(Y))
        if direct:
            aux = joined(tuple(labels(X)), tuple(labels(Y)), [u[0] for u in self.base])
            pairs = columns(aux, self.base)
            sign = (-1)**sum(i > j for i in labels(X) for j in labels(Y))
        def row(S):
            z = (fy*self.raw(X+3, S & (X+3))*self.raw(Y, S & Y)
                 - fx*self.raw(X, S & X)*self.raw(Y+3, S & (Y+3)))
            q = self.normalize(z, self.depth(S)-c-self.h)
            if direct:
                val = determinant(pairs[i][(S >> i) & 1] for i in self.I)
                assert val*sign == q*self.p**c
            return q
        return row

    def evaluations(self, row):
        return [sum(c*row(s) for s, c in terms.items()) % self.p**e
                for e, terms, _ in self.detectors]

    def verify(self, all_lower=False, direct=False):
        matrix = [self.evaluations(self.generator(data, direct))
                  for _, _, data in self.detectors]
        if matrix:
            assert determinant(matrix) % self.p, matrix
        n = 0
        for A, B in splits(self.I):
            assert not any(self.evaluations(self.lower(bits(A), bits(B)))), (A, self.t)
            n += 1
        m = 0
        if all_lower:
            for actual in Model(self.p, self.base).lower():
                assert not any(self.evaluations(lambda s: actual.get(s, 0)))
                m += 1
        return n, m, len(matrix)


def run():
    rng = Random(2712027)
    cases = basic = all_low = gen = 0
    for m in range(3, 8):
        p = 17
        for h, x, y, a in [
                (8, 12, 13, [6]*(m-2)+[17]*m),
                (7, 10, 11, [8]*(m-2)+[15]*m),
                (6, 9, 9, [6]*(m-2)+[12]*m),
                (9, 11, 12, [4+i for i in range(m-2)]+[14+i for i in range(m)]),
                (9, 11, 12, [6]*(m-3)+[14]*(m+1)),
                (5, 7, 8, [13]*(2*m-2))]:
            trial = Test(p, h, x, y, a, rng)
            n, q, b = trial.verify(m <= 5, m <= 5)
            cases += 1
            basic += n
            all_low += q
            gen += b
        print('Coefficient maps through m =', m, 'OK', flush=True)
    print('Inputs:', cases, 'generator columns:', gen, 'two basic blocks:', basic)
    print('Independently saturated lower products checked:', all_low)


if __name__ == '__main__':
    run()
