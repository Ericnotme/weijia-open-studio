#!/usr/bin/env python3
"""Finite stress test of the length filtration, independent of Sections 3--6.

For each 2 <= d <= 420 use the integer balance equations and distributions.
Compute *all* possible cosets of balanced words. For each nonzero coset
exclude small Hamming weights modulo 2, by exact finite search.

This is a bounded check, not the proof for unbounded degrees. See REVIEW.md.
"""
import argparse
from collections import Counter
from functools import lru_cache
from itertools import combinations
import json
from math import gcd, prod
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
# Only the input tables and the conversion to signed words are shared.
from check_certificate import table_words, unique


def require(ok, message):
    if not ok:
        raise ValueError(message)


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def signed(d, terms):
    """Free signed coordinates 1 <= i < d/2."""
    v = Counter()
    for a, z in terms:
        require(0 < a < d, 'Invalid letter')
        if a * 2 != d:
            v[min(a, d - a)] += z if a * 2 < d else -z
    return {a: z for a, z in v.items() if z}


def distribution_rows(d):
    for p in range(2, d + 1):
        if d % p or any(p % i == 0 for i in range(2, p)):
            continue
        step = d // p
        for i in range(1, step):
            terms = [(j, 1) for j in range(i, d, step)]
            terms.append((p * i, -1))
            yield signed(d, terms)


def subtract(a, k, b):
    for i, z in b.items():
        a[i] = a.get(i, 0) - k * z
        if a[i] == 0:
            del a[i]


def lattice_basis(rows, order):
    """Euclidean elimination with integral row operations on the distributions."""
    pivots = {}
    for row in rows:
        v = dict(row)
        while v:
            i = min(v, key=order.__getitem__)
            if v[i] < 0:
                v = {j: -a for j, a in v.items()}
            if i not in pivots:
                pivots[i] = v
                break
            if v[i] < pivots[i][i]:
                v, pivots[i] = pivots[i], v
            w = pivots[i]
            subtract(v, v[i] // w[i], w)
    return list(pivots.values()), prod(v[i] for i, v in pivots.items())


def full_row_rank(matrix, prime):
    """A nonzero maximal minor modulo a prime is nonzero over Q."""
    pivots = {}
    for row in matrix:
        v = [x % prime for x in row]
        for j in range(len(v)):
            if not v[j]:
                continue
            if j not in pivots:
                inv = pow(v[j], -1, prime)
                pivots[j] = [z * inv % prime for z in v[j:]]
                break
            a = v[j]
            for k, z in enumerate(pivots[j], j):
                v[k] = (v[k] - a * z) % prime
        else:
            return False
    return True


def binary_quotient(basis, order):
    """Return the syndrome of each coordinate and all independent half-rows.

    'order' maps original indices to pivot positions, numbered from zero.
    Each bit in a syndrome is a free coordinate after binary elimination.
    A dependence among the integer basis rows mod 2 can be divided by 2.
    """
    pivots, halves = {}, []
    for i, row in enumerate(basis):
        x = sum(1 << order[j] for j, z in row.items() if z % 2)
        used = 1 << i
        while x:
            a = x.bit_length() - 1
            if a not in pivots:
                pivots[a] = x, used
                break
            y, subset = pivots[a]
            x ^= y
            used ^= subset
        else:
            half = {}
            for j in bits(used):
                subtract(half, -1, basis[j])
            require(all(z % 2 == 0 for z in half.values()), 'Non-integral half')
            halves.append({j: z // 2 for j, z in half.items()})
    reduced = []
    for j in range(len(order)):
        mask = 1 << j
        if j in pivots:
            tail = pivots[j][0] ^ mask
            mask = 0
            for i in bits(tail):
                mask ^= reduced[i]
        reduced.append(mask)
    return {a: reduced[pos] for a, pos in order.items()}, halves


def syndrome(columns, word):
    out = 0
    for i, z in word.items():
        if z % 2:
            out ^= columns[i]
    return out


def parity_search(columns, target, bound, actions):
    """Can <= bound columns sum to target over F_2? Repetition is harmless.

    All targets supplied here have been checked to be invariant under the
    unit actions. A bit set in the target must be hit by some column. Each
    translate of its support must also be hit. Additional tests can only
    prune the search, never introduce a false lower bound.
    """
    m = len(columns)
    pair = {0, *columns.values()}
    pair.update(a ^ b for a, b in combinations(columns.values(), 2))
    if bound == 2:
        return target in pair, 1
    require(bound > 2 and target != 0, 'Invalid short-word search')

    # Pick one orbit of tests. Each selected column can pay for at most
    # 'capacity' of them. Compare the ratios exactly by cross multiplication.
    best = None
    for bit in bits(target):
        support = [i for i, col in columns.items() if (col >> bit) & 1]
        orbit = {tuple(sorted(g[i] for i in support)) for g in actions}
        capacity = max(Counter(i for row in orbit for i in row).values())
        if len(orbit) > capacity * bound:
            return False, 0
        if (best is None or len(orbit) * best[1] > len(best[0]) * capacity or
                (len(orbit) * best[1] == len(best[0]) * capacity and len(support) < best[2])):
            best = orbit, capacity, len(support)

    orbit, capacity, _ = best
    # One letter must lie in this support. Normalize it by a unit action.
    first = {min(g[i] for g in actions) for i in min(orbit)}
    extended = dict(columns)
    mask = target
    for j, row in enumerate(sorted(orbit), m):
        mask |= 1 << j
        for i in row:
            extended[i] |= 1 << j
    choices = {}
    for i, col in extended.items():
        for j in bits(col):
            choices.setdefault(j, []).append(i)
    order = sorted(choices, key=lambda j: len(choices[j]))
    original = (1 << m) - 1

    @lru_cache(maxsize=250000)
    def possible(residual, left):
        if (residual >> m).bit_count() > left * capacity:
            return False
        if left == 2:
            # Only necessary to check the original coordinates.
            return (residual & original) in pair
        if not residual:
            return True
        for j in order:
            if residual & (1 << j):
                return any(possible(residual ^ extended[i], left - 1) for i in choices[j])
        raise ValueError('A test has no column')

    answer = any(possible(mask ^ extended[i], bound - 1) for i in first)
    states = possible.cache_info().misses
    possible.cache_clear()
    return answer, states


def check_degree(d, lengths):
    m = (d - 1) // 2
    indices = range(1, m + 1)
    units = [t for t in indices if gcd(t, d) == 1]  # one per sign pair
    matrix = [[2 * (i * t % d) - d for i in indices] for t in units]
    rows = list(distribution_rows(d))
    reps = {q: signed(d, w) for q, w in table_words(d)}
    for v in rows + list(reps.values()):
        require(all(sum(z * b[a - 1] for a, z in v.items()) == 0 for b in matrix),
                f'd={d}: non-balanced input')
    # Both moduli are prime. A successful check at either one suffices.
    require(any(full_row_rank(matrix, p) for p in (1009, 10007, 1000003)),
            f'd={d}: a maximal minor is needed')
    priority = {i: (gcd(i, d), i) for i in indices}
    basis, minor = lattice_basis(rows, priority)
    require(len(basis) + len(matrix) == m, f'd={d}: rank mismatch')
    order = {a: j for j, a in enumerate(sorted(indices, key=lambda a: (-gcd(a, d), a)))}
    columns, halves = binary_quotient(basis, order)
    require(minor == 1 << len(halves), f'd={d}: lattice index bound not sharp')
    require(all(syndrome(columns, row) == 0 for row in rows), 'Distribution survived')
    # Distinct syndromes give distinct cosets. The minor bounds the index
    # from above, so the following list is exhaustive.
    classes = {0}
    for row in halves:
        h = syndrome(columns, row)
        require(h not in classes, f'd={d}: dependent half-rows')
        classes |= {x ^ h for x in classes}
    require(len(classes) == minor, 'Incomplete class list')
    known = {0: 0}
    for q, v in reps.items():
        r = syndrome(columns, v)
        require(r in classes and r not in known, f'd={d}: dependent level {q}')
        known.update({x ^ r: max(k, lengths[q]) for x, k in known.items()})
    if minor == 1:
        return 0, 0

    # Directly verify equivariance, including invariance of each syndrome.
    actions = []
    for t in units:
        g = {i: min(i * t % d, -i * t % d) for i in indices}
        require(set(g.values()) == set(indices), 'Invalid unit permutation')
        moved = {i: columns[g[i]] for i in indices}
        require(all(syndrome(moved, row) == 0 for row in basis), 'Action on relations')
        require(all(syndrome(moved, row) == syndrome(columns, row) for row in halves),
                'A coset is not invariant')
        actions.append(g)
    total = 0
    for target in sorted(classes - {0}):
        # An unlisted coset must have no representative of length <= 8.
        bound = known.get(target, 9) - 1
        found, states = parity_search(columns, target, bound, actions)
        require(not found, f'd={d}: examine parity target {target} through length {bound}')
        total += states
    return len(classes) - 1, total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--through', type=int, default=420, help='last degree (2..420)')
    parser.add_argument('--verbose', action='store_true')
    args = parser.parse_args()
    if not 2 <= args.through <= 420:
        parser.error('The validated range is 2 through 420')
    raw = json.loads((ROOT / 'lengths.json').read_text(encoding='utf8'), object_pairs_hook=unique)
    lengths = {int(q): len(w) for q, (_, w) in raw.items()}
    total = 0
    for d in range(2, args.through + 1):
        count, states = check_degree(d, lengths)
        total += count
        if args.verbose:
            print(f'{d:3d}   {count:3d} nonzero cosets   {states:10d} search calls', flush=True)
        elif d % 50 == 0:
            print(f'Checked up to {d}, {total} nonzero cosets so far.', flush=True)
    if args.through == 420:
        require(total == 656, 'Unexpected class count')
    print(f'PASS: d=2..{args.through}, {total} nonzero cosets, all length thresholds through 8.')
    print('The range is finite. Uniform lower bounds require the manuscript.')


if __name__ == '__main__':
    main()
