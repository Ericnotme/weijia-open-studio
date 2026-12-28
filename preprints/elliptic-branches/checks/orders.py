"""Adapted from Note XII. Compare every strict order with the new scan.

Write x=c-d, y=c+d. Sort the ordinary labels by distance to c. A sign
word and the position of d in this list determine all strict comparisons
in the wall argument. We count the union of all allowed masks directly,
independently of the two scans in the proof. Both types of collisions
are tracked. Only the signs and positions matter, not the actual prime.
"""
from functools import cache
from itertools import combinations, product
from collections import Counter
from lattice import cat
from spectrum import star, thresholds, spectrum


def bits(T):
    return sum(1 << i for i in T)


def basic(J, order):
    return bits(sorted(J,key=order.index)[:len(J)//2-1])


def splits(I):
    for j in range(2,len(I),2):
        for Z in combinations(I[1:],j-1):
            A = I[:1]+Z
            yield A,tuple(i for i in I if i not in A)


@cache
def partitions(labels):
    if not labels:
        return ((),)
    data = []
    for n in range(2, len(labels)+1, 2):
        for S in combinations(labels[1:], n-1):
            J = (labels[0],)+S
            rest = tuple(i for i in labels if i not in J)
            for blocks in partitions(rest):
                data.append((J,)+blocks)
    return tuple(data)


def extremes(J):
    k = len(J)//2-1
    return (J[k-1] if k else -1, J[k])


def tables(K):
    attaching = set()
    joined = set()
    paired = set()
    for pi in partitions(K):
        T = sum(bits(J[:len(J)//2-1]) for J in pi)
        paired.add(T)
        choices = [extremes(J) for J in pi]
        attaching.update((T, i, j) for i, j in choices)
        for (a, b), (i, j) in combinations(choices, 2):
            joined.add((T, max(a, i), min(b, j)))
    assert len(paired) == cat(len(K)//2)
    return paired, sorted(attaching), sorted(joined)


@cache
def ordinary(order, I):
    if not I:
        return (0,)
    out = {basic(I, order)}
    for A, B in splits(I):
        for a in ordinary(order, A):
            for b in ordinary(order, B):
                out.add(a+b)
    assert len(out) == cat(len(I)//2)
    return tuple(out)


@cache
def separate(order):
    I = tuple(range(len(order)))
    out = set()
    # A division between the two special labels exists for every
    # partition in which those labels belong to different blocks.
    for A, B in splits(I):
        if 1 not in A:
            for x in ordinary(order, A):
                for y in ordinary(order, B):
                    out.add(x+y)
    return frozenset(out)


def exhaust(m):
    n = 2*m-2
    K = tuple(range(2, 2*m))
    paired, attaching, joined = tables(K)
    totals = Counter()
    c = 6*n+5
    for side in product((-1, 1), repeat=n):
        marks = sorted(c+sign*2*(i+1) for i, sign in enumerate(side))
        for d in range(1, 2*n+2, 2):
            r = [c-d, c+d]+marks+[0]  # index -1 is the missing maximum
            x, y = r[:2]
            order = tuple(sorted(range(2*m), key=r.__getitem__))
            sep = separate(order)
            fixed = paired | sep
            for T, i, j in joined:
                assert r[i]+r[j] != 2*c
                if r[j] < x and r[j]+r[i] < 2*c:
                    fixed.add(T | (1 << j))
                if r[i] > y and r[j]+r[i] > 2*c:
                    fixed.add(3+T-(1 << i))
            active = Counter()
            events = {}
            for T, i, j in attaching:
                if r[j] < x:
                    z, delta = T+(1 << j), x-r[j]
                    events.setdefault(delta, set()).add((z, T+1))
                elif r[i] > y:
                    z, delta = T+3-(1 << i), r[i]-y
                    events.setdefault(delta, set()).add((z, T+1))
                else:
                    z = T+1
                active[z] += 1
            assert len(fixed | active.keys()) == cat(m)
            # Check the new formula for activation, including cases
            # where alpha can only enter in a separated partition.
            forecast = {1+4*bits(T):q for T,q in thresholds(x,y,marks).items()}
            assert set(forecast) == {1+S for S in paired}
            start = fixed | active.keys()
            assert start == {bits(order[i] for i in M) for M in star(2*m)}
            assert {s for s in forecast if s in start} == {s for s,t in forecast.items() if not t}
            totals['orders'] += 1
            for delta in range(1, 2*n-d+1, 2):
                events_at_wall = events.get(delta, set())
                # Each source/destination identifies exactly one exchange
                # but many partitions can give the same exchange.
                updated = Counter()
                for T, i, j in attaching:
                    if r[j] < x-delta:
                        z = T+(1 << j)
                    elif r[i] > y+delta:
                        z = T+3-(1 << i)
                    else:
                        z = T+1
                    updated[z] += 1
                after = fixed | updated.keys()
                assert len(after) == cat(m)
                before = fixed | active.keys()
                entering = after-before
                assert entering == {s for s,t in forecast.items() if t==delta}
                for s in entering:
                    source, = [u for u,v in events_at_wall if v==s]
                    assert source in before-after
                    assert source in start
                totals['new'] += len(entering)
                totals['walls'] += 1
                for source, dest in events_at_wall:
                    assert source in active and dest in after
                    totals['moves'] += 1
                    if dest in sep or dest in active:
                        assert source in after
                        case = 'lower' if source % 4 == 0 else 'upper'
                        why = 'split' if dest in sep else 'same'
                        totals[case+'-'+why] += 1
                active = updated
    assert totals['orders'] == 2**n*(n+1)
    assert totals['walls'] == 2**n*n*(n+1)//2
    print('m =', m, 'orders', totals['orders'], 'walls', totals['walls'],
          'moves', totals['moves'], 'new', totals['new'], flush=True)
    return totals


if __name__ == '__main__':
    total = Counter()
    import sys
    for m in range(2, 7 if '--extended' in sys.argv else 5):
        total.update(exhaust(m))
    print('Collisions:',
          *[k+'='+str(total[k]) for k in sorted(total) if '-' in k])
    assert all(total[a+'-'+b] > 0 for a in ('lower', 'upper') for b in ('split', 'same'))

