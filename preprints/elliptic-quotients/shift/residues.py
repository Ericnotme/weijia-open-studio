"""Exact certificates of both inclusions for specific Smith lists.

No Smith algorithm, column scaling or truncation of p-adic inputs.
Use the proposed forms from functionals.py but evaluate on EVERY
lower product, including products of joined determinants. After
the divisibility tests, rank over the residue field proves equality.
"""
from collections import Counter
from itertools import combinations
from math import comb, prod
from pathlib import Path
import json
import sys

from families import original
from functionals import Audit
from lattice import vp


def mask(J):
    return sum(1 << i for i in J)


class Block:
    """Actual coefficient at S is raw[S] times p^(depth[S]-cost)."""

    def __init__(self, case, J, raw):
        self.mask = mask(J)
        if case.needed is None:
            self.raw = raw
        else:
            # Once checked for the unique unit, a larger example does
            # not need to retain every coefficient of the whole block.
            self.raw = {s & self.mask: raw.get(s & self.mask, 0) for s in case.needed}
        p = case.ex.p
        cost = None
        nties = 0
        for S, a in raw.items():
            if not a:
                continue
            v = case.depth[S] + vp(a, p)
            if cost is None or v < cost:
                self.first = S
                cost, nties = v, 1
            elif v == cost:
                nties += 1
        assert nties == 1
        self.cost = cost
        self.unit = raw[self.first] // (p ** (cost - case.depth[self.first])) % p
        assert self.unit


def product(A, B):
    return {i | j: a * b for i, a in A.items() for j, b in B.items()}


def rank(rows, p):
    if p == 2:
        space = {}
        for row in rows:
            a = sum(x << i for i, x in enumerate(row))
            while a:
                b = a.bit_length()
                if b not in space:
                    space[b] = a
                    break
                a ^= space[b]
        return len(space)
    # Only a small residual space remains after comparing rows that
    # have the same unique preferred coordinate.
    space = {}
    for row in rows:
        r = row
        for j in range(len(r)):
            if not r[j]:
                continue
            if j in space:
                r = tuple((a - r[j] * b) % p for a, b in zip(r, space[j]))
            else:
                inv = pow(r[j], -1, p)
                space[j] = tuple(a * inv % p for a in r)
                break
    return len(space)


class Case:
    def __init__(self, ex):
        self.ex = ex
        self.basic = {}
        self.basis = {}
        self.depth = {0: 0}
        self.stats = Counter()
        for j in ex.I:
            self.depth.update({S | 1 << j: a + ex.r[j] for S, a in self.depth.items()})
        self.vand = {}

    def delta(self, J):
        if J not in self.vand:
            t = self.ex.t
            self.vand[J] = prod(t[j] - t[i] for i, j in combinations(J, 2))
        return self.vand[J]

    def bare(self, J):
        if self.needed is None and J in self.basic:
            return self.basic[J].raw
        d = len(J) // 2
        raw = {}
        for k in (d - 1, d):
            for S in combinations(J, k):
                T = tuple(i for i in J if i not in S)
                sign = (-1) ** (k + sum(J.index(i) for i in S))
                raw[mask(S)] = sign * self.delta(S) * self.delta(T)
        return raw

    def make_basic(self, J):
        b = Block(self, J, self.bare(J))
        self.basic[J] = b
        return b

    def make_join(self, J, X, Y):
        # Use the numerator before cancellation, taking its own minimum.
        A = product(self.bare((0, 1) + X), self.bare(Y))
        B = product(self.bare(X), self.bare((0, 1) + Y))
        a = prod(self.ex.t[i] for i in Y)
        b = prod(self.ex.t[i] for i in X)
        raw = {t: a * A.get(t, 0) - b * B.get(t, 0) for t in A.keys() | B.keys()}
        return Block(self, J, raw)

    def forms(self, ex, J):
        loc = list(J) if ex.pair else sorted(J, key=self.ex.r.__getitem__)

        def lift(s):
            return mask(i for k, i in enumerate(loc) if s & (1 << k))

        out = []
        for e, target, terms, offset in Audit(ex, Counter()).forms:
            a = lift(target)
            coeffs = [(lift(s), x) for s, x in terms]
            assert coeffs[0][0] == a and e > 0
            for s, x in coeffs:
                v = offset + vp(x, ex.p) - self.depth[s]
                assert v >= 0 and (v == 0) == (s == a)
            out.append((a, coeffs, e - offset))
        return out

    def residual(self, forms, blocks, unit):
        """Exact evaluation after collecting the common depth power."""
        p = self.ex.p
        c = sum(b.cost for b in blocks)
        result = []
        for _, coeffs, offset in forms:
            need = c + offset
            # All summands after factoring the depth power are integers.
            if need < 0:
                result.append(0)
                continue
            a = 0
            for s, x in coeffs:
                for b in blocks:
                    x *= b.raw.get(s & b.mask, 0)
                    if not x:
                        break
                a += x
            v = vp(a, p)
            assert v >= need, ("divisibility", v, need)
            result.append((a // (p**need)) * pow(unit, -1, p) % p if v == need else 0)
        return tuple(result)

    def certify(self, J, test):
        p = self.ex.p
        size = len(J)
        d = size // 2
        basis = {}
        basic = self.make_basic(J)
        basis[basic.first] = ((basic,), basic.unit)
        if size == 2:
            self.basis[J] = basis
            return
        ex = self.ex.restrict(J)
        for e, target, X, Y in ex.secondaries():
            b = self.make_join(J, tuple(J[i] for i in X), tuple(J[i] for i in Y))
            assert b.first == mask(J[i] for i in ex.I if target & (1 << i))
            assert b.first not in basis
            basis[b.first] = ((b,), b.unit)
        extra = set(basis)
        if test:
            forms = self.forms(ex, J)
            assert len(forms) == len(extra)
            assert {s for s, _, _ in forms} == extra
        head = {}
        differences = set()
        rows = 0
        for k in range(2, size, 2):
            for part in combinations(J[1:], k - 1):
                A = (J[0],) + part
                B = tuple(i for i in J if i not in A)
                for i, (u, x) in self.basis[A].items():
                    for j, (v, y) in self.basis[B].items():
                        pivot = i | j
                        assert pivot not in extra
                        blocks = u + v
                        unit = x * y % p
                        basis.setdefault(pivot, (blocks, unit))
                        if test:
                            rows += 1
                            z = self.residual(forms, blocks, unit)
                            if pivot in head:
                                differences.add(tuple((a - b) % p for a, b in zip(z, head[pivot])))
                            else:
                                head[pivot] = z
        self.basis[J] = basis
        n = comb(size, d) // (d + 1)
        assert len(basis) == n
        if test:
            h = rank(differences, p)
            assert h == len(forms) and len(head) + h == n, ("rank", h, len(forms))
            self.stats.update(supports=1, rows=rows, conditions=rows * h, extra=h)
            if size == len(self.ex.I):
                print(
                    "p",
                    p,
                    "cut",
                    ex.s,
                    "products",
                    rows,
                    "unit positions",
                    len(head),
                    "residual rank",
                    h,
                    "positive",
                    ex.exponents(),
                    flush=True,
                )
        return ex.exponents()

    def run(self, record=None):
        self.needed = None
        if record is None:
            self.needed = {s for _, terms, _ in self.forms(self.ex, self.ex.I) for s, _ in terms}
        for k in range(2, len(self.ex.I) + 1, 2):
            spectra = []
            for J in combinations(self.ex.I, k):
                values = self.certify(J, record is not None or J == self.ex.I)
                if values is not None:
                    spectra.append([mask(J), *values])
            if record and k > 2:
                assert spectra == record["by_support"][k // 2 - 2]
        return self.stats


def check(mode):
    if mode == ["--fourteen"]:
        cases = [(2, 2, None)]
    elif not mode:
        cases = [(2, 4, None), (2, 3, None)]
    else:
        profiles = json.loads(Path(__file__).with_name("profiles.json").read_text())
        cases = [(x["prime"], x["cut"], x) for x in profiles["local"]]
    stats = Counter()
    for p, s, z in cases:
        m = 7 if mode == ["--fourteen"] else 6
        stats.update(Case(original(m, p, 1, s)).run(z))
    for key in sorted(stats):
        print(key, stats[key])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    if sys.argv[1:] not in ([], ["--ring"], ["--fourteen"]):
        raise SystemExit("Usage: python3 -B residues.py [--ring | --fourteen]")
    check(sys.argv[1:])
