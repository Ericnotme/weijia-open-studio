"""Supplementary matrix tests, run from the Note XII package.

Use lattice.py for exact elimination over the local integers and lie.py
for an independent calculation from the rational Lie equations. The
predicted orders are used only for comparisons. A third test forms the
two generator determinants by direct minors, including the column
which cancels coordinate 16. No coefficient table is imported.
"""
from itertools import combinations
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'checks'))
from lattice import Model, smith, standard, times, vp, det
from lie import compute
from determinants import (balance, bits, columns, difference, transversal,
                          verify_minors, veronese)


def example(p, a, b, L, q, rng):
    assert L > max(a, b) >= 0 and min(a, b) >= 0
    C = 19*L+a-b
    r = [7*L+a, 8*L+a, 10*L+a, 11*L+a, C, C+L, C, C+L]
    groups = [(1, 2, 6, 7), (0, 5, 3, 4)] if q else [
        (0, 3, 6, 7), (1, 4, 2, 5)]
    t = [None]*8

    def unit():
        if rng is None:
            return 1
        return rng.choice((-1, 1))*rng.randrange(1, p)+p*rng.randint(-3, 3)
    root = rng.randint(-5, 5) if rng else 0
    for (i, j, k, l), centre in zip(groups, (root, root+unit())):
        t[i] = centre
        t[j] = t[i] + p**(7*L)*unit()
        t[k] = t[i] + p**L*unit()
        t[l] = t[k] + p**((4 if k == 6 else 7)*L)*unit()
    bases = [standard(x, p**y) for x, y in zip(t, r)]
    distances = {}
    for i, j in combinations(range(8), 2):
        h = min(vp(det(u, v), p) for u in bases[i] for v in bases[j])
        assert h == vp(t[i]-t[j], p)
        distances[str(i)+str(j)] = (r[i]+r[j], r[i]+r[j]-2*h)
    return bases, distances


def scrambled(bases, rng):
    data = []
    for x, y in bases:
        for _ in range(rng.randrange(1, 4)):
            k = rng.randint(-3, 3)
            x, y = y, (x[0]+k*y[0], x[1]+k*y[1])
        data.append((x, y))
    rng.shuffle(data)
    return data


def generator_check(p, a, b, L, q, bases, maximal):
    def raw(J):
        aux = veronese(J, bases)
        return transversal(columns(aux, bases))

    def check(U, row, goal):
        c = min(vp(x, p) for x in row.values())
        assert vp(row[bits(goal)], p) == c
        assert all(vp(x, p) > c for mask, x in row.items() if mask != bits(goal))
        w = balance(U, bases, p, row)
        if maximal:
            gap = verify_minors(U, bases, w, p, row)
            assert gap >= 0
        return c

    main = veronese(range(8), bases)
    z = transversal(columns(main, bases))
    check(main, z, (0, 1, 3) if q else (0, 1, 2))
    if not q:
        return 1

    t = [x[0][1]-bases[1][0][1] for x in bases]
    def auxiliary(mu, nu):
        u = {1: (1, 0, 0, 0),
             2: (mu+nu, mu*t[2], nu*t[2], nu*t[2]**2)}
        for i in (0, 3):
            u[i] = (1, t[i], 0, 0)
        for i in (4, 5, 6, 7):
            u[i] = (1, 0, t[i], t[i]**2)
        return u

    U = times(raw((0, 3)), raw((1, 2, 4, 5, 6, 7)))
    V = times(raw((0, 1, 2, 3)), raw((4, 5, 6, 7)))
    first = transversal(columns(auxiliary(1, 0), bases))
    second = transversal(columns(auxiliary(0, 1), bases))
    x, y = bits((1, 6)), bits((1, 2))
    assert first[x] and second[x] and U[x] and V[x]
    assert not difference(first, V[x], V, first[x])
    assert not difference(second, U[x], U, second[x])
    G = auxiliary(-second[x], first[x])
    actual = transversal(columns(G, bases))
    assert actual == difference(second, first[x], first, second[x])
    assert x not in actual and bits((0, 1, 3)) not in actual
    assert y not in V and vp(U[y], p) == vp(U[x], p)+b
    c = check(G, actual, (1, 2))
    assert c == vp(first[x]*second[x], p)+b
    return 2


def matrices(extended):
    rng = Random(21122026)
    prescribed = [(2, 1, 1), (2, 0, 2), (2, 3, 0), (2, 0, 0),
                  (2, 1, 3), (3, 2, 1), (5, 1, 2), (7, 2, 2)]
    if extended:
        prescribed += [(p, a, b) for p in (2, 3, 5, 11)
                       for a, b in ((0, 4), (4, 0), (1, 4), (3, 2), (2, 3))]
    if extended:
        prescribed += [(2, 1, 2), (3, 0, 2)]  # The mixed global example.
    lists = products = generators = complete = 0
    for n, (p, a, b) in enumerate(prescribed):
        L = max(a, b) + 1 + (n % 3 if 8 <= n < 28 else 0)
        joint = []
        for q in (False, True):
            bases, d = example(p, a, b, L, q, rng if n % 2 else None)
            joint.append(sorted(d.values()))
            maximal = n in (0, 1, 4, 5)
            size = generator_check(p, a, b, L, q, bases, maximal)
            generators += size
            if maximal:
                complete += size
            model = Model(p, bases)
            lower = list(model.lower())
            assert len(lower) == 280 and len(model.cache) == 126
            products += len(lower)
            vals, _ = smith(lower, p)
            assert len(vals) == 14
            direct = tuple(v for v in vals if v)
            independent, ranks = compute(scrambled(bases, rng), p, 10)
            expected = tuple(sorted(v for v in (a, b if q else 0) if v))
            assert direct == independent == expected, (n, q, direct, independent)
            lists += 1
            print('Q' if q else 'P', 'p', p, 'a', a, 'b', b, 'L', L,
                  'ranks', ranks, 'exponents', direct, flush=True)
        assert joint[0] == joint[1]
    print('Lists checked by both methods:', lists, 'product rows:', products)
    print('Generator determinants:', generators, 'full balancing checks:', complete)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Please enable assertions.')
    matrices('--extended' in sys.argv)
