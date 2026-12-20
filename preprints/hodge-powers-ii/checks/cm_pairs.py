"""Mixed CM orders and the odd-reflection criterion, exact arithmetic.

No third-party packages. The vectors live in the ordinary tensor product.
Each mask is read left to right, with 1 for the second basis vector.
"""
from fractions import Fraction as Q
from itertools import combinations_with_replacement, product
from math import comb


def words(n):
    """Reflection-principle ballot words with a chosen pairing."""
    if n%2:
        raise ValueError('even number of slots required')
    def build(i,stack,mask,pairs):
        if i==n:
            assert len(stack)%2==0
            loose=[(a,b,1) for a,b in zip(stack[::2],stack[1::2])]
            yield mask, pairs+loose
            return
        yield from build(i+1,stack+[i],2*mask+1,pairs)
        if stack:
            yield from build(i+1,stack[:-1],2*mask,pairs+[(stack[-1],i,0)])
    return build(0,[],0,[])


def cm_pairs(p,h,i,j,tr,norm):
    """The two tensors, first with one f, then with two leading f's."""
    assert i<j and h[i]>=h[j]
    q,r=p**h[i],p**h[j]
    ans=((0,-q//r,1,0),(norm*q*r,0,-tr*r,1))
    for a,b,c,d in ans:
        # Test multiplication K tensor K -> K in the basis (1,tau).
        assert a-d*q*r*norm==0
        assert b*r+c*q+d*q*r*tr==0
    return ans


def expanded(n,matching,forms):
    out={0:1}
    covered=0
    for i,j,kind in matching:
        x,y=1<<(n-1-i),1<<(n-1-j)
        assert not (covered & (x+y))
        covered |= x+y
        factor=dict(zip((0,y,x,x+y),forms[i,j][kind]))
        out={k|l:c*d for k,c in out.items() for l,d in factor.items() if d}
    assert covered==(1<<n)-1
    return out


def unit_minor(n,forms):
    heads=set()
    terms=0
    for mask,w in words(n):
        v=expanded(n,w,forms)
        head=max(v)
        assert head==mask and v[head]==1 and head not in heads
        heads.add(head)
        terms+=len(v)
    assert len(heads)==comb(n,n//2)
    return len(heads),terms


def orders():
    # The trace and norm cover odd and even fundamental discriminants
    # and local behaviour at 2 including the split algebra.
    specs=((1,1),(1,2),(1,3),(0,1),(0,2),(0,5))
    counts=[0,0,0]
    for p,(tr,norm),n in product((2,3,5,7),specs,(2,4,6,8,10)):
        if n<=6:
            config=combinations_with_replacement((0,1,2,4),n)
        else:
            config=[(0,)*n,(1,)*n,tuple(range(n)),(1,0)*(n//2),
                    tuple((i*i+3*i+2)%7 for i in range(n))]
        for seq in config:
            h=sorted(seq,reverse=True)
            forms={(i,j):cm_pairs(p,h,i,j,tr,norm)
                   for i in range(n) for j in range(i+1,n)}
            a,b=unit_minor(n,forms)
            counts[0]+=1
            counts[1]+=a
            counts[2]+=b
    print('CM: %d local models, %d ballot columns, %d nonzero terms'%tuple(counts))


def mul(A,B):
    return [[sum(u*v for u,v in zip(r,c)) for c in zip(*B)] for r in A]


def flat(A):
    return tuple(x for r in A for x in r)


def mod2(q):
    q=Q(q)
    assert q.denominator%2
    return q.numerator%2


def matrix2(M):
    return [[mod2(x) for x in row] for row in M]


def k3():
    I=[[1,0],[0,1]]
    total=contrast=tensors=0
    for a,b,c in product(range(1,16),range(1,16),range(-15,16,2)):
        D=4*a*b-c*c
        if D<=0:
            continue
        assert D%8 in (3,7)
        if D%8==7:
            # Only one of the three nonzero vectors has odd half-square.
            assert sum((a*x*x+c*x*y+b*y*y)%2 for x,y in
                       ((1,0),(0,1),(1,1)))==1
            contrast+=1
            continue
        G=[[2*a,c],[c,2*b]]
        B=[[Q(2*b,D),Q(-c,D)],[Q(-c,D),Q(2*a,D)]]
        sx=[[-1,Q(-c,a)],[0,1]]
        sy=[[1,0],[Q(-c,b),-1]]
        R=mul(sy,sx)
        assert mul(mul(list(zip(*R)),G),R)==G
        assert mul(G,B)==I
        assert matrix2(mul(mul(R,R),R))==I and matrix2(R)!=I
        u,v=flat(matrix2(B)),flat(matrix2(mul(R,B)))
        assert u==(0,1,1,0) and v[3]==1
        total+=1
        if total<=24:
            for n in (2,4,6,8):
                forms={(i,j):(u,v) for i in range(n) for j in range(i+1,n)}
                tensors+=unit_minor(n,forms)[0]
    print('K3: %d positive Gram matrices with D=3 mod 8, '
          '%d with D=7 mod 8 as controls, %d additional columns'%
          (total,contrast,tensors))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Do not disable assertions')
    orders()
    k3()
