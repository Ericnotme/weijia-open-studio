"""Supplement to Note XII. Python 3.10+, standard library.

No imported arithmetic model. Check both coefficient tables by scanning
the subsets, then count the leading coordinates of the 378 products.
Also check a single involution of the 28 pairs, valid at all primes.
"""
from collections import Counter
from itertools import combinations, product
from functools import cache

I = '01234567'
R = (7, 8, 10, 11, 19, 20, 19, 20)
GROUPS = {'P': ('03 67', '14 25'), 'Q': ('12 67', '05 34')}
SWAPS = '03:12 04:06 05:14 07:16 15:17 24:26 25:34 27:36 35:37'


def choose(j, k):
    return (''.join(s) for s in combinations(j, k))


def minus(j, s):
    return ''.join(i for i in j if i not in s)


def union(*blocks):
    total = ''.join(blocks)
    assert len(set(total)) == len(total)
    return ''.join(sorted(total))


def high(s):
    return sum(i >= '4' for i in s)


def depth(s):
    return sum(R[int(i)] for i in s)


def overlaps(tree):
    h = dict.fromkeys(choose(I, 2), 0)
    for group in GROUPS[tree]:
        x, y = group.split()
        h.update(dict.fromkeys(choose(union(x, y), 2), 1))
        h[x], h[y] = 7, 4 if y == '67' else 7
    assert Counter(h.values()) == {0: 16, 1: 8, 4: 1, 7: 3}
    return h


def pairs():
    f = {s: s for s in choose(I, 2)}
    for change in SWAPS.split():
        s, t = change.split(':')
        assert f[s] == s and f[t] == t and s != t
        f[s], f[t] = t, s
    p, q = overlaps('P'), overlaps('Q')
    for s, t in f.items():
        assert f[t] == s
        assert (depth(s), high(s), p[s], q[s]) == (depth(t), high(t), q[t], p[t])
    print('Pair involution:', len(f), 'pairs,', sum(f[j] == j for j in f), 'fixed.')


@cache
def parts(j):
    if not j:
        return ((),)
    return tuple((s,)+rest for k in range(2, len(j)+1, 2)
                 for s in choose(j, k) if j[0] in s
                 for rest in parts(minus(j, s)))


def table(tree):
    h = overlaps(tree)
    special = '03' if tree == 'P' else '05'
    exceptions = {special: ('', '0', 'a')}
    if tree == 'Q':
        exceptions['124567'] = ('16', '12', 'b')
    lead, seen = {}, Counter()
    for k in (2, 4, 6, 8):
        for j in choose(I, k):
            costs = {}
            for t in (k//2-1, k//2):
                for s in choose(j, t):
                    costs[s] = depth(s) + sum(
                        h[u] for v in (s, minus(j, s)) for u in choose(v, 2))
                    seen[k] += 1
            m = min(costs.values())
            winners = {s for s in costs if costs[s] == m}
            if j in exceptions:
                w, v, ext = exceptions[j]
                assert winners == {w, v}
                assert (len(v)-len(w), high(w)-high(v)) == (
                    (1, 0) if ext == 'a' else (0, 1))
            else:
                assert len(winners) == 1, (j, winners)
                w, = winners
            assert len(w) == k//2-1
            for s in costs.keys()-winners:
                assert len(s) >= len(w)
                assert costs[s]-m >= 1+max(0, high(s)-high(w)), (tree, j, s)
            lead[j] = w
            if k == 6:
                assert len({lead[u] for u in choose(j, 4)}) == 3
    assert seen == {2: 84, 4: 700, 6: 980, 8: 126}
    assert len(lead) == 127 and lead[I] == ('012' if tree == 'P' else '013')
    print(tree, len(lead), 'blocks,', sum(seen.values()), 'coordinates.')
    print('Equal base costs at', sorted(exceptions))
    return lead, exceptions


def lower(tree, lead, exceptions):
    ordinary = {'', '0', '1', '2', '3', '6', '01', '02', '03', '13', '23'}
    ordinary |= {'06', '12'} if tree == 'P' else {'16'}
    missing = {'012': 'a'} if tree == 'P' else {'013': 'a', '12': 'b'}
    top, pure, extra = Counter(), set(), Counter()
    for partition in parts(I):
        if len(partition) == 1:
            continue
        base = union(*(lead[j] for j in partition))
        top[base] += 1
        options = [[(lead[j], '')] + ([exceptions[j][1:]] if j in exceptions else [])
                   for j in partition]
        if all(len(t) == 1 for t in options):
            pure.add(base)
        for terms in product(*options):
            s = union(*(x for x, w in terms))
            w = ''.join(d for x, d in terms)
            if s in ordinary:
                continue
            assert s in missing and missing[s] == w
            extra[s, w, partition] += 1
    assert sum(top.values()) == 378 and set(top) == pure == ordinary
    pair = '03' if tree == 'P' else '05'
    assert extra == Counter({(s, e, (j, minus(I, j))): 1
                             for s, e in missing.items()
                             for j in [pair if e == 'a' else '03']})
    print('Leading sets and counts:', ' '.join(
        (s or '-')+'='+str(top[s]) for s in sorted(top, key=lambda t: (len(t), t))))
    print('Additional coordinates:', *sorted(extra))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Please enable assertions.')
    pairs()
    for name in GROUPS:
        lower(name, *table(name))
    print('All finite table checks passed.')

