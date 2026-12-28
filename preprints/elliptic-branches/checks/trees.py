"""Tree-only formulas. This module takes no slopes, prime, or matrix."""
from itertools import combinations, permutations
from functools import cache
from math import comb
from factors import factors, permute, masks, TABLE


def cat(m):
    return comb(2*m, m)//(m+1)


def validate(r, d):
    """d[i][i] is the depth. Off-diagonal entries are shared lengths."""
    n = len(r)
    assert n % 2 == 0 and n >= 4
    for i in range(n):
        assert r[i] == d[i][i]
        for j in range(n):
            assert 0 <= d[i][j] == d[j][i] <= r[i]
            assert all(d[i][j] >= min(d[i][k], d[k][j]) for k in range(n))


def planar(d):
    def visit(I):
        if len(I) < 2:
            return I
        h = min(d[i][j] for i, j in combinations(I, 2))
        groups = []
        for i in I:
            for G in groups:
                if d[G[0]][i] > h:
                    G.append(i)
                    break
            else:
                groups.append([i])
        return [x for G in groups for x in visit(G)]
    return visit(list(range(len(d))))


def normalization(d):
    order = planar(d)
    m = len(order)//2
    return sum(d[order[i]][order[j]]*cat(k)*cat(m-1-k)
               for k in range(m) for i in range(2*m-2*k-1) for j in [i+2*k+1])


def triple_score(r, d, P):
    return sum(r[i] for i in P)-sum(d[i][j] for i,j in combinations(P,2))


@cache
def patterns():
    # Take one representative for every set of columns on fixed free slots.
    used = set()
    out = []
    for k, row in enumerate(TABLE, 1):
        if not row[1]:
            continue
        base = masks(row)
        mult = tuple(sum(s >> i & 1 for s in base) for i in range(5))
        for pi in permutations(range(5)):
            pi = pi+(5,6,7)
            M = tuple(sorted(permute(s, pi) for s in base))
            if M in used:
                continue
            used.add(M)
            out.append((k, tuple((pi[i],b) for i,b in enumerate(mult)),
                        tuple((pi[i],pi[j],b) for i,j,b in factors(row)), pi))
    assert len(out) == 335
    return tuple(out)


def residual(d, pi):
    """Return valuation of G when certified by distances, or None."""
    a,b,u,v,c,*P = pi
    A = [a,b,c]
    q = {i:d[u][i]-d[v][i] for i in A+P}
    sa, sp = sum(q[i] for i in A), sum(q[i] for i in P)
    normal = sum(d[v][i] for i in A+P)-d[u][v]
    if sa != sp:
        return normal + min(sa,sp), 'different'
    def gap(i):
        return d[u][v]+d[i][a]-d[i][v]-d[a][v]-q[a]
    levels = sorted(gap(j) for j in P)
    k = levels[0]
    if 0 <= k < min(levels[1], gap(b), gap(c)):
        return normal + sa + k, 'single'
    return None, 'skip'


def eight(r, d, P=None, audit=False):
    validate(r, d)
    assert len(r) == 8
    best = max(combinations(range(8),3),key=lambda T:triple_score(r,d,T))
    if P is None:
        P = best
    assert len(set(P)) == 3 and triple_score(r,d,P) == triple_score(r,d,best)
    order = [i for i in range(8) if i not in P]+list(P)
    depth = [r[i] for i in order]
    g = [[d[i][j] for j in order] for i in order]
    sub = normalization(d)
    minima = {}
    for case, cols, edges, pi in patterns():
        extra, group = (residual(g, pi) if case==6 else (0,'pure'))
        if extra is None:
            continue
        x = (sum(depth[i]*k for i,k in cols)+sum(g[i][j]*k for i,j,k in edges)
             + extra - sub)
        if group not in minima or x < minima[group][0]:
            minima[group] = (x, case, tuple(order[i] for i in pi))
    ans = min(z[0] for z in minima.values())
    assert ans >= 0
    return (ans, minima) if audit else ans

