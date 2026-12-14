"""Reproduce the paired F09 deletion puzzle. Python 3.9+, standard library only."""
import csv
import hashlib
import io
import itertools
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
import sys
from urllib.request import urlopen

URL = 'https://weijia-lab.com/research/f09/history.csv'
DIGEST = '52334333cae9c37f7b66504af32f068ec6d9fd8aa6589524d787980fec8f40ca'


def read_data(path):
    if path:
        data = Path(path).read_bytes()
    else:
        with urlopen(URL, timeout=20) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError('CSV version differs from the puzzle. Use the bundled history.csv.')
    rows = [row for row in csv.DictReader(io.StringIO(data.decode('utf-8-sig')))
            if row['segment'] == 'test']
    if len(rows) != 42 or len({r['start_utc'] for r in rows}) != 42:
        raise ValueError('Expected 42 distinct paired periods.')
    for r in rows:
        if date.fromisoformat(r['end_utc']) - date.fromisoformat(r['start_utc']) != timedelta(days=14):
            raise ValueError('Period length changed.')
    return [(r['start_utc'], Decimal(r['separate_net_bp']) / 100,
             Decimal(r['volume_oos_net_bp']) / 100) for r in rows]


def audit(rows):
    f09 = sum(v for _, v, _ in rows)
    volume = sum(v for _, _, v in rows)
    total = f09 - volume
    print(f'Original test, fixed starting capital: F09 {f09:.6f}% vs volume {volume:.6f}%')
    pairs = sorted([(x - y, day) for day, x, y in rows], reverse=True)
    trials = [(a + b, t, u) for (a, t), (b, u) in itertools.combinations(pairs, 2)]
    removed, first, second = max(trials)
    print(f'Initial lead: {total:.6f} pp. Largest joint contribution: {removed:.6f} pp')
    print(f'Pair: {first} and {second} (UTC start dates)')
    print(f'Fraction removed: {100 * removed / total:.4f}%. Minimum remaining: {total-removed:.6f} pp')
    print(f'Over half removed: {sum(2 * s > total for s, _, _ in trials)}/{len(trials)} pairs')
    print(f'Lead erased: {sum(s >= total for s, _, _ in trials)}/{len(trials)} pairs')
    for n in range(1, len(pairs) + 1):
        remaining = total - sum(v for v, _ in pairs[:n])
        if remaining <= 0:
            print(f'First non-positive minimum after {n} deletions: {remaining:.6f} pp')
            break
    print('Descriptive sensitivity only. No resimulation, probability forecast or live results.')


if __name__ == '__main__':
    audit(read_data(sys.argv[1] if len(sys.argv) > 1 else None))
