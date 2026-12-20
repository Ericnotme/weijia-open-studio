"""Independent finite tests of the integral calculation in Note II.

This code uses ordinary symmetric functions and exact integer polynomials,
without any p-typical coordinates, Jacobians or complexes. It uses even
unimodular test lattices, including the abstract rank-22 K3 intersection
lattice. It does not compute periods or classes of subvarieties.
"""
from collections import defaultdict
from functools import lru_cache
from math import gcd, isqrt
from itertools import combinations_with_replacement


def acc(dst, src, scalar=1):
    for mon, val in src.items():
        x = dst.get(mon,0) + scalar*val
        if x:
            dst[mon] = x
        else:
            dst.pop(mon,None)


def mul(a,b):
    dst = defaultdict(int)
    for mon,x in a.items():
        for key,y in b.items():
            dst[tuple(sorted(mon+key))] += x*y
    return {m:c for m,c in dst.items() if c}


def div_exact(a, j):
    assert all(v % j == 0 for v in a.values())
    return {m:v//j for m,v in a.items()}


def plus(u,v):
    return tuple(x+y for x,y in zip(u,v))


def fits(a,b):
    return all(x <= y for x,y in zip(a,b))


def cap(n):
    return (isqrt(1+8*n)-1)//2


def independent(columns,p):
    # Each row key is a monomial in complete symmetric functions in the target.
    pivots = {}
    for col in columns:
        v = {m:c%p for m,c in col.items() if c%p}
        while v:
            M = max(v)
            if M not in pivots:
                scale = pow(v[M],-1,p)
                pivots[M] = {m:c*scale % p for m,c in v.items()}
                break
            scale = v[M]
            for m,c in pivots[M].items():
                t = (v.get(m,0) - scale*c) % p
                if t:
                    v[m] = t
                else:
                    v.pop(m,None)
        if not v:
            return False
    return True


def inverse_entries(ranks, k3):
    # Use the hyperbolic basis of U and the dual basis in each negative E8,
    # for which the inverse Gram matrix is minus the sparse Cartan matrix.
    for i in range(2*ranks):
        yield i,i^1,1
    if k3:
        assert ranks==3
        for offset in (6,14):
            for i in range(8):
                yield i+offset,i+offset,-2
            # The three branches out of the trivalent node have lengths 2,4,1.
            for i,j in [(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(2,7)]:
                yield i+offset,j+offset,1
                yield j+offset,i+offset,1


def check(ranks, ns, limits, primes, do_control=False, k3=False):
    size=2*ranks+(16 if k3 else 0)
    inverse=list(inverse_entries(ranks,k3))
    r = size-len(ns)
    assert all(len(v)==size for v in ns)
    assert sum(cap(n) for n in limits) < r or (
        sum(cap(n) for n in limits)==r and
        all(2*n==cap(n)*(cap(n)+1) for n in limits))
    unit = {():1}
    zero = (0,)*len(limits)
    nodes = [(f,i) for f,n in enumerate(limits) for i in range(1,n+1)]

    def weight(node):
        return tuple(node[1] if j==node[0] else 0 for j in range(len(limits)))

    @lru_cache(None)
    def power(f,i,t):
        # Newton identities, expressed in the free h-basis in one color.
        out = {((f,i,t),):t}
        for j in range(1,t):
            acc(out,mul(power(f,i,j),{((f,i,t-j),):1}),-1)
        return out

    @lru_cache(None)
    def ghost(key,t):
        a,b = key
        out = {}
        def vec(node,i):
            return power(node[0],i,t*node[1])
        if isinstance(b,int):
            for i,v in enumerate(ns[b]):
                if v:
                    acc(out,vec(a,i),v)
        else:
            for i,j,c in inverse:
                acc(out,mul(vec(a,i),vec(b,j)),c)
            if a == b:
                out=div_exact(out,2)
        return out

    @lru_cache(None)
    def complete(key,t):
        if t == 0:
            return unit
        out={}
        for j in range(1,t+1):
            acc(out,mul(ghost(key,j),complete(key,t-j)))
        return div_exact(out,t)

    keys = [(node,j) for node in nodes if node[1]==1 for j in range(len(ns))]
    keys += [(a,b) for a,b in combinations_with_replacement(nodes,2)
             if gcd(a[1],b[1])==1 and fits(plus(weight(a),weight(b)),limits)]
    gens = []
    for a,b in keys:
        wt = weight(a) if isinstance(b,int) else plus(weight(a),weight(b))
        t=1
        while fits(tuple(t*x for x in wt),limits):
            gens.append((tuple(t*x for x in wt),complete((a,b),t)))
            t+=1
    gens.sort(key=lambda item:(sum(item[0]),item[0]))
    columns = defaultdict(list)

    def add(i,w,v):
        columns[w].append(v)
        for j in range(i,len(gens)):
            u = plus(w,gens[j][0])
            if fits(u,limits):
                add(j,u,mul(v,gens[j][1]))
    add(0,zero,unit)
    for w,cols in columns.items():
        for p in primes:
            assert independent(cols,p), (ranks,ns,limits,w,p)
    if do_control:
        # A power-sum lattice in place of symmetric functions is unsaturated.
        key=((0,1),0)
        a,b=ghost(key,1),ghost(key,2)
        assert not independent([mul(a,a),b],2)
        assert independent([mul(a,a),complete(key,2)],2)
        # Replacing q(x) by the unhalved inverse-form contraction loses mod 2.
        one=(0,1)
        q=ghost((one,one),1)
        assert not independent([{m:c*2 for m,c in q.items()}],2)
    n = sum(len(v) for v in columns.values())
    return len(columns), n, max(map(len,columns.values()))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    primes = (2,3,5,7,11)
    # Columns of N have a unit minor. Some pairings on N degenerate
    # modulo the test prime. These are lattice examples, not K3 periods.
    samples=[
        (2,[(1,6,0,0)],(5,)),
        (2,[(1,0,0,0)],(2,2)),
        (3,[(1,15,0,0,0,0)],(8,)),
        (3,[(1,2,0,0,0,0)],(4,3)),
        (3,[(1,0,2,0,0,0),(0,0,1,3,0,0)],(5,2)),
        (3,[(1,11,0,0,0,0),(0,0,1,-5,0,0)],(2,2,2)),
        (3,[],(6,3)),
        (2,[(1,2,0,0)],(6,)),
        (2,[(1,6,0,0)],(3,1)),
        (2,[(1,7,0,0)],(1,1,1)),
    ]
    results = [check(*s,primes,do_control=(i==0)) for i,s in enumerate(samples)]
    for h,lim in [(1,(4,)),(7,(2,2)),(6,(3,2))]:
        results.append(check(3,[(1,h)+(0,)*20],lim,primes,k3=True))
    print(f'Lattice: {len(results)} models (3 with the K3 form), {sum(n for n,_,_ in results)} weight '
          f'blocks, {sum(c for _,c,_ in results)} columns per prime, '
          f'maximum block size {max(b for _,_,b in results)}. Primes {primes}. '
          'All passed including negative controls.')
