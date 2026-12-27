"""Elementary divisors, computed with and without the formula.

The Smith calculation starts with integral bases of the input planes.
For every proper even block it saturates rational noncrossing matchings.
It then takes all pairwise products and computes their Smith list in
the ambient tensor lattice. No proposed determinant basis is used.
Python 3.10+ with the standard library.
"""
from itertools import combinations
from math import comb
from random import Random
from collections import Counter
from lattice import standard, Model, cat, det, smith, vp


def exponents(h, x, y, ordinary, *, omit_cap=False):
    a = sorted(ordinary)
    m = len(a)//2+1
    x, y = sorted((x, y))
    assert 0 <= h <= x and a[0] >= 0 and len(a) == 2*m-2
    top = min(a[0], x, x-h+max(0, (a[m-3] if m > 2 else 0)-y))
    e = [top]
    for d in range(m-3):
        A, B = a[d], a[d+m-2]
        z = min(A-x+h, x-A, B-y, y+h-B)
        if not omit_cap:
            z = min(z, a[0])
        e.extend([max(0, z)]*comb(m-3, d+1))
    return tuple(sorted(q for q in e if q))


def bases(p, h, x, y, a, rng=None):
    # Positive ordinary depths need distinct nonzero directions. Use
    # the direction at infinity when necessary. Root labels cost none.
    t = p**h
    L = [standard(0, p**x), standard(t, p**y)]
    rays = [(i, 1) for i in range(p) if h or i != 1]
    if rng:
        rng.shuffle(rays)
    assert len(rays) >= sum(d > 0 for d in a)
    for d in a:
        v = rays.pop() if d else (0, 1)
        L.append((v, (p**d, 0)))
    for i, j in combinations(range(len(L)), 2):
        c = min(vp(det(u, v), p) for u in L[i] for v in L[j])
        assert c == (h if j == 1 else 0)
    if rng:
        changed = []
        for u, v in L:
            for _ in range(rng.randrange(4)):
                r = rng.randint(-3, 3)
                u, v = v, tuple(a+r*b for a, b in zip(u, v))
            changed.append((u, v))
        rng.shuffle(changed)
        L = changed
    return L


def independent(p, h, x, y, a, rng=None):
    model = Model(p, bases(p, h, x, y, a, rng))
    result, _ = smith(model.lower(), p)
    assert len(result) == cat(len(a)//2+1)
    actual = tuple(v for v in result if v)
    expected = exponents(h, x, y, a)
    assert actual == expected, (p, h, x, y, a, actual, expected)
    return actual


# The smallest ordinary depth matters beyond the first summand.
REGRESSIONS = [
    (7, 8, 9, [z, 4, 6, 12, 13, 14, 14, 15]) for z in (0, 1, 2)
] + [(6, 8, 9, [0, 5, 7, 10, 12, 13, 14, 15]),
     (8, 8, 8, [0, 4, 4, 8, 12, 12, 12, 12]),
     (7, 8, 9, [0, 4, 7, 11, 12, 12, 12, 12])]


def run():
    rng = Random(1227122026)
    stats = Counter()
    for m, count in ((2, 100), (3, 300), (4, 240)):
        for i in range(count):
            p = (2, 3, 5, 7, 11, 13)[i % 6]
            h = rng.randrange(7)
            x, y = sorted(h+rng.randrange(7) for _ in range(2))
            a = sorted(rng.choices(range(15), k=2*m-2))
            if i % 4 == 1 and h >= 2:
                s = rng.randrange(2*m-1)
                a = (rng.choices(range(x-h+1, x), k=s)+
                     rng.choices(range(y+1, y+h), k=2*m-2-s))
            a = sorted(a)
            for j in range(max(0, 2*m-2-p+int(not h))):
                a[j] = 0
            res = independent(p, h, x, y, a, rng if i % 2 else None)
            stats['root'] += int(not a[0])
            stats['tie'] += int(len(set(a+[x, y])) < 2*m)
            stats['noncyclic'] += int(len(res) >= 2)
        print('m =', m, 'direct Smith lists', count, flush=True)
    print('Small tests:', dict(stats), flush=True)
    for args in REGRESSIONS:
        actual = independent(11, *args)
        old = exponents(*args, omit_cap=True)
        assert old != actual
        print('Boundary at 11: uncapped', old, 'corrected', actual, flush=True)
    for args in [(2, 3, 3, [2]*3+[4]*5),
                 (4, 5, 6, [2, 2, 3, 8, 8, 9, 9, 9]),
                 (4, 5, 6, [4, 4, 4, 7, 7, 8, 8, 8]),
                 (6, 7, 10, [3, 6, 6, 13, 13, 14, 15, 15])]:
        print('Ten slots at 11:', independent(11, *args), flush=True)


def extra():
    rng = Random(89763453)
    for m in (4, 5):
        count = 450 if m == 4 else 32
        for j in range(count):
            p = (7, 11, 13, 17)[j % 4] if m == 4 else 11
            h = rng.randrange(2, 9)
            x, y = sorted(h+rng.randrange(6) for _ in range(2))
            s = rng.randrange(2*m-1)
            a = sorted(rng.choices(range(x-h+1, x), k=s)+
                       rng.choices(range(y+1, y+h), k=2*m-2-s))
            if j % 3 == 1:
                a[rng.randrange(len(a))] = rng.choice([0, x-h, x, y, y+h])
            independent(p, h, x, y, a)
        print('Additional m =', m, 'Smith lists', count, flush=True)


if __name__ == '__main__':
    import sys
    if '--extra-only' not in sys.argv:
        run()
    if '--extended' in sys.argv or '--extra-only' in sys.argv:
        extra()
