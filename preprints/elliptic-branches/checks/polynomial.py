"""Exact symbolic check. No interpolation and no prime is used.

Fix slots 5,6,7 at 0,1,infinity. Store polynomials in five indeterminates
as exponent vectors packed in base 32. Each label occurs at most fourteen
times in the determinant, or fifteen after multiplying by one difference.
"""
from functools import cache
from factors import TABLE, cover, masks, factors

ONE = {0: 1}
T = [{1 << (5*i): 1} for i in range(5)] + [{}, ONE, None]


def plus(a, b, sign=1):
    c = a.copy()
    for i, u in b.items():
        c[i] = c.get(i, 0) + sign*u
    return {i: v for i, v in c.items() if v}


def times(a, b):
    if not a or not b:
        return {}
    if a == ONE:
        return b
    if b == ONE:
        return a
    c = {}
    for i, x in a.items():
        for j, y in b.items():
            c[i+j] = c.get(i+j, 0)+x*y
    return {i: z for i, z in c.items() if z}


def bracket(i, j):
    if j == 7:
        return ONE
    if i == 7:
        return {0: -1}
    return plus(T[j], T[i], -1)


def arcs(I):
    if not I:
        yield ()
        return
    for j in range(1, len(I), 2):
        for x in arcs(I[1:j]):
            for y in arcs(I[j+1:]):
                yield ((I[0], I[j]),)+x+y


MATCH = list(arcs(tuple(range(8))))


@cache
def coefficient(k, S):
    f = ONE
    for a, b in MATCH[k]:
        i, j = S >> a & 1, S >> b & 1
        if i and j or i and b == 7:
            return {}
        if i:
            f = {m: -v for m, v in f.items()}
        elif not j:
            f = times(f, bracket(a, b))
    return f


def determinant(M):
    # Expand the sparsest columns first. Each successive dictionary
    # consists of all exterior coordinates for this prefix.
    S = sorted(M, key=lambda s: (sum(bool(coefficient(k,s)) for k in range(14)), -s.bit_count()))
    parity = sum(i > j for a, i in enumerate(S) for j in S[a+1:]) % 2
    D = {0: {0: (-1)**parity}}
    for s in S:
        entries = [(k, coefficient(k, s)) for k in range(14) if coefficient(k, s)]
        E = {}
        for subset, f in D.items():
            for k, g in entries:
                if subset >> k & 1:
                    continue
                tgt = subset | (1 << k)
                sign = (-1)**((subset >> k).bit_count() % 2)
                E[tgt] = plus(E.get(tgt, {}), times(f, g), sign)
        D = {k: a for k,a in E.items() if a}
    return D.get(16383, {})


def check(row):
    M = masks(row)
    actual = determinant(M)
    expected = {0: row[1]} if row[1] else {}
    for i, j, e in factors(row):
        for _ in range(e):
            expected = times(expected, bracket(i, j))
    if 'G' in row[2]:
        # G = (A(t_2)P(t_3) - A(t_3)P(t_2))/(t_2-t_3).
        def num(i, j):
            a = ONE
            for k in (0,1,4):
                a = times(a,bracket(k,i))
            for k in (5,6,7):
                a = times(a,bracket(k,j))
            return a
        actual = times(actual, bracket(3, 2))
        expected = times(expected,plus(num(2,3),num(3,2),-1))
    assert actual == expected, (row,len(actual),len(expected),plus(actual,expected)=={})
    return len(actual)


if __name__ == '__main__':
    print('Orbit sizes', cover(),flush=True)
    for j, row in enumerate(TABLE, 1):
        print('Case',j,'monomials',check(row),flush=True)

