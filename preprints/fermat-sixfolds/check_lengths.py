#!/usr/bin/env python3
"""Check the printed upper bounds, two identities and the length-nine example.

The lower bounds across all lifts in Section 9.1 require the argument on
paper. This routine verifies the finite computations used there.
"""
from collections import Counter
from math import gcd
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import check_certificate as cc
import decompose
import verify

require = verify.require

# Read off from the two formulas in Section 9.1, using signed coordinates.
PRINTED = {
    52: ([9, 18, 24, 33, 36], [6, 12, 21, 27, 30],
         [(3, 7, -1), (13, 3, 1)]),
    68: ([3, 6, 15, 21, 25, 27, 30, 39, 42, 49, 50],
         [1, 2, 4, 13, 18, 24, 26, 36, 48],
         [(3, 1, 1), (3, 8, -1), (3, 9, 1), (3, 13, 1), (3, 15, -1)])
}


def printed_identity(q, n, w):
    plus, minus, rest = PRINTED[q]
    dist = ([(2, i, 1) for i in plus] + [(2, i, -1) for i in minus] + rest)
    require(n == 3 * q, 'Unexpected degree for an identity')
    v = Counter(w)
    for a, z in dict(cc.table_words(n))[q]:
        v[a] -= z
    for p, i, k in dist:
        for a, z in cc.distribution(n, p, i):
            v[a] -= k * z
    require(all(v[i] == v[-i % n] for i in range(n)), 'Printed signed identity failed')
    saved = verify.read_json(ROOT / 'examples' / f'degree{n}.json')
    cc.check(saved)
    require(saved['degree'] == n and saved['word'] == w and saved['generators'] == [[q, 1]],
            'Different example in certificate')
    require(sorted(map(tuple, saved['distributions'])) == sorted(dist),
            'Distribution coefficients in the paper and certificate differ')


def boundary():
    b = [14, 25, 31, 74, 79, 86, 92, 103, 117]
    verify.balance(138, b)
    v = verify.lower(69, 138, b)
    expected = Counter([7, 25, 31, 37, 10, 43, 46, 34, 48])
    expected.subtract([47, 50, 5, 17, 24])
    require(v == expected, 'Conversion from 138 to 69 failed')
    verify.balance(69, verify.signed_word(69, v))
    cells = sorted(min(a % 23, -a % 23) for a, z in v.items() if gcd(a, 69) == 1
                   for _ in range(abs(z)))
    require(cells == list(range(1, 12)), 'Expected eleven unit cells at 69')
    obj = verify.read_json(ROOT / 'examples' / 'degree138.json')
    cc.check(obj)
    require(obj['word'] == b + [69] and obj['degree'] == 138 and
            obj['kind'] == 'parity_obstruction', 'Unexpected boundary example')
    print('PASS: length 9, all 11 cells at 69 and a fixed-degree separator at 138.')


def main():
    reps = verify.read_json(ROOT / 'lengths.json')
    require(type(reps) is dict and set(reps) == set(map(str, verify.LEVELS)), 'Levels')
    data = verify.read_data()
    print(' q    d   length    distributions   pair rows   halves')
    counts = Counter()
    for q in sorted(verify.LEVELS):
        n, w = reps[str(q)]
        require(type(n) is int and n >= 2 and type(w) is list, 'Invalid length witness')
        verify.balance(n, w)
        if q in PRINTED:
            printed_identity(q, n, w)
        else:
            v = verify.lower(q, n, w)
            verify.balance(q, verify.signed_word(q, v))
            verify.rectangles(q, v)
        obj = decompose.generate(n, w, data)
        cc.check(obj)
        require(obj['kind'] == 'identity' and obj['generators'] == [[q, 1]],
                f'Unexpected decomposition for {q}')
        counts[len(w)] += 1
        print(f"{q:2d}  {n:3d}      {len(w)}           {len(obj['distributions']):2d}"
              f"            {len(obj['pairs']):2d}          {obj['half']:2d}")
    cumulative = [sum(counts[j] for j in range(1, h + 1)) for h in range(1, 9)]
    require(cumulative == [0, 0, 5, 7, 8, 10, 13, 14], 'Unexpected length counts')
    print('PASS: cumulative upper-witness counts', *cumulative)
    boundary()
    print('Minimality and persistence under arbitrary lifts are arguments on paper.')


if __name__ == '__main__':
    main()
