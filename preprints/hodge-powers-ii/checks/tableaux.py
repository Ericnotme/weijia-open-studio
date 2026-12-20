"""Exact exterior algebra tests for integral symplectic invariants.

Python 3.10+, standard library. The order prioritizes the copy indices for
the first colour, then those for the second colour, and so on. The largest
occupied-position mask is the leading exterior word. Tests expand all row
classes in the listed small cases without using the leading-term rule.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations, product
from math import prod


def wedge(a,b):
    """Sign times the union of masks. A repeated letter kills the term."""
    if a & b:
        return 0
    u,parity=b,0
    while u:
        bit=u & -u
        parity^=(a & (bit-1)).bit_count() & 1
        u-=bit
    return -(a|b) if parity else (a|b)


def multiply(x,y):
    z=defaultdict(int)
    for a,c in x.items():
        for b,d in y.items():
            u=wedge(a,b)
            if u:
                z[abs(u)]+=c*d if u>0 else -c*d
    return {a:c for a,c in z.items() if c}


def letter(m,g,colour,copy):
    return 1 << (2*g*m-1-(colour*m+copy))


def rows(m,d,normalized):
    """Expand the sum pullback directly, then collect by copy content."""
    g=len(d)
    ans=defaultdict(dict)
    for j in range(1,g+1):
        den=prod(d[:j]) if normalized else 1
        for planes in combinations(range(g),j):
            num=prod(d[t] for t in planes)
            assert num%den==0
            colours=[2*t+i for t in planes for i in (0,1)]
            for positions in product(range(m),repeat=2*j):
                idx=tuple(sorted(positions))
                mask=sum(letter(m,g,i,a) for i,a in zip(colours,positions))
                assert mask not in ans[idx]
                ans[idx][mask]=num//den
    return ans


def tableaux(g,m):
    """Visit all semistandard shapes with even parts inside m by 2g."""
    def extend(block):
        yield block
        if len(block)==m:
            return
        below=block[-1] if block else (-1,)*(2*g)
        for size in range(2,len(below)+1,2):
            for row in combinations_with_replacement(range(below[0]+1,m),size):
                if all(i>j for i,j in zip(row,below)):
                    yield from extend(block+(row,))
    return extend(())


def content(t,m):
    c=Counter(i for row in t for i in row)
    return tuple(c[i] for i in range(m))


def head(t,m,g):
    cells=[letter(m,g,j,i) for row in t for j,i in enumerate(row)]
    assert len(set(cells))==len(cells)
    return sum(cells)


def signed_perms(g):
    for perm in permutations(range(1,g+1)):
        inversion=sum(x>y for j,y in enumerate(perm) for x in perm[:j])
        for eps in product((-1,1),repeat=g):
            yield tuple(i*s for i,s in zip(perm,eps)),(-1)**inversion*prod(eps)


@lru_cache(maxsize=None)
def one_plane(m,b):
    # Each copy gives 1 + t_i z + t_i z^{-1} + t_i^2.
    if b<0:
        return one_plane(m,-b)
    if b>m:
        return {}
    w=Counter()
    for pairs in product((0,1,-1,2),repeat=m):
        if sum(x for x in pairs if x!=2)==b:
            w[tuple(abs(x) for x in pairs)]+=1
    return w


@lru_cache(maxsize=None)
def weyl(g,m):
    """Weyl denominator computation, no tableau or hook formula."""
    a=Counter()
    for w,sign in signed_perms(g):
        tmp={(0,)*m:sign}
        for j,u in enumerate(w,1):
            b=one_plane(m,j-u)
            nxt=Counter()
            for x,c in tmp.items():
                for y,d in b.items():
                    nxt[tuple(r+s for r,s in zip(x,y))]+=c*d
            tmp=nxt
            if not tmp:
                break
        a.update(tmp)
    assert min(a.values())>=0
    return +a


def check(g,m,d,normalized=True):
    generators=rows(m,d,normalized)
    # Retain only the current recursion stack of products.
    stack=[{0:1}]
    heads=set()
    weight=Counter()
    terms=0
    ranks=Counter()
    for t in tableaux(g,m):
        if t:
            del stack[len(t):]
            stack.append(multiply(stack[-1],generators[t[-1]]))
        x=stack[-1]
        h=max(x)
        assert h==head(t,m,g) and h not in heads
        heads.add(h)
        assert abs(x[h])==(1 if normalized else prod(prod(d[:len(r)//2]) for r in t))
        terms+=len(x)
        for p in (2,3,5,11):
            if x[h]%p:
                ranks[p]+=1
            else:
                assert all(u%p==0 for u in x.values())
        weight[content(t,m)]+=1
    assert weight==weyl(g,m)
    if normalized:
        assert all(ranks[p]==len(heads) for p in (2,3,5,11))
    return len(heads),terms,len(weight),list(ranks.values())


CASES=[(1,6,(1,)),(2,4,(1,1)),(2,4,(1,2)),(2,4,(1,30)),
       (3,3,(1,1,1)),(3,3,(1,2,30)),(3,3,(2,4,24)),
       (4,2,(1,2,6,66)),(5,2,(1,1,2,4,12)),
       (2,5,(1,6)),(2,6,(1,2)),(3,4,(1,2,6)),(4,3,(1,2,6,66))]


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    counts=Counter()
    for g,m,d in CASES:
        assert len(d)==g and all(y%x==0 for x,y in zip(d,d[1:]))
        n,k,b,r=check(g,m,d)
        counts.update(tableaux=n,terms=k,blocks=b)
        print(g,m,d,n,k,b,r,flush=True)
    n,k,b,r=check(2,4,(1,30),False)
    assert r[0]==r[1]==r[2]<r[3]==n
    print('Unnormalized control at 2, 3, 5 and 11:',r)
    print('Normalized counts:',dict(counts))
    print('All leading coefficients are units. The block counts agree with the Weyl denominator.')

