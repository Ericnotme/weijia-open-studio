"""Compare the predicted elementary divisors with labelled lower products.
No identifications are made in the matrix computation. Python 3.10+.
"""
from itertools import product
from math import comb, prod
from collections import Counter
from local_indices import Local, dimension, exponent, profile


def predicted(n, e):
    m = []
    for r in product(*(range(a//2+1) for a in n)):
        free = tuple(u-2*v for u, v in zip(n, r))
        mult = prod(comb(u, v) - (comb(u, v-1) if v else 0)
                    for u, v in zip(n, r))
        m.extend([e*s for s in profile(free)] * mult)
    assert len(m) == dimension((1,)*sum(n))
    return tuple(sorted(m))


def compare(p, h, g, n, alt=0):
    t = [0, 0, p**(h+1), p**h, (1+p)*p**h]
    r = [0]+[2*h+1+g]*4
    if alt:
        t[4] += p**h
        if p == 2:
            t[4] = p**h + p**(h+2)
        r[2] += 2
        r[3] += 3
        r[4] += 5
    assert all(a or i == 0 for i, a in enumerate(r))
    e = exponent(p, t, r)
    tt = [x for x, a in zip(t, n) for _ in range(a)]
    rr = [x for x, a in zip(r, n) for _ in range(a)]
    want = predicted(n, e)
    real = Local(p, tt, rr, 2).labelled()
    assert real == want, (p, h, g, n, real, want)
    return e, Counter(real)


if __name__ == "__main__":
    counter = 0
    for p, h, g in [(2, 1, 0), (2, 2, 1), (2, 2, 2), (2, 1, 3),
                    (3, 1, 1), (3, 3, 2), (5, 2, 2)]:
        for n in [(2, 1, 1, 1, 1), (4, 1, 1, 1, 1), (3, 2, 1, 1, 1),
                  (2, 3, 1, 1, 1), (2, 2, 2, 1, 1), (1, 2, 2, 2, 1)]:
            for alt in (0, 1):
                e, idx = compare(p, h, g, n, alt)
                if (p, h, g, alt) == (2, 2, 2, 0):
                    print(n, "e =", e, "exponent histogram", dict(idx))
                counter += 1
    print("Small labelled cases:", counter)
    for n in [(4, 3, 1, 1, 1), (3, 2, 2, 2, 1), (2, 3, 3, 1, 1)]:
        e, idx = compare(2, 2, 1, n)
        print(n, "e =", e, "exponent histogram", dict(idx))

    n = (4, 2, 2, 2, 2)
    e, idx = compare(2, 2, 2, n)
    assert idx == {0: 127, 2: 4, 4: 1}
    print(n, "e =", e, "exponent histogram", dict(idx))
