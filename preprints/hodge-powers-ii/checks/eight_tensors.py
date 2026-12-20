"""Exact determinant and restriction checks for Note IX.

All determinants are over the integers. The code performs elimination on
the six-dimensional kernel while tracking the six coefficient parameters.
No third-party packages or random floating-point tests are used.
"""
from itertools import combinations, product
from math import gcd, prod
from random import Random


def det(columns):
    """Fraction-free elimination on a square array given as columns."""
    a=[list(z) for z in columns]
    n=len(a)
    assert all(len(x)==n for x in a)
    if n==0:
        return 1
    prev=sign=1
    for i in range(n-1):
        if not a[i][i]:
            j=next((h for h in range(i+1,n) if a[h][i]),None)
            if j is None:
                return 0
            a[i],a[j]=a[j],a[i]
            sign=-sign
        piv=a[i][i]
        for j in range(i+1,n):
            for k in range(i+1,n):
                v=a[j][k]*piv-a[j][i]*a[i][k]
                a[j][k],rem=divmod(v,prev)
                assert rem==0
        prev=piv
    return sign*a[-1][-1]


def br(x,y):
    return x[0]*y[1]-x[1]*y[0]


def val(x,p):
    assert x
    n=0
    while x%p==0:
        x//=p
        n+=1
    return n


def mask(I):
    return sum(1<<i for i in I)


def primitive(v):
    g=gcd(*v)
    assert g
    return [z//g for z in v]


def rank(p,rows):
    basis={}
    for v in rows:
        z=[x%p for x in v]
        while any(z):
            i=next(i for i,a in enumerate(z) if a)
            if i not in basis:
                d=pow(z[i],-1,p)
                basis[i]=[x*d%p for x in z]
                break
            z=[(x-z[i]*y)%p for x,y in zip(z,basis[i])]
    return len(basis)


def array(L,U):
    """Array of all transversal minors of the determinant map."""
    n=len(L)
    assert len(U)==n and all(len(u)*2==n for u in U)
    W=[[[c*x for x in slot for c in u] for slot in pair]
       for pair,u in zip(L,U)]
    return [det([W[i][(j>>i)&1] for i in range(n)]) for j in range(1<<n)]


def ver(x,k):
    a,b=x
    return tuple(a**(k-1-i)*b**i for i in range(k))


def full_rows(L,p,h,d,totals):
    n=len(L)
    m=n//2
    I=frozenset(range(n))
    def cost(S,T):
        return sum(h[i] for i in T)+sum(d[i][j] for i,j in combinations(S,2)
                                         if (i in T)==(j in T))
    def best(S):
        return min((cost(S,A),A) for A in combinations(sorted(S),len(S)//2-1))
    T=frozenset(best(I)[1])
    B=I-T
    images=[]
    for k in range(1,m+1):
        for chosen in combinations(sorted(T),k-1):
            C,A=I,T
            blocks=[]
            for i in sorted(T-set(chosen)):
                def ell(j):
                    return h[j]+sum((1 if a in A else -1)*d[j][a]
                                    for a in C if a!=j)
                j=min(C-A,key=lambda j:ell(j)-2*d[i][j])
                blocks.append((i,j))
                C=C-{i,j}
                A=A-{i}
                assert cost(C,A)==best(C)[0]
            blocks.append(tuple(sorted(C)))
            table=[1]*(1<<n)
            for inds in blocks:
                U=[ver(L[i][0],len(inds)//2) for i in inds]
                unscaled=array([L[i] for i in inds],U)
                lower=cost(inds,chosen if inds==blocks[-1] else ())
                assert val(gcd(*unscaled),p)==lower
                for q,value in enumerate(unscaled):
                    S={i for t,i in enumerate(inds) if q>>t&1}
                    if len(S) not in (len(inds)//2-1,len(inds)//2):
                        assert value==0
                    else:
                        assert val(value,p)==cost(inds,S)
                for q in range(1<<n):
                    j=sum(((q>>i)&1)<<b for b,i in enumerate(inds))
                    table[q]*=unscaled[j]//(p**lower)
                totals[0]+=1
            assert table[mask(chosen)]%p
            assert all(a==0 for j,a in enumerate(table) if not j&mask(B)
                       and (j&mask(chosen))!=mask(chosen))
            images.append(table)
    assert rank(p,[[a for j,a in enumerate(t) if not j&mask(B)]
                   for t in images])==2**(m-1)

    # Kernel of the restriction, using exactly the coefficient columns
    # from the proof. The case of interest here is m=4.
    assert m==4
    def lift(w):
        U=[None]*n
        for b in B:
            U[b]=ver(L[b][0],3)+(0,)
        for i,v in zip(sorted(T),(w[:3],w[3:],(0,0,0))):
            U[i]=tuple(v)+(1,)
        return array(L,U)
    pivots={}
    for j in range(6):
        w=[int(i==j) for i in range(6)]
        v=lift(w)
        while True:
            g=gcd(*v)
            assert g
            k=next(a for a,t in enumerate(v) if (t//g)%p)
            if k not in pivots:
                break
            z,b=pivots[k]
            v,w=([a*z[k]-t*v[k] for a,t in zip(V,U)]
                 for V,U in ((v,z),(w,b)))
            r=gcd(*w)
            assert r and all(x%r==0 for x in v)
            v,w=[x//r for x in v],[x//r for x in w]
        assert lift(w)==v
        assert all(value==0 for j,value in enumerate(v) if not j&mask(B))
        pivots[k]=v,w
        totals[1]+=1
    allrows=images+[primitive(v) for v,w in pivots.values()]
    assert rank(p,allrows)==14


def test_matrices():
    rng=Random(94820)
    total=[0,0]
    trials=0
    for p,j in product((2,3,5,11),range(5)):
        # Special case at p=2: uneven tail lengths, repeated vertices
        # when permitted by distinct generators.
        T=rng.sample(range(p**4+14),8)
        if j==4:
            q=p**(4 if p==2 else 2)
            T=[1+q**3,1,q*q,1+q*q,1+q+q*q,q**3,q,q+q*q]
        d=[[val(u-v,p) if u!=v else 0 for v in T] for u in T]
        h=[max(row)+(rng.randrange(12) if j else 0) for row in d]
        L=[((1,u),(0,p**r)) for u,r in zip(T,h)]
        full_rows(L,p,h,d,total)
        trials+=1
    T=[11,3,7,23,12,2,6,0]
    h=[3,5,7,4,9,3,5,2]
    d=[[val(u-v,2) if u!=v else 0 for v in T] for u in T]
    L=[((1,u),(0,2**r)) for u,r in zip(T,h)]
    full_rows(L,2,h,d,total)
    trials+=1
    I=set(range(8))
    for reds,a in [({0,3,7},17),({0,3},12),({0},4),(set(),1)]:
        costs=sorted((sum(h[i] for i in A)+sum(d[i][j] for i,j in combinations(I,2)
                         if (i in A)==(j in A)),A) for A in combinations(sorted(I),len(reds)))
        assert costs[0]==(a,tuple(sorted(reds)))
        if reds:
            i=max(reds)
            sc=[(h[j]+sum((1 if k in reds else -1)*d[j][k] for k in I if k!=j)
                 -2*d[i][j],j) for j in sorted(I-reds)]
            if i==7:
                assert [z for z,j in sc]==[8,11,5,-1,1]
            j=min(sc)[1]
            assert j=={7:5,3:2,0:1}[i]
            I-={i,j}
    print('eight slots: %d verified 14 by 256 arrays, %d blocks, '
          '%d kernel lifts'%(trials,*total))


def matchings(I):
    if not I:
        yield ()
        return
    for k in range(1,len(I)):
        for rest in matchings(I[1:k]+I[k+1:]):
            yield ((I[0],I[k]),)+rest


def paired(L,M):
    factors=[]
    for i,j in M:
        values=primitive([br(L[i][s&1],L[j][s>>1]) for s in range(4)])
        factors.append((i,j,values))
    return [prod(t[(s>>a&1)+2*(s>>b&1)] for a,b,t in factors)
            for s in range(1<<len(L))]


def exceptional():
    cases=[(1,1,1,1,1),(1,2,1,2,8),(1,3,9,4,2),(10,12,14,18,7),
           (9,2,6,55,12),(9,3,6,3,34),(14,21,22,25,11)]
    for a,b,c,d,n in cases:
        q=2**n
        L=[((1,0),(0,1))]*2+[((1,0),(0,q))]*2+[
            ((0,1),(2**a,0)),((1,1),(0,2**b)),
            ((1,0),(0,q*2**c)),((1,q),(0,q*2**d))]
        rows=[paired(L,M) for M in matchings(tuple(range(8)))]
        assert len(rows)==105 and rank(2,[r[:16] for r in rows])==12
        # Products using the primitive four-arm determinant, and the
        # ordinary pair products on the centres (rank two in this case).
        F=primitive(array(L[4:],[z[0] for z in L[4:]]))
        assert not F[0]
        centres=[paired(L[:4],M) for M in matchings(tuple(range(4)))]
        assert rank(2,centres)==2
        added=[[F[s>>4]*z[s&15] for s in range(256)] for z in centres]
        assert rank(2,added)==2 and rank(2,rows+added)==14
    print('binary exception: %d configurations, 105 matchings each, '
          'ranks 12 and 14'%len(cases))


if __name__=='__main__':
    test_matrices()
    exceptional()
