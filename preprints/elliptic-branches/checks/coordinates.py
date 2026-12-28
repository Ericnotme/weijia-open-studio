"""Direct tests in tensor coordinates over Z localized at p.

Derive the tree from integral bases, allowing equal lattices, internal
marks and changes of basis. Compute the Smith list without using prices
or the orbit table. All pairings are used through eight labels unless
a planar calculation is explicitly requested.
"""
from itertools import combinations
from functools import cache
from lattice import (det, Model, cat, smith, primitive, vp, standard, arcs)
from trees import planar


def tree(p, bases):
    r = [vp(det(*B), p) for B in bases]
    assert all(min(vp(z,p) for v in B for z in v) == 0 for B in bases)
    d = [[min(vp(det(u,v),p) for u in B for v in C) for B in bases] for C in bases]
    return r, d


def ray(p, h, x, y, a, rng):
    """One shared path, including h=0. The two special slots come first."""
    L = [standard(0,p**x), standard(p**h,p**y)]
    rays = [(i,1) for i in range(p) if h or i != 1]
    rng.shuffle(rays)
    for r in a:
        v = rays.pop() if r else (0,1)
        L.append((v, (p**r,0)))
    assert all(c == (h if (i,j)==(0,1) else 0)
               for j,row in enumerate(tree(p,L)[1]) for i,c in enumerate(row[:j]))
    return L


def rebase(L, rng):
    changed = []
    for u,v in L:
        for _ in range(rng.randrange(4)):
            r = rng.randint(-3,3)
            u,v = v, tuple(a+r*b for a,b in zip(u,v))
        changed.append((u,v))
    rng.shuffle(changed)
    return changed


@cache
def allpairs(I):
    if not I:
        return [()]
    return [((I[0],I[k]),)+m for k in range(1,len(I))
            for m in allpairs(I[1:k]+I[k+1:])]


def rows(p, L, full=True, order=None):
    model = Model(p,L)
    matchings = allpairs(model.I) if full else arcs(tuple(order))
    for m in matchings:
        # Divide by the full content of each product. This is exactly
        # the product of the primitive pair forms up to a p-unit.
        yield primitive(model.match(m),p)


def actual(p, L, full=True):
    order = planar(tree(p,L)[1]) if not full else None
    a,_ = smith(rows(p,L,full,order),p)
    assert len(a) == cat(len(L)//2)
    return list(a)


def modular(p, L, digits):
    """Separate finite precision reduction on the planar generators.
    Return only after all Catalan-many pivots have been found.
    """
    order = planar(tree(p,L)[1])
    R = rows(p,L,False,order)
    ans, instructions = [], []
    for k in range(digits):
        mod = p**(digits-k)
        waiting = []
        for z in R:
            x = {i:r for i,b in z.items() if (r:=b%mod)}
            for j,c in instructions:
                if j not in x:
                    continue
                v = x[j]
                for i,b in c.items():
                    a = (x.get(i,0)-v*b)%mod
                    if a:
                        x[i] = a
                    else:
                        x.pop(i,None)
                assert j not in x
            j = next((i for i,a in x.items() if a%p), None)
            if j is not None:
                scale = pow(x[j],-1,mod)
                instructions.append((j,{i:v*scale%mod for i,v in x.items()}))
                ans.append(k)
            elif x:
                waiting.append({i:a//p for i,a in x.items()})
        R = waiting
        if not R:
            break
    assert len(ans) == cat(len(L)//2), 'increase precision or check the rank'
    return ans

