"""Exact lattice test of the repeated-position lift (Note IX, section 6).

The moment vectors have nonintegral entries. We construct the lattice over
Z_(p) by elimination and test both choices in every external input basis.
"""
from itertools import product
from fractions import Fraction as F
from math import prod
from eight_tensors import val,br,det


def vp(x,p):
    return val(x.numerator,p)-val(x.denominator,p) if x else float('inf')


def coords(B,x):
    """Coordinates in a basis given by columns."""
    n=len(B)
    A=[list(map(F,r)) for r in zip(*B,x)]
    for i in range(n):
        k=next(k for k in range(i,n) if A[k][i])
        A[i],A[k]=A[k],A[i]
        A[i]=[a/A[i][i] for a in A[i]]
        for j in range(n):
            if j!=i and A[j][i]:
                A[j]=[a-A[j][i]*b for a,b in zip(A[j],A[i])]
    return [r[-1] for r in A]


def detq(B):
    den=prod(x.denominator for col in B for x in col)
    # Clear denominators a column at a time.
    A=[[int(x*prod(u.denominator for u in col)) for x in col] for col in B]
    return F(det(A),den)


def lattice(gens,p):
    B=[]
    G=gens[:]
    for i in range(len(G[0])):
        u=min(G,key=lambda z:vp(z[i],p))
        assert u[i]
        G.remove(u)
        G=[[a-(c[i]/u[i])*b for a,b in zip(c,u)] for c in G]
        B.append(u)
    for c in gens:
        assert all(vp(x,p)>=0 for x in coords(B,c))
    return B


def axes(n):
    return [[F(i==j) for i in range(n)] for j in range(n)]


def data(p,sizes,depth,coincident):
    n=sum(sizes)
    V=[]
    a=[]
    clusters=[]
    for idx,k in enumerate(sizes):
        # The second chart contains the direction at infinity.
        # For distinct points choose the Lagrange moment functional,
        # so moments < k-1 vanish although coefficients need denominators.
        t=[p**depth*j for j in range(k)]
        if coincident:
            t=[0]*k
            W=[F(1,p**depth)]*(k-1)+[F(1-k,p**depth)]
        else:
            W=[F(1,prod(z-w for w in t if w!=z)) for z in t]
        assert k>=2 and sum(W)==0
        clusters.append((len(a),t))
        for j,z in enumerate(t):
            h=max(0,-vp(W[j],p))+(j%2)
            v,w=((1,z),(0,1)) if idx==0 else ((z,1),(1,0))
            V.append((v,tuple(x+p**h*y for x,y in zip(v,w))))
        a.extend(W)
    # Integral perturbations joining separate clusters.
    a[0]+=1
    a[-1]-=1
    return V,a,clusters


def test(p,sizes,h,coincident):
    V,a,clusters=data(p,sizes,h,coincident)
    n=len(V)
    m=n-1
    gens=axes(n)
    for start,t in clusters:
        for j in range(2*len(t)):
            g=[F(0)]*n
            for i,z in enumerate(t,start):
                g[i]=a[i]*z**j
            assert vp(sum(g),p)>=0
            if j<len(t):
                gens.append(g)
    B=lattice(gens,p)
    k=next(i for i,x in enumerate(B) if vp(sum(x),p)==0)
    unit_column=B.pop(k)
    b=[u/sum(unit_column) for u in unit_column]
    D=[[u-sum(v)*w for u,w in zip(v,b)] for v in B]
    c=coords(D+[b],a)
    assert c[-1]==0
    k=min(range(m),key=lambda i:vp(c[i],p))
    scale=c[k]
    assert vp(scale,p)>=0
    D.pop(k)
    M=[[v/scale for v in a]]+D+[b]
    assert vp(detq(M),p)==vp(detq(B+[b]),p)
    checked=0
    for X in product(*V):
        # First block columns in U tensor V. Check stability in M
        # before quotienting. The suffix in detq is chosen so that it
        # contains the d_j times y=(1,z).
        first=[]
        for v in M:
            l=coords(M,[x[0]*q for x,q in zip(X,v)])
            r=coords(M,[x[1]*q for x,q in zip(X,v)])
            assert all(vp(u,p)>=0 for u in l+r)
            first.append(l[1:]+r[1:])
        for z in range(-1,m+1):
            last=[d+[z*q for q in d] for d in axes(m)[:-1]]
            found=detq(first+last)*scale
            expected=sum(q*x[0]*prod(br((1,z),y) for j,y in enumerate(X)
                                    if j!=i) for i,(x,q) in enumerate(zip(X,a)))
            # The sign of moving the final d-columns across m+1 columns.
            assert found==(-1)**((m-1)*(m+1))*expected
            assert vp(found,p)>=0
            checked+=1
    return checked


def run():
    configs=((3,),(4,),(5,),(2,2),(2,3),(3,2),(3,3))
    cases=list(product((2,3,5),configs,(1,4),(False,True)))
    trials=sum(test(*c) for c in cases)
    print('repeated slots: %d local lattices and %d determinant identities'
          %(len(cases),trials))


if __name__=='__main__':
    run()
