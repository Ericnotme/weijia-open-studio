"""Nested ordinary paths. Supplementary calculations for Note XII.

Two independent matrix methods are imported from the original note.
This module gives them the input planes, and compares their output with
the requested lists after reduction. Python 3.10+, standard library.
"""
from itertools import combinations
from math import comb
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'checks'))
from lattice import Model, cat, det, smith, standard, vp
from lie import compute
from precision import truncated


class Nested:
    """Slots 0 and 1 are alpha and beta. Slot i+1 has ordinary label i."""

    def __init__(self, p, u, w, rng=None, *, skip=0, allow_unsorted=False):
        w = tuple(w)
        assert w and min(w) >= 0 and u >= 0
        assert 0 <= skip <= len(w) and not any(w[:skip])
        if not allow_unsorted and w[skip:] != tuple(sorted(w[skip:], reverse=True)):
            raise ValueError('Use a nonincreasing tail after the skipped zeros.')
        self.p, self.u, self.w = p, u, w
        self.k = k = len(w)
        self.m, self.n, self.s = m, n, s = k+3, 2*k+4, k+1
        self.cut = cut = s+skip
        self.I = tuple(range(2*m))
        self.M = M = max(1, u, max(w))
        self.K = K = n*(n-4)+comb(m, 2)
        self.h = h = K+2*M+(M+2)*cut+m*(m+1)+1
        self.x, self.y, self.v = x, y, v = h+u, h+u+1, 2*h+u+1
        self.lam = [None]
        self.tau = [None]+list(range(n, 0, -1))
        self.r = [x, y]
        for i in range(1, n+1):
            b = K+u+M+(M+2)*i if i <= cut else v-w[min(i-s, k)-1]
            self.lam.append(b)
            t = self.tau[i]
            correction, rest = divmod((6-n+i)*t, 2)
            assert not rest
            a = b+correction
            incident = sum(self.tau[max(i, j)] for j in range(1, n+1) if i != j)
            assert a-incident == b-(n-4)*t > u+2*M+comb(m, 2)
            assert a+incident == b+(i+2)*t
            if i <= cut:
                assert a+incident < x-M
            else:
                assert a-incident > y+M
            if 1 < i <= cut+1:
                assert b >= self.lam[i-1]+M+2
            self.r.append(a)
        def unit():
            return 1 if rng is None else rng.randrange(1, p)+p*rng.randint(-2, 2)
        self.t = [0, p**h*unit()] + [1+p**t*unit() for t in self.tau[1:]]
        self.bases = [standard(z, p**d) for z, d in zip(self.t, self.r)]
        for i, j in combinations(self.I, 2):
            length = h if j == 1 else (0 if i < 2 else self.tau[j-1])
            assert vp(self.t[i]-self.t[j], p) == length
            assert min(vp(det(a, b), p) for a in self.bases[i]
                       for b in self.bases[j]) == length
            assert length*2 < self.r[i]+self.r[j]

    def target(self):
        r = [self.u]
        for i, x in enumerate(self.w, 1):
            r.extend([x]*comb(self.k, i))
        assert len(r) == 2**self.k
        return tuple(sorted(e for e in r if e))


def change(bases, rng):
    out = []
    for a, b in bases:
        for _ in range(rng.randrange(1, 4)):
            t = rng.randrange(-2, 3)
            a, b = b, (a[0]+t*b[0], a[1]+t*b[1])
        out.append((a, b))
    rng.shuffle(out)
    return out


def matching(ex, *, bound=None):
    model = Model(ex.p, ex.bases)
    if bound is not None:
        results, count = truncated(model.lower(), ex.p, bound)
    else:
        rows = list(model.lower())
        count = len(rows)
        results, _ = smith(rows, ex.p)
    assert len(results) == cat(ex.m)
    assert len(model.cache) == 2**(2*ex.m-1)-2
    return tuple(r for r in results if r), count


def report(ex, vals, count, prefix):
    print(prefix, 'slots', 2*ex.m, 'p', ex.p, 'u', ex.u, 'w', ex.w,
          'rows', count, 'units', cat(ex.m)-len(vals), 'positive', vals, flush=True)
    assert vals == ex.target(), (ex.target(), vals)


def twelve(which):
    cases = [(2, 1, [1, 1, 1]), (2, 1, [3, 2, 1]), (3, 0, [2, 2, 0]),
             (2, 0, [0, 3, 1]), (2, 2, [0, 0, 4]), (3, 0, [0, 3, 1])]
    for p, u, w in cases[:1] if which == 'lie' else cases:
        ex = Nested(p, u, w, skip=next(i for i, x in enumerate(w) if x))
        print('Depths', ex.r, flush=True)
        if which == 'lie':
            vals, ranks = compute(ex.bases, p, 5)
            print('Independent Lie calculation', ranks, vals, flush=True)
            assert vals == ex.target() and ranks == [124, 132]
        else:
            vals, count = matching(ex, bound=5)
            assert count == 28182
            report(ex, vals, count, 'Truncated Smith')


def smaller():
    rng = Random(271223)
    total = rows = 0
    for p in (2, 3, 5, 11):
        for u, t in ((0, 0), (1, 1), (0, 2), (2, 0), (3, 1), (1, 4)):
            ex = Nested(p, u, [t], rng)
            vals, count = matching(ex)
            other, _ = compute(change(ex.bases, rng), p, 6)
            assert vals == other == ex.target() and count == 280
            total += 1
            rows += count
    print('Eight slots, exact Smith and Lie equations:', total, 'lists,', rows, 'rows.')
    for p, u, w in [(2, 3, [2, 1]), (2, 0, [1, 0]), (3, 1, [3, 3]), (7, 1, [1, 0])]:
        ex = Nested(p, u, w, rng)
        vals, count = matching(ex, bound=6)
        report(ex, vals, count, 'Truncated Smith')
    for p, skip, u, w in [(2, 1, 3, [0, 2]), (3, 2, 1, [0, 0]), (2, 1, 0, [0, 4])]:
        ex = Nested(p, u, w, rng, skip=skip)
        vals, count = matching(ex, bound=6)
        report(ex, vals, count, f'Skip {skip}')
    for p in (2, 3):
        ex = Nested(p, 3, [1, 2], allow_unsorted=True)
        vals, count = matching(ex, bound=6)
        print('Outside hypothesis, p', p, 'u', ex.u, 'w', ex.w, 'trial',
              ex.target(), 'observed', vals, flush=True)
        assert vals == (2, 2, 2, 3) and vals != ex.target()


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    if sys.argv[1:] == ['--twelve']:
        twelve('matching')
    elif sys.argv[1:] == ['--twelve-lie']:
        twelve('lie')
    elif not sys.argv[1:]:
        smaller()
    else:
        raise SystemExit('Usage: python3 -B nested.py [--twelve | --twelve-lie]')
