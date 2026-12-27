"""Shared auxiliary dimension, including non-affine main vectors."""
from math import prod
from random import Random
from itertools import combinations
from lattice import times, vp, standard, det
from determinants import transversal, veronese, columns, difference, bits


def ver(v, degree):
    a, b = v
    return tuple(a**(degree-z)*b**z for z in range(degree+1))


def joined(X, Y, main):
    f, g = len(X)//2, len(Y)//2
    a, b = main[:2]
    assert a == (1, 0) and b[0] == 1 and b[1]
    U = {0: (1,)+(0,)*(f+g),
         1: (0,)+ver(b, f-1)+tuple(-z for z in ver(b, g-1))}
    for i in X:
        U[i] = ver(main[i], f)+(0,)*g
    for i in Y:
        x = ver(main[i], g)
        U[i] = x[:1]+(0,)*f+x[1:]
    return U


def verify(bases, X, Y):
    def raw(J):
        # Keep the column order of J, even for a nonconsecutive block.
        sign = (-1)**sum(i > j for i, j in combinations(J, 2))
        vals = transversal(columns(veronese(J, bases), bases))
        return {s: sign*z for s, z in vals.items()}

    main = [b[0] for b in bases]
    F = transversal(columns(joined(X, Y, main), bases))
    sign = (-1)**sum(i > j for i, j in combinations(X+Y+(0, 1), 2))
    a, b = main[:2]
    c = prod(main[i][1] for i in X)
    d = prod(main[i][1] for i in Y)
    left = times(raw(X+(0, 1)), raw(Y))
    right = times(raw(X), raw(Y+(0, 1)))
    assert {s: sign*det(a, b)*z for s, z in F.items()} == difference(left, d, right, c)
    return F


def check(n, p, h, rng, star):
    f = rng.randrange(1, n-1)
    order = rng.sample(range(2, 2*n), 2*n-2)
    X, Y = tuple(order[:2*f]), tuple(order[2*f:])
    if star:
        assert p > 2*n
        main = [(i, 1) for i in range(2*n-2)]
        rng.shuffle(main)
        pairs = [(v, (1+i*p, rng.randint(-4, 4)*p)) for i, v in enumerate(main)]
    else:
        pairs = []
        while len(pairs) < 2*n-2:
            a, b, c, d = (rng.randrange(-6, 7) for _ in range(4))
            if a*d-b*c and b:
                pairs.append(((a, b), (c, d)))
    bases = [standard(0, 1), standard(p**h, 1)]+pairs
    F = verify(bases, X, Y)
    if not star:
        return 'identity'
    assert all(det(a, b) % p for a, b in bases)
    # Generic synthetic depths. Prices are added after forming the row.
    r = rng.sample(range(1, 3000), 2*n)
    r[0], r[1] = sorted((r[0]+h, r[1]+h))
    red = set(sorted(X, key=r.__getitem__)[:f-1]+sorted(Y, key=r.__getitem__)[:n-2-f])
    last = max(red, key=r.__getitem__, default=None)
    first = min(set(order)-red, key=r.__getitem__)
    L = r[last] if red else -10**7
    U = r[first]
    if U < min(r[0], r[0]+r[1]-L):
        target, label = bits(red | {first}), 'blue'
    elif r[0]+r[1]-L < min(U, r[0]):
        target, label = bits((red-{last}) | {0, 1}), 'red'
    else:
        return 'neutral'
    values = {s: vp(z, p)+sum(d for i, d in enumerate(r) if (s >> i) & 1)
              for s, z in F.items()}
    assert [s for s, v in values.items() if v == min(values.values())] == [target]
    return label


if __name__ == '__main__':
    from collections import Counter
    rng = Random(800012)
    stats = Counter()
    volume = 0
    for n, reps in [(3, 16), (4, 32), (5, 10)]:
        for i in range(reps):
            prime = (2, 3, 5, 7)[i % 4] if i % 3 == 0 else 13
            result = check(n, prime, 1+i % 6, rng, prime == 13)
            stats[result] += 1
            volume += 1 << (2*n)
    assert stats['blue'] and stats['red']
    print('Shared-column identity:', sum(stats.values()), 'arrays,', volume, 'coordinates')
    print('Star tests with distinct directions at 13:',
          stats['red'], 'red,', stats['blue'], 'blue,', stats['neutral'], 'neutral')
