#!/usr/bin/env python3
"""Sample the integral basis, the rational projections and prime separation.

Only exact integers are used. Projections are multiplied by phi(m).
This checks identities for the finite parameter sets below.
"""
from collections import Counter
from functools import lru_cache
from itertools import product
from math import gcd


def require(ok, message):
    if not ok:
        raise ValueError(message)


@lru_cache(None)
def units(m):
    # G_1 has a single member, represented by 0.
    return tuple(i for i in range(m) if gcd(i, m) == 1)


@lru_cache(None)
def factors(n):
    out = []
    p = 2
    while p * p <= n:
        if n % p == 0:
            power = 1
            while n % p == 0:
                n //= p
                power *= p
            out.append((p, power))
        p += 1
    if n > 1:
        out.append((n, n))
    return tuple(out)


@lru_cache(None)
def divisors(n):
    return tuple(i for i in range(1, n + 1) if n % i == 0)


@lru_cache(None)
def delta(f, a):
    """Tensor of the local unit vectors after deleting the last unit per fiber."""
    out = [((), 1)]
    for p, power in factors(f):
        start = a % (power // p)
        fiber = list(range(start, power, power // p))
        if fiber[0] == 0:
            fiber = fiber[1:]
        digit = a % power
        require(digit in fiber, 'Expected unit numerator')
        if digit == fiber[-1]:
            out = [(seq + (y,), -sign) for seq, sign in out for y in fiber[:-1]]
        else:
            out = [(seq + (digit,), sign) for seq, sign in out]
    return tuple(out)


def image(P, m, u, x):
    """All scaled projections of (u; x/m) in the deleted-label coordinates."""
    g = gcd(m, x)
    e, b = m // g, x // g
    result = Counter()
    for f in divisors(e):
        scale = len(units(m)) * len(units(f)) // len(units(e))
        terms = [(u * (e // f) % P, b % f, scale)]
        for p, _ in factors(e):
            if f % p:
                terms += [(v * pow(p, -1, P) % P, a * pow(p, -1, f) % f, -z)
                          for v, a, z in terms]
        cost = sum(abs(z) for _, _, z in terms)
        require(cost <= len(units(m)) * (2 if f % 2 and e % 4 == 2 else 1),
                'Projection bound')
        for v, a, z in terms:
            for label, sign in delta(f, a):
                result[f, v, label] += z * sign
    return {k: v for k, v in result.items() if v}


def layers(P, m):
    require(gcd(P, m) == 1, 'Incompatible parameters')
    vectors = {(u, a): image(P, m, u, a) for u in units(P) for a in range(m)}
    retained = set()
    for (u, a), v in vectors.items():
        g = gcd(a, m)
        e = m // g
        require(all(e % f == 0 for f, _, _ in v), 'Unexpected layer')
        d = delta(e, a // g)
        if len(d) == 1 and d[0][1] == 1:
            # Decide retention locally. Flipping two deleted units in size-two
            # fibers can also give a single vector with coefficient +1.
            own = tuple((a // g) % power for p, power in factors(e))
            if d[0][0] == own:
                key = (e, u, own)
                require(key not in retained and v[key] == len(units(m)), 'Diagonal')
                retained.add(key)
    require(len(retained) == len(units(P)) * len(units(m)), 'Basis size')
    relations = 0
    for p, _ in factors(m):
        step = m // p
        for u, i in product(units(P), range(step)):
            v = Counter(vectors[u, i * p])
            for a in range(i, m, step):
                v.subtract(vectors[u * pow(p, -1, P) % P, a])
            require(not any(v.values()), f'Projection on distribution {(P,m,u,p,i)}')
            relations += 1
    return len(vectors), relations


def separation(p, exponent, m):
    """Test both displayed maps of the prime-power exact sequence in U_(Pm)."""
    P = p ** exponent
    d = P * m
    vectors = [image(1, d, 0, i) for i in range(d)]
    for i in range(m):
        # The composite from U_m is zero.
        total = Counter(vectors[(P // p * i % m) * P])
        total.subtract(vectors[(P * i % m) * P])
        for u in units(P):
            total.update(vectors[(u * m + P * i) % d])
        require(not any(total.values()), 'Sequence composite')
    count = 0
    for a in range(d):
        numerator = a * pow(m, -1, P) % P
        if numerator == 0:
            continue
        y = a * pow(P, -1, m) % m
        g = gcd(numerator, P)
        total = Counter(vectors[a])
        for u in range(numerator // g, P, P // g):
            x = (u * m + P * (y * pow(g, -1, m) % m)) % d
            total.subtract(vectors[x])
        require(not any(total.values()), f'Expansion {(p,exponent,m,a)}')
        count += 1
    return m + count


def main():
    params = {(P, m) for P in (1, 4, 5, 7, 9, 11) for m in range(1, 37) if gcd(P, m) == 1}
    params.update((1, m) for m in (60, 68, 105, 138, 140, 156, 204, 315, 420, 840, 1260))
    params.update([(11, 60), (13, 30), (17, 12), (23, 30), (29, 6), (31, 6), (121, 6)])
    count = rels = 0
    for P, m in sorted(params):
        n, r = layers(P, m)
        count += n
        rels += r
    print(f'PASS: {len(params)} parameter pairs, {count} symbols, {rels} distributions.')
    samples = [(2, 2, 15), (2, 3, 21), (3, 2, 20), (3, 3, 10), (5, 2, 12),
               (7, 2, 6), (11, 1, 12), (11, 2, 6), (13, 1, 12), (17, 1, 12)]
    checks = sum(separation(*s) for s in samples)
    print(f'PASS: {checks} composite and expansion identities in {len(samples)} examples.')


if __name__ == '__main__':
    main()
