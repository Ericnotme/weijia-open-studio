#!/usr/bin/env python3
"""Find a checkable integer identity, or a parity obstruction to these generators.

    python3 -I -B decompose.py 204 25 49 89 101 121 137 145 149

The output is JSON. The witness words are those in witnesses.json. Input is
a nonempty list of positive residues strictly less than the degree.
The algorithm is for specific, moderately sized degrees. It never infers
nonalgebraicity from failure of this list of generators.
"""
import argparse
from collections import Counter
import json
from math import gcd
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify

require = verify.require


def add(row, multiplier, other):
    """Sparse integer row operation in place."""
    if not multiplier:
        return
    for a, b in other.items():
        row[a] = row.get(a, 0) + b * multiplier
        if not row[a]:
            del row[a]


def signed(n, v):
    out = {}
    for a, b in v.items():
        if a * 2 != n:
            add(out, b if 2 * a < n else -b, {min(a, n - a): 1})
    return out


def rows_for(n, data):
    """Build rows with both signs of residues retained until projection."""
    rows = {}
    for p in verify.primes(n):
        k = n // p
        # Second half gives the same rows up to sign modulo inverse pairs.
        for i in range(1, (k + 1) // 2):
            row = Counter(i + j * k for j in range(p))
            row[p * i] -= 1
            rows[(p, i)] = row
    for q in sorted(verify.LEVELS):
        if n % q == 0:
            level, w, _ = verify.witness(data, q)
            rows[(q,)] = {x * (n // q): z
                          for x, z in verify.lower(q, level, w).items() if z}
    return rows


def parity(rows, target):
    """Solve by rows over F_2, or return a separating linear functional."""
    pivots = {}

    def pack(row):
        return sum(1 << i for i, z in row.items() if z % 2)

    for j, row in enumerate(rows):
        v, coeff = pack(row), 1 << j
        while v:
            lead = v.bit_length() - 1
            if lead not in pivots:
                pivots[lead] = v, coeff
                break
            x, y = pivots[lead]
            v ^= x
            coeff ^= y

    v, coeff = pack(target), 0
    while v:
        lead = v.bit_length() - 1
        if lead not in pivots:
            # This free coordinate takes value 1. All other free ones take 0.
            functional = 1 << lead
            for i in sorted(pivots):
                mask = pivots[i][0]
                if (mask & functional).bit_count() % 2:
                    functional |= 1 << i
            return None, [i for i in range(1, functional.bit_length())
                          if functional & (1 << i)]
        x, y = pivots[lead]
        v ^= x
        coeff ^= y
    return coeff, None


def solve_integer(n, rows, target):
    """Row echelon form over Z, using only swaps, sign changes and additions.

    Store a sparse expression for each pivot in the original rows.
    Larger exact orders come first to keep the expressions small.
    """
    if not target:
        return {}
    pivots = {}
    order = {i: (gcd(i, n), i) for i in range(1, (n + 1) // 2)}

    def lead(row):
        return min(row, key=order.__getitem__)

    for label, row in rows.items():
        v, coeff = dict(row), {label: 1}
        while v:
            i = lead(v)
            if v[i] < 0:
                v = {j: -x for j, x in v.items()}
                coeff = {j: -x for j, x in coeff.items()}
            if i not in pivots:
                pivots[i] = v, coeff
                break
            old, expr = pivots[i]
            if old[i] > v[i]:
                pivots[i] = v, coeff
                v, coeff, old, expr = old, expr, v, coeff
            multiple = v[i] // old[i]
            add(v, -multiple, old)
            add(coeff, -multiple, expr)

    v, coeff = dict(target), {}
    while v:
        i = lead(v)
        require(i in pivots, 'No integer expression in these rows')
        old, expr = pivots[i]
        multiple, remainder = divmod(v[i], old[i])
        require(remainder == 0, 'Non-integral pivot coefficient')
        add(v, -multiple, old)
        add(coeff, multiple, expr)
    return coeff


def generate(n, w, data=None):
    require(type(n) is int and n >= 2, 'Degree must be at least two')
    verify.balance(n, w)
    if data is None:
        data = verify.read_data()
    result = {'degree': n, 'word': list(w)}
    rows = rows_for(n, data)
    projected = {key: signed(n, row) for key, row in rows.items()}
    target = signed(n, Counter(w))
    bits, obstruction = parity(projected.values(), target)
    if obstruction is not None:
        return dict(result, kind='parity_obstruction', support=obstruction)

    # Use only 0 or 1 copies of each exceptional word. Recover the other
    # coefficients over the integers. The certificate checks the exact result.
    chosen = {}
    for i, (key, row) in enumerate(projected.items()):
        if len(key) == 1 and (bits >> i) & 1:
            chosen[key] = 1
            add(target, -1, row)
    ordinary = {key: row for key, row in projected.items() if len(key) == 2}
    chosen.update(solve_integer(n, ordinary, target))
    residual = dict(Counter(w))
    for key, z in chosen.items():
        add(residual, -z, rows[key])
    require(not signed(n, residual), 'Projection residual is nonzero')
    return dict(result, kind='identity',
                generators=[[q, chosen[q,]] for q, in sorted(k for k in chosen if len(k) == 1)],
                distributions=[[p, i, chosen[p, i]]
                               for p, i in sorted(k for k in chosen if len(k) == 2)],
                pairs=[[a, z] for a, z in sorted(residual.items()) if a * 2 < n],
                half=residual.get(n // 2, 0) if n % 2 == 0 else 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('degree', type=int)
    parser.add_argument('word', type=int, nargs='+')
    args = parser.parse_args()
    try:
        result = generate(args.degree, args.word)
        from check_certificate import check
        check(result)
    except ValueError as exc:
        sys.exit(f'ERROR: {exc}')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
