"""Check the two order bounds on the same inputs without Smith reduction.

Exact signs, integer Vandermondes and rational multiplier ratios. Pull a
common depth power out of a complete linear functional before summing.
"""
from collections import Counter
from fractions import Fraction
from functools import cache, lru_cache
from itertools import combinations
from math import prod, lcm
from random import Random
import sys

from families import original, varied
from marks import splits
from determinants import bits
from lattice import vp


def slots(S):
    while S:
        low = S & -S
        yield low.bit_length() - 1
        S ^= low


class Audit:
    def __init__(self, ex, stats):
        self.ex = ex
        self.p = ex.p
        self.I = bits(ex.I)
        self.stats = stats
        self.t = ex.t
        self.depth = cache(lambda S: sum(ex.r[i] for i in slots(S)))
        self.delta = lru_cache(maxsize=8192)(
            lambda S: prod(ex.t[j] - ex.t[i] for i, j in combinations(slots(S), 2))
        )
        self.raw = lru_cache(maxsize=256)(self.raw)
        self.cost = lru_cache(maxsize=256)(self.cost)
        self.forms = []
        self.top()
        self.secondary()

    def raw(self, J, S):
        assert not S & ~J
        k = S.bit_count()
        if k not in (J.bit_count() // 2 - 1, J.bit_count() // 2):
            return 0
        exp = k + sum((J & ((1 << i) - 1)).bit_count() for i in slots(S))
        return (-1) ** exp * self.delta(S) * self.delta(J ^ S)

    def cost(self, J):
        preferred = bits(self.ex.reds(tuple(slots(J))))
        return self.depth(preferred) + vp(self.raw(J, preferred), self.p)

    def add(self, order, first, weights):
        assert weights[first] == 1
        common = lcm(*(v.denominator for v in weights.values()))
        terms = [(s, int(x * common)) for s, x in weights.items()]
        assert all(a * common == b for a, (_, b) in zip(weights.values(), terms))
        offset = self.depth(first) - vp(common, self.p)
        for s, a in terms:
            if s != first:
                assert offset - self.depth(s) + vp(a, self.p) > 0
                self.stats["noncentral coefficients"] += 1
        self.forms.append((order, first, terms, offset))

    def top(self):
        ex = self.ex
        c = ex.primary()
        A = ex.top
        t = ex.t
        d = ex.d
        terms = {A: Fraction(1)}
        m = ex.m
        if not ex.pair:
            i = 0
            b, q = max(
                combinations(ex.I[m - 1 :], 2),
                key=lambda bq: d[0][bq[0]] + d[0][bq[1]] - d[bq[0]][bq[1]],
            )
            terms[A ^ 1] = Fraction(1, t[b] - t[0])
            nodes = ex.I[1 : m - 1] + (b, q)
        elif ex.s >= m - 2:
            i = 0
            nodes = ex.I[1 : m + 1]
        else:
            terms[A ^ 1] = Fraction(1, t[1])
            if ex.s == 0:
                i = 0
                q = max(ex.I[m:], key=lambda a: d[0][a] - d[m - 1][a])
                nodes = ex.I[1:m] + (q,)
            else:
                i = 2
                q = max(ex.I[m:], key=lambda a: d[2][a] - d[0][a])
                nodes = (0, 1) + ex.I[3:m] + (q,)
                terms[A ^ 4] = Fraction(-1, t[2])
        self.add(c, A, terms)
        assert i not in nodes and len(set(nodes)) == len(nodes) == m
        # Use unsimplified Lagrange valuation at every selected node.
        deficits = []
        for j in nodes:
            J = self.I ^ (1 << i) ^ (1 << j)
            v = sum(d[j]) + self.cost(J) + sum(d[i][l] - d[j][l] for l in nodes if l != j)
            deficits.append(self.cost(self.I) - v)
            self.stats["interpolation nodes"] += 1
        assert max(deficits) == c, (c, deficits, ex.p, m, ex.s)
        self.stats["lists"] += 1

    def secondary(self):
        p = self.p
        for e, target, X, Y in self.ex.secondaries():
            i = len(X) // 2 + 1
            j = Y[len(Y) // 2 - 2]
            W = (target ^ 3) | (1 << i)
            prefix = range(2, i)
            terms = {}
            for pos, l in enumerate(slots(W)):
                if l < i:
                    continue
                S = W ^ (1 << l)
                num = (-1) ** (pos + sum(a - 1 for a in slots(S)))
                num *= prod(self.t[l] - self.t[a] for a in prefix)
                den = self.delta(bits(range(2, j + 1)) ^ S)
                terms[S + 3] = Fraction(num, den)
            self.add(e, target, {s: z / terms[target] for s, z in terms.items()})
            # Test the valuation gap in the actual determinant numerator.
            c, d = bits(X), bits(Y)
            a, b = prod(self.t[i] for i in X), prod(self.t[i] for i in Y)
            power1 = vp(b, p) + self.cost(c + 3) + self.cost(d)
            power2 = vp(a, p) + self.cost(c) + self.cost(d + 3)
            assert power1 == power2
            left = b * self.raw(c + 3, target & (c + 3)) * self.raw(d, target & d)
            right = a * self.raw(c, target & c) * self.raw(d + 3, target & (d + 3))
            assert not left and right
            assert self.depth(target) + vp(left - right, p) - power1 == e
            self.stats["join numerators"] += 1

    def run(self):
        p = self.p
        for X, Y in splits(self.ex.I):
            a, b = bits(X), bits(Y)
            c = self.cost(a) + self.cost(b)
            self.stats["splits"] += 1
            for e, t, terms, v in self.forms:
                products = [u * self.raw(a, s & a) * self.raw(b, s & b) for s, u in terms]
                if not any(products):
                    continue
                value = v + vp(sum(products), p) - c
                assert value >= e, (self.ex.m, p, self.ex.s, X, Y, e, t, value)
                self.stats["tested sums"] += 1
                raw = self.depth(t) + vp(self.raw(a, t & a) * self.raw(b, t & b), p) - c
                if raw < e:
                    name = "primary" if t == self.ex.top else "secondary"
                    self.stats[name + " raw failures"] += 1
                if len(products) == 3 and t == self.ex.top:
                    if v + vp(sum(products[:2]), p) - c < e:
                        self.stats["third term needed"] += 1
                if sum(products) == 0:
                    self.stats["exact cancellations"] += 1


def report(stats):
    for label in sorted(stats):
        print(label, stats[label], flush=True)


def run():
    stats = Counter()
    for p in (2, 3, 5, 13):
        for m in (2, 3, 4, 6):
            for s in range(2 * m - 1):
                Audit(original(m, p, 1, s), stats).run()
    rng = Random(314159)
    for p in (2, 3, 5):
        for rep in range(24):
            t = rng.sample([a for a in range(-45, 46) if a], 10)
            s = rep % 11
            if rep == 1:
                t = [1, 2, 3, 4] + [i * p**3 for i in range(5, 11)]
            ex = varied(p, t, s, 1 + rep % 2, 1 + rep % 3, 1 + p * rep)
            for J in (ex.I, ex.I[1:-1], ex.I[2:10], ex.I[1:9], ex.I[0:8]):
                Audit(ex.restrict(J), stats).run()
    report(stats)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    if sys.argv[1:] == ["--larger"]:
        stats = Counter()
        for m, p, s in [(7, 2, 5), (7, 3, 2), (8, 7, 6), (8, 13, 4)]:
            Audit(original(m, p, 1, s), stats).run()
            print("Through", m, p, s, flush=True)
        report(stats)
    elif not sys.argv[1:]:
        run()
    else:
        raise SystemExit("Usage: python3 -B functionals.py [--larger]")
