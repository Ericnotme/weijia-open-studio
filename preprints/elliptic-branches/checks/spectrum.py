"""Smith valuations for the case of one common path.

C_0=1. A subset is a tuple of zero-based positions in an ordered list.
Weights and shared lengths may be equal. Integer inputs give integer
outputs, including one zero for each unit pivot.
"""
from bisect import bisect_left, bisect_right
from collections import Counter
from functools import cache
from itertools import combinations
from trees import cat, normalization, validate


def accepts(word):
    # Descending prices. A zero supplies a blue, a one asks for a red.
    room = pending = 0
    for c in reversed(word):
        if not c:
            pending += 1
        elif room:
            room -= 1
        elif pending >= 3:
            room, pending = pending-3, 0
        else:
            return False
    return True


@cache
def star(n):
    assert n % 2 == 0 and n >= 2
    out = []
    # Generate only prefixes that pass the scan, in reverse price order.
    def visit(i, room, pending, reds):
        if i < 0:
            out.append(reds)
            return
        visit(i-1, room, pending+1, reds)
        if room:
            visit(i-1, room-1, pending, (i,)+reds)
        elif pending >= 3:
            visit(i-1, pending-3, 0, (i,)+reds)
    visit(n-1, 0, 0, ())
    assert len(out) == cat(n//2)
    return tuple(out)


@cache
def engaged(n, i, j):
    # Insert the red at i and the blue at j+1 in a word on n labels.
    assert 0 <= i <= j <= n
    result = []
    for T in star(n):
        word = [k in T for k in range(n)]
        word.insert(j, False)
        word.insert(i, True)
        if accepts(word):
            result.append(T)
    return frozenset(result)


def thresholds(x, y, a):
    """a sorted. Include thresholds beyond the geometric range."""
    assert 0 <= x <= y and list(a) == sorted(a)
    H = {}
    for t in sorted({0} | {max(0,x-z,z-y) for z in a}):
        hit = engaged(len(a), bisect_left(a,x-t), bisect_right(a,y+t))
        assert H.keys() <= hit
        for T in sorted(hit):
            H.setdefault(T,t)
    assert len(H) == cat(len(a)//2)
    return H


def spectrum(h, x, y, ordinary, paths=False):
    x,y = sorted((x,y))
    a = sorted(ordinary)
    assert len(a) % 2 == 0 and len(a) >= 2 and min(a) >= 0 and 0 <= h <= x
    r = sorted([x,y]+a)
    start = Counter(sum(r[i] for i in S) for S in star(len(r)))
    still = start.copy()
    lines = []
    for T,q in thresholds(x,y,a).items():
        if q >= x:
            continue
        b = sum(a[i] for i in T)+x-q
        still[b] -= 1
        assert still[b] >= 0
        lines.append((T,q,b))
    if paths:
        return sorted(still.elements()), lines
    ans = sorted(list(still.elements())+[b-max(0,h-q) for T,q,b in lines])
    assert len(ans) == cat(len(r)//2) and min(ans) >= 0
    return ans


@cache
def powers(n):
    return {(i,j):cat(n//2-1)-len(engaged(n-2,i,j-1))
            for i,j in combinations(range(n),2)}


def bound(r, d, order=None):
    validate(r,d)
    n = len(r)
    if order is None:
        order = sorted(range(n), key=r.__getitem__)
    assert sorted(order) == list(range(n))
    return (sum(r[order[i]] for S in star(n) for i in S)
            + sum(k*d[order[i]][order[j]] for (i,j),k in powers(n).items())
            - normalization(d))

