"""Audit the combinatorial and integral steps of the nested construction.

Use Python 3.10+ with assertions. Slots are 0, 1, 2,... for alpha, beta,
ordinary 1,... . Masks represent subsets of slots. This script checks
the argument on finite inputs. nested.py computes the group separately.
"""
from collections import Counter
from itertools import combinations
from math import comb, prod
from random import Random
import sys

from nested import Nested, cat, vp
from determinants import bits, columns, determinant, difference, balance, transversal
from coupled import joined
from lattice import times


def each(mask):
    while mask:
        a = mask & -mask
        yield a.bit_length()-1
        mask -= a


def subsets(mask):
    z = mask
    while z:
        yield z
        z = (z-1) & mask
    yield 0


def splits(mask):
    # Unordered bipartitions into nonempty even subsets.
    k = mask & -mask
    for a in subsets(mask ^ k):
        if a != 0 and not a.bit_count() % 2:
            yield a, mask ^ a


class Audit:
    def __init__(self, ex):
        self.ex = ex
        self.counter = Counter()
        self.I = (1 << (2*ex.m))-1
        self.O = self.I ^ 3
        self.shallow = (1 << (ex.cut+2))-4
        self.d = [[vp(a-b, ex.p) for b in ex.t] for a in ex.t]
        self.r = [0]*(self.I+1)
        self.delta = [0]*(self.I+1)
        self.eps = [0]*(self.I+1)
        for S in range(1, self.I+1):
            j = next(each(S))
            T = S ^ (1 << j)
            self.r[S] = self.r[T]+ex.r[j]
            self.delta[S] = self.delta[T]+sum(self.d[j][l] for l in each(T))
            self.eps[S] = self.eps[T]+(self.I+1 if j == 1 else (1 << j))
        self.contents, self.first, self.raw_cache = {}, {}, {}

    def cost(self, J, S):
        assert S & J == S
        return self.r[S]+self.delta[S]+self.delta[J ^ S]

    def formula(self):
        # Every choice of absent, red or blue for the ordinary labels.
        ex = self.ex
        for J in subsets(self.O):
            weights = {}
            for i in each(J):
                correction = sum(q-i for q in each(self.O ^ J) if q > i)
                weights[i] = (ex.lam[i-1]-correction, ex.tau[i-1])
            total = J.bit_count()
            for S in subsets(J):
                expansion = self.delta[J]
                for l, i in enumerate(each(S), 1):
                    base, slope = weights[i]
                    expansion += base+(2*l+2-total)*slope
                assert expansion == self.cost(J, S)
                self.counter['ordinary identities'] += 1

    def basic(self):
        ex = self.ex
        for J in range(1, self.I+1):
            if J.bit_count() % 2:
                continue
            k = J.bit_count()//2
            order = list(each(J & self.shallow))+list(each(J & 3))
            order += list(each(J & (self.O ^ self.shallow)))
            if J & 3 == 3:
                order = [0]+list(each(J & self.O))+[1]
            target = bits(order[:k-1])
            c = self.cost(J, target)
            for S in subsets(J):
                degree = S.bit_count()
                if degree not in (k-1, k):
                    continue
                value = self.cost(J, S)
                assert value >= c
                if value == c:
                    assert self.eps[S] >= self.eps[target]
                if degree == k and J != 3:
                    assert value > c+ex.M
                self.counter['basic coefficients'] += 1
            self.first[J], self.contents[J] = target, c
            if J & 3 == 3 and J != 3:
                assert c == ex.x+self.contents[J ^ 3]
            self.counter['basic blocks'] += 1

    def canonical(self, J):
        # Renumber the ordinary list on each subset.
        if J & 3 != 3 or J.bit_count() < 8:
            return
        O = list(each(J ^ 3))
        k = J.bit_count()//2-3
        for i in range(1, k+1):
            j = i+k+1
            if O[i-1]-1 > self.ex.cut or O[j-1]-1 <= self.ex.cut:
                continue
            for P in combinations(O[i:j-1], k-i):
                X = tuple(t for t in O[:j-1] if t not in P)
                Y = P+tuple(O[j-1:])
                assert len(X) == 2*i and len(Y) == 2*(k-i+2)
                yield i, bits(O[:i-1])+bits(P)+3, X, Y

    def catalan(self):
        # Combine all proper products. The only extra masks allowed
        # are the basic block and the indicated canonical joins.
        available = {}
        for J in range(1, self.I+1):
            if J.bit_count() % 2:
                continue
            out = set()
            for A, B in splits(J):
                for a in available[A]:
                    out.update(a+b for b in available[B])
            assert self.first[J] not in out
            out.add(self.first[J])
            for _, S, X, Y in self.canonical(J):
                assert S not in out
                out.add(S)
                self.counter['canonical joins on sublists'] += 1
            assert len(out) == cat(J.bit_count()//2)
            available[J] = out
            self.counter['Catalan counts'] += 1

    def lagrange(self):
        ex = self.ex
        A = tuple(range(1, ex.m+1))
        for l in A:
            value = sum(self.d[l][q] for q in ex.I if q != l)
            value += self.contents[self.I ^ 1 ^ (1 << l)]
            value += sum(self.d[0][q]-self.d[l][q] for q in A if q != l)
            assert value >= self.contents[self.I]-ex.u
            self.counter['interpolation nodes'] += 1

    def tests(self):
        ex = self.ex
        full = [(self.first[self.I], ex.u)]
        full += [(S, ex.w[i-1]) for i, S, X, Y in self.canonical(self.I)]
        assert tuple(sorted(e for S, e in full if e)) == ex.target()
        for A, B in splits(self.I):
            for S, e in full:
                if not all(J.bit_count()//2-(S & J).bit_count() in (0, 1)
                           for J in (A, B)):
                    continue
                actual = sum(self.cost(J, S & J)-self.contents[J] for J in (A, B))
                assert actual >= e
                self.counter['nonzero coefficient tests'] += 1
            self.counter['two-block splits'] += 1
        return full

    def raw(self, J):
        # Column order within the block is significant.
        if J not in self.raw_cache:
            t = self.ex.t
            def vand(T):
                return prod(t[j]-t[i] for i, j in combinations(T, 2))
            row = {}
            for r in (len(J)//2-1, len(J)//2):
                for S in combinations(J, r):
                    blue = tuple(i for i in J if i not in S)
                    z = (-1)**(r+sum(J.index(i) for i in S))*vand(S)*vand(blue)
                    row[bits(S)] = z
            self.raw_cache[J] = row
        return self.raw_cache[J]

    def check_join(self, S, X, Y, probes, complete):
        ex = self.ex
        t = ex.t
        left = times(self.raw(X+(0, 1)), self.raw(Y))
        right = times(self.raw(X), self.raw(Y+(0, 1)))
        numerator = difference(left, prod(t[i] for i in Y),
                               right, prod(t[i] for i in X))
        row = {}
        for mask, value in numerator.items():
            z, rem = divmod(value, t[1])
            assert not rem
            row[mask] = z*self.ex.p**self.r[mask]
        # Independently use one matrix, including depths.
        U = joined(X, Y, [b[0] for b in ex.bases])
        pairs = columns(U, ex.bases)
        sign = (-1)**sum(i > j for i in X for j in Y)
        if complete:
            direct = transversal(pairs)
            assert direct == {i: sign*x for i, x in row.items()}
            self.counter['direct minors'] += 1 << len(U)
        else:
            for mask in {S, *[m for m, e in probes]}:
                z = determinant(pairs[i][(mask >> i) & 1] for i in sorted(U))
                assert z == sign*row.get(mask, 0)
                self.counter['direct minors'] += 1
        c = self.contents[bits(X)]+self.contents[bits(Y)]
        g = len(Y)//2
        L = self.contents[bits(Y)]-self.cost(bits(Y), bits(Y[:g-2]))
        assert ex.y+ex.M < L <= ex.v
        goal = c+ex.x+ex.y-L
        degree = (len(X)+len(Y))//2-1
        assert vp(row[S], ex.p) == goal
        for mask, z in row.items():
            value = vp(z, ex.p)
            assert value >= goal and mask.bit_count() >= degree
            if mask != S:
                assert value > goal
            if mask.bit_count() > degree:
                assert value > goal+ex.M
        if len(U) == len(ex.I):
            i = len(X)//2
            assert goal == c+ex.u+ex.w[i-1]
            for mask, e in probes:
                if mask != S:
                    assert vp(row.get(mask, 0), ex.p) >= goal+e
            balance(U, ex.bases, ex.p, row)
            self.counter['balanced joins'] += 1
        self.counter['joined coefficients'] += len(row)
        self.counter['joined determinants'] += 1

    def run(self):
        self.formula()
        self.basic()
        self.catalan()
        self.lagrange()
        probes = self.tests()
        for _, S, X, Y in self.canonical(self.I):
            self.check_join(S, X, Y, probes, self.ex.m <= 6)
        for m in range(4, self.ex.m):
            candidate = next(((S, X, Y) for J in combinations(self.ex.I, 2*m)
                              for _, S, X, Y in self.canonical(bits(J))), None)
            if candidate:
                self.check_join(*candidate, [], True)
        assert self.counter['ordinary identities'] == 3**self.ex.n
        assert self.counter['Catalan counts'] == (1 << (2*self.ex.m-1))-1
        return self.counter


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    rng = Random(250341)
    checks = Counter()
    examples = [(2, 1, [2], 0), (3, 0, [0], 1), (5, 0, [0, 1], 1),
                (2, 2, [3, 1], 0), (3, 1, [0, 2, 1], 1),
                (2, 1, [1, 1, 1], 0), (2, 0, [3, 2, 0], 0),
                (2, 3, [4, 3, 1, 0], 0), (3, 1, [0, 0, 2, 1], 2)]
    for p, u, w, skip in examples:
        test = Audit(Nested(p, u, w, rng, skip=skip))
        checks.update(test.run())
        print('Passed', 2*test.ex.m, 'slots, p', p, 'u', u, 'w', tuple(w),
              'skip', skip, flush=True)
    for name in sorted(checks):
        print(name, checks[name])
