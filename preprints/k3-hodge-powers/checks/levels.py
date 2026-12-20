"""Exact integer checks for Note I. Uses subset enumeration and min-plus convolution.

Run with python3 checks/levels.py, with no dependencies. With --csv, emit
the full r=22 comparison table instead. No cycles or period data are sampled.
"""
from collections import Counter
from math import comb, isqrt
import argparse
import csv
import sys


def triangle(b):
    return b * (b + 1) // 2


def cap(t):
    return (isqrt(1 + 8*t) - 1) // 2


def threshold(m, d):
    q, s = divmod(d, m)
    return m*triangle(q) + (q+1)*s


def old_bound(n, d):
    # R226 Theorem C. At most n-1 possible levels, each repeated m times.
    assert n >= 2
    for m in range(1, d+1):
        weights = [a for a in range(1, n) for _ in range(m)]
        if len(weights) >= d and sum(weights[:d]) <= m*n:
            return m-1
    raise ArithmeticError("No finite cutoff")


def comparison(n, d):
    t = cap(n)
    last = (d-1)//t
    m = last+1
    return (n, 2*n, d, t, old_bound(n, d), last, m, threshold(m, d),
            2*m*n-threshold(m, d), comb(m, d % m))


def enumerate_one(n):
    """One block. Neither triangular numbers nor the optimizer are used."""
    counts = Counter()
    def add(start, size, total):
        counts[size, total] += 1
        for j in range(start, n-total+1):
            add(j+1, size+1, total+j)
    add(1, 0, 0)
    return counts


def check():
    tested = present = degree_tests = 0
    for n in range(1, 41):
        blocks = enumerate_one(n)
        # For each possible size store minimum cost and number attaining it.
        best = {0: (0, 1)}
        for m in range(1, 25):
            nxt = {}
            for (s, v), cnt in blocks.items():
                for t, (w, ways) in best.items():
                    d = s + t
                    if d > 22:
                        continue
                    cur = nxt.get(d)
                    if cur is None or v+w < cur[0]:
                        nxt[d] = v+w, cnt*ways
                    elif v+w == cur[0]:
                        nxt[d] = cur[0], cur[1]+cnt*ways
            best = nxt
            for d in range(1, 23):
                tested += 1
                allowed = d <= m*cap(n)
                assert (d in best) == allowed, (n,m,d,best)
                if allowed:
                    c, copies = best[d]
                    present += 1
                    assert (c, copies) == (threshold(m,d), comb(m,d % m))
                    assert c <= m*n
    # A separate convolution uses actual finite sets of codimensions.
    # No interval formula for the PRODUCT is assumed.
    for n in range(1, 13):
        blocks = enumerate_one(n)
        got = {0: {0}}
        for m in range(1, 9):
            nxt = {}
            for (s, v) in blocks:
                for d, degrees in got.items():
                    dest = nxt.setdefault(d+s, set())
                    for old in degrees:
                        dest.update(range(old+v, old+2*n-v+1))
            got = nxt
            for d in range(1,23):
                c = threshold(m,d)
                want = set(range(c, 2*m*n-c+1)) if d <= m*cap(n) else set()
                assert got.get(d,set()) == want, (n,m,d)
                degree_tests += 2*m*n+1
    rows = [(2,21,21), (3,10,10), (4,9,10), (5,8,10),
            (7,6,7), (9,5,7), (12,4,5), (20,3,4)]
    for n, prev, now in rows:
        assert comparison(n,22)[4:6] == (prev,now)
    assert [threshold(m,22) for m in (8,9,10,11)] == [42,39,36,33]
    assert cap(230) == 20 and cap(231) == 21
    assert cap(252) == 21 and cap(253) == 22
    assert comparison(5,22)[6:] == (11,33,77,1)
    assert comparison(5,21)[5] == 10
    # Negative controls: pooling all allowances or using a strict inequality
    # for feasible equality both misclassify an actual case.
    assert threshold(9,22) <= 45 and 9*cap(5) < 22
    assert not (22 < 11*cap(5)) and 22 <= 11*cap(5)
    print(f'Levels: {tested} triples, {present} feasible minima and multiplicities, '
          f'{degree_tests} codimension decisions. All passed.')
    print('Boundary n=5, d=22: previous 8, here 10, first determinant m=11, '
          'codimensions 33 through 77, first multiplicity 1.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Run without -O to enable checks.")
    parser = argparse.ArgumentParser()
    parser.add_argument('--csv', action='store_true')
    if parser.parse_args().csv:
        out = csv.writer(sys.stdout, lineterminator='\n')
        out.writerow(['n','complex_dim','rank','a_n','R226_last_m','note_I_last_m',
                      'first_m','first_p','last_p','first_multiplicity'])
        for n in range(2,254):
            out.writerow(comparison(n,22))
    else:
        check()
