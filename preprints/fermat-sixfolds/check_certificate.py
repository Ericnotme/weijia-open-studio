#!/usr/bin/env python3
"""Check an identity or obstruction without importing the search or elimination code.

Data validation for the generator tables is in verify.py. This program rebuilds
the signed words independently from those tables. All comparisons are exact.
"""
import argparse
import json
from math import gcd, isqrt
from pathlib import Path
import sys

DATA = Path(__file__).resolve().with_name('witnesses.json')
LEVELS = (12, 15, 20, 21, 28, 33, 35, 39, 44, 51, 52, 55, 57, 68)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    d = dict(pairs)
    require(len(d) == len(pairs), 'Duplicate key in JSON')
    return d


def table_words(n):
    data = json.loads(DATA.read_text(encoding='utf8'), object_pairs_hook=unique)
    for q in LEVELS:
        if n % q:
            continue
        if str(q) in data['short']:
            m, w = data['short'][str(q)]
        else:
            m = q
            left, right = data['products'][str(q)]
            w = [x for a in left['triples'] for x in a]
            w.extend(q - x for a in right['triples'] for x in a)
        terms = []
        for a in w:
            if m == q:
                terms.append((a, 1))
            else:
                require(m == 2 * q and q % 2 == 1, 'Unexpected lift')
                if a == q:
                    continue
                if a % 2 == 0:
                    terms.append((a // 2, 1))
                else:
                    terms.extend([(a % q, 1), ((a * pow(2, -1, q)) % q, -1)])
        yield q, [(i * (n // q), z) for i, z in terms]


def distribution(n, p, i):
    require(p >= 2 and n % p == 0 and all(p % j for j in range(2, isqrt(p) + 1)),
            'Expected a prime dividing the degree')
    require(0 < i < n // p, 'Invalid distribution index')
    return [(x, 1) for x in range(i, n, n // p)] + [(p * i, -1)]


def entries(rows, width):
    require(type(rows) is list, 'A table is not a list')
    for row in rows:
        require(type(row) is list and len(row) == width and all(type(x) is int for x in row),
                'Invalid table entry')
        yield row


def check(obj):
    n, w = obj['degree'], obj['word']
    require(type(n) is int and n >= 2 and type(w) is list and w, 'Invalid degree or word')
    require(all(type(x) is int and 1 <= x < n for x in w), 'Invalid residue')
    for t in range(1, n):
        if gcd(t, n) == 1:
            require(2 * sum((t * x) % n for x in w) == n * len(w), f'Failed at unit {t}')
    common = {'degree', 'word', 'kind'}
    words = dict(table_words(n))
    if obj['kind'] == 'parity_obstruction':
        require(set(obj) == common | {'support'}, 'Invalid obstruction fields')
        support = obj['support']
        require(type(support) is list and all(type(x) is int and 0 < 2 * x < n for x in support),
                'Invalid support')
        require(support == sorted(set(support)), 'Support must be sorted and unique')
        f = [0] * n
        for a in support:
            f[a] = f[n - a] = 1
        require(sum(f[x] for x in w) % 2 == 1, 'Functional misses the word')
        for q, terms in words.items():
            require(sum(f[i] * z for i, z in terms) % 2 == 0, f'Nonzero on generator {q}')
        # Test every prime and both orientations of each distribution.
        for p in range(2, n + 1):
            if n % p or any(p % a == 0 for a in range(2, isqrt(p) + 1)):
                continue
            for i in range(1, n // p):
                require(sum(f[x] * z for x, z in distribution(n, p, i)) % 2 == 0,
                        f'Nonzero on distribution {(p, i)}')
        return 'obstruction to the listed generators at this degree only'

    require(obj['kind'] == 'identity', 'Unrecognized certificate kind')
    require(set(obj) == common | {'generators', 'distributions', 'pairs', 'half'},
            'Invalid identity fields')
    v = [0] * n
    for q, c in entries(obj['generators'], 2):
        require(q in words, 'Missing generator')
        for x, z in words[q]:
            v[x] += z * c
    for p, i, c in entries(obj['distributions'], 3):
        for x, z in distribution(n, p, i):
            v[x] += z * c
    for x, c in entries(obj['pairs'], 2):
        require(0 < 2 * x < n, 'Invalid inverse pair')
        v[x] += c
        v[n - x] += c
    require(type(obj['half']) is int and (n % 2 == 0 or obj['half'] == 0), 'Invalid half')
    if n % 2 == 0:
        v[n // 2] += obj['half']
    for x in w:
        v[x] -= 1
    for x, z in enumerate(v):
        require(z == 0, f'Residual coefficient {z} at {x}')
    return 'exact equality in the free group on nonzero residues'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', type=Path, nargs='+')
    for file in parser.parse_args().files:
        try:
            obj = json.loads(file.read_text(encoding='utf8'), object_pairs_hook=unique)
            status = check(obj)
            print(f'PASS  {file.name}   d={obj["degree"]}   {status}')
        except (ValueError, KeyError, TypeError, IndexError, OSError) as exc:
            sys.exit(f'FAILED  {file.name}   {exc}')
