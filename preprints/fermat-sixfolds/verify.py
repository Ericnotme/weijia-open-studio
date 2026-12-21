#!/usr/bin/env python3
"""Integer checks for the data in the Fermat manuscript, with no dependencies.

Run from any directory. The script does not certify the geometric theorems,
the uniform bound in the text, or the general Hodge conjecture.
"""
from collections import Counter
from fractions import Fraction
from itertools import product
from math import gcd, prod
from pathlib import Path
import json
import sys

LEVELS = {12: (3, 4), 15: (3, 5), 20: (4, 5), 21: (3, 7), 28: (4, 7),
          33: (3, 11), 35: (5, 7), 39: (3, 13), 44: (4, 11), 51: (3, 17),
          52: (4, 13), 55: (5, 11), 57: (3, 19), 68: (4, 17)}
PRODUCTS = {35, 44, 51, 52, 57, 68}
DEFAULT = Path(__file__).resolve().with_name('witnesses.json')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def units(m):
    return [i for i in range(1, m) if gcd(i, m) == 1]


def read_json(path):
    def unique(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), 'Duplicate JSON key')
        return obj
    return json.loads(Path(path).read_text(encoding='utf8'), object_pairs_hook=unique)


def read_data(path=DEFAULT):
    data = read_json(path)
    require(type(data) is dict and set(data) == {'short', 'products'}, 'Unknown witness type')
    require(all(type(x) is dict for x in data.values()), 'Missing level tables')
    require(set(data['products']) == set(map(str, PRODUCTS)), 'Product levels')
    require(set(data['short']) == set(map(str, set(LEVELS) - PRODUCTS)), 'Short levels')
    return data


def balance(n, word):
    require(word and all(type(x) is int and 0 < x < n for x in word), 'Residue range')
    for t in units(n):
        require(2 * sum(t * x % n for x in word) == n * len(word),
                f'Unbalanced modulo {n} at unit {t}')


def decode(row):
    require(type(row) is list and len(row) == 4, 'Wrong row width')
    size, *ops = row
    require(type(size) is int and size > 0, 'Nonpositive multiplicity')
    require(all(isinstance(op, str) and (op == '*' or str(int(op)) == op)
                for op in ops), 'Bad entry')
    require(any(x != '0' for x in ops), 'Empty incidence row')
    if '*' in ops:
        k = ops.index('*')
        require(ops.count('*') == 1 and all(x == '0' for x in ops[:k]),
                'An earlier coordinate is prescribed at a new one-point')
    return size, ops


def check_side(n, side):
    require(type(side) is dict and set(side) == {'triples', 'groups'}, 'Fields of a triple system')
    require(type(side['groups']) is list, 'Expected incidence rows')
    triples = side['triples']
    require(type(triples) is list and len(triples) == 3, 'Expected three curves')
    for a in triples:
        require(type(a) is list and len(a) == 3 and all(type(x) is int and 0 < x < n for x in a),
                'Bad curve triple')
        require(sum(a) % n == 0 and gcd(n, *a) == 1, 'Disconnected or invalid curve')
    counts = [[0] * 3 for _ in range(3)]
    weights = []
    for row in side['groups']:
        size, ops = decode(row)
        weight = 0
        for i, op in enumerate(ops):
            if op == '*':
                branch, order = 1, 1
            else:
                k = int(op)
                branch, order = (0 if k > 0 else 2), abs(k)
            counts[i][branch] += order * size
            weight += triples[i][branch] * order
        weights.append((size, weight % n, gcd(n, weight)))
    require(all(x == y == z > 0 for x, y, z in counts), 'Unbalanced branch counts')
    degrees = tuple(c[0] for c in counts)
    sheets = sum(k * g for k, _, g in weights)
    margin = sheets - n * sum(degrees)
    require(margin > 0, 'Strict negativity failed')
    components = gcd(n, *(a for _, a, _ in weights))
    require(margin % components == 0, 'Component degree')
    ages = tuple(sum(x * t % n for c in triples for x in c) // n for t in units(n))
    require(set(ages) == {4, 5}, 'The triple tensor is not level one')
    return dict(degrees=degrees, weights=weights, sheets=sheets, margin=margin,
                components=components, ages=ages)


def witness(data, q):
    """Return the actual positive word at N and, for products, both side checks."""
    if q in PRODUCTS:
        sides = data['products'][str(q)]
        require(type(sides) is list and len(sides) == 2, 'Expected exactly two sides')
        left, right = [check_side(q, s) for s in sides]
        require(left['ages'] == right['ages'], f'Incompatible ages at {q}')
        w = [t * sign % q for s, sign in zip(sides, (1, -1))
             for triple in s['triples'] for t in triple]
        n, info = q, (left, right)
    else:
        entry = data['short'][str(q)]
        require(type(entry) is list and len(entry) == 2 and type(entry[1]) is list,
                'Expected a level and a list of numerators')
        n, w = entry
        require(type(n) is int and n == (2 * q if q in (33, 39, 55) else q),
                'Unexpected lifting degree')
        require(len(w) == (6 if q == 55 else 4), 'Wrong length for a short word')
        if q == 55:
            require(all(type(x) is int for x in w), 'Expected integer residues')
            require(len(set(w[:5])) == 5 and all(x % 10 == 1 for x in w[:5])
                    and w[-1] == 55, 'S5 stabilizer or diagonal character check')
        info = ()
    balance(n, w)
    return n, w, info


def lower(q, n, w):
    """Formal signed word at q. Use the 2-distribution when n=2q and q is odd."""
    v = Counter()
    if q == n:
        return Counter(w)
    require(n == 2 * q and q % 2, 'Invalid change of level')
    for r in w:
        if r % 2 == 0:
            v[r // 2] += 1
        elif r != q:
            v[r % q] += 1
            v[((r + q) // 2) % q] -= 1
    require(not v[0], 'Unexpected zero symbol')
    return v


def sign_vector(m, v):
    """Mod out by pairs and the half. Coordinates are indexed by 0<i<m/2."""
    return [v[a] - v[m - a] for a in range(1, (m + 1) // 2)]


def signed_word(m, v):
    return [a if z > 0 else m - a for a, z in sorted(v.items()) for _ in range(abs(z))]


def rectangles(q, v):
    labels = LEVELS[q]
    require(prod(labels) == q, 'Label product')
    keys = list(product(*[[t for t in units(r) if 2 * t < r] for r in labels]))
    t = Counter()
    for a, z in v.items():
        if gcd(a, q) == 1:
            key = tuple(min(a % r, (-a) % r) for r in labels)
            t[key] += z
    require(all(t[k] % 2 for k in keys), f'Missing a sign rectangle at {q}')
    return tuple(t[k] for k in keys)


def primes(n):
    p = 2
    while p * p <= n:
        if n % p == 0:
            yield p
            while n % p == 0:
                n //= p
        p += 1
    if n > 1:
        yield n


def distribution_vectors(m):
    for p in primes(m):
        k = m // p
        for i in range(1, k):
            v = Counter(i + j * k for j in range(p))
            v[p * i] -= 1
            yield (p, i), sign_vector(m, v)


def rank_q(matrix):
    """Exact Gaussian elimination using rational numbers."""
    pivots = {}
    for row in matrix:
        r = list(map(Fraction, row))
        for j in range(len(r)):
            if not r[j]:
                continue
            if j not in pivots:
                pivots[j] = [t / r[j] for t in r]
                break
            r = [x - r[j] * y for x, y in zip(r, pivots[j])]
    return len(pivots)


def smith(rows):
    """Smith factors via unimodular Euclidean row/column operations.

    At step k clear its column and row. If the pivot fails to divide any
    entry of the residual matrix, put that entry in the pivot row and
    run Euclid again. In that case the absolute pivot strictly decreases.
    """
    a = [list(r) for r in rows]
    h, w = len(a), len(a[0])
    factors = []
    for k in range(min(h, w)):
        first = next(((i, j) for i in range(k, h) for j in range(k, w) if a[i][j]), None)
        if first is None:
            break
        i, j = first
        a[k], a[i] = a[i], a[k]
        for r in a:
            r[k], r[j] = r[j], r[k]
        while True:
            for i in range(k + 1, h):
                while a[i][k]:
                    c = a[i][k] // a[k][k]
                    a[i] = [x - c * y for x, y in zip(a[i], a[k])]
                    if a[i][k]:
                        a[k], a[i] = a[i], a[k]
            for j in range(k + 1, w):
                while a[k][j]:
                    c = a[k][j] // a[k][k]
                    for r in a:
                        r[j] -= c * r[k]
                    if a[k][j]:
                        for r in a:
                            r[k], r[j] = r[j], r[k]
            if any(a[i][k] for i in range(k + 1, h)):
                continue
            bad = next((i for i in range(k + 1, h) for j in range(k + 1, w)
                        if a[i][j] % a[k][k]), None)
            if bad is None:
                break
            a[k] = [x + y for x, y in zip(a[k], a[bad])]
        factors.append(abs(a[k][k]))
    return factors


def independent_index(q, w):
    """Use only the residue matrix and integer distribution rows, without V_f."""
    size = (q - 1) // 2
    b = [[2 * (x * t % q) - q for x in range(1, size + 1)] for t in units(q)]
    r = size - rank_q(b)
    standard = [v for _, v in distribution_vectors(q)]
    all_rows = standard + [sign_vector(q, w)]
    require(all(sum(a * x for a, x in zip(v, row)) == 0 for row in b for v in all_rows),
            'A proposed lattice vector failed a balance equation')
    old, new = smith(standard), smith(all_rows)
    require(old == [1] * (r - 1) + [2], f'Unexpected standard Smith factors at {q}: {old}')
    require(new == [1] * r, f'Index not one at {q}: {new}')
    return r, prod(old), prod(new)


def conic():
    # Newton recurrence, with weights 1,2,3,4,5. P[j] is a polynomial
    # in e4 with e1=e2=0, e3=e5=1. Terms with negative indices are absent.
    power = [Counter()]
    for j in range(1, 12):
        s = Counter()
        for i in (3, 4, 5):
            sign = (-1) ** (i - 1)
            if j == i:
                s[int(i == 4)] += sign * i
            elif j > i:
                for exp, z in power[j - i].items():
                    s[exp + (i == 4)] += sign * z
        power.append(s)
    require({k: z for k, z in power[11].items() if z} == {0: 11, 2: 11}, 'Newton sum')


def run(path=DEFAULT, verbose=False):
    data = read_data(path)
    conic()
    print(' q    N    |w|   rank    indices     signed rectangle counts')
    for q in sorted(LEVELS):
        n, w, info = witness(data, q)
        v = lower(q, n, w)
        balance(q, signed_word(q, v))
        counts = rectangles(q, v)
        r, old, new = independent_index(q, v)
        print(f'{q:2d}  {n:3d}    {len(w):2d}     {r:2d}     {old} -> {new}      {counts}')
        if verbose:
            for i, s in enumerate(info):
                print('   ', 'AB'[i], 'degrees', s['degrees'], 'boundary sum', s['sheets'],
                      'margin', s['margin'], 'components', s['components'])
                print('     (count, residue, gcd)', s['weights'])
    print('PASS: 14 levels, 12 incidence tables, all integer indices and the conic check.')
    print('This checks the finite data only. The geometric and uniform arguments are on paper.')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verbose', action='store_true')
    parser.add_argument('--data', type=Path, default=DEFAULT)
    args = parser.parse_args()
    try:
        run(args.data, args.verbose)
    except (ValueError, TypeError, IndexError, KeyError, OSError) as exc:
        sys.exit(f'FAILED: {exc}')
