"""Spinor cubics, the boundary chart and the Fourier kernel of Note VII.

All arithmetic is exact. We use twice the symmetric part so that every
matrix entry is integral. The numerator of the divided Poincare kernel
is computed in a 12-letter exterior algebra, without matrix identities.
"""
from itertools import combinations, permutations, product
from math import gcd
from random import Random
from three_forms import form, adj, mat, mul, gram, basis, P
from tableaux import multiply

Z=(0,0,0)
E=tuple(tuple(int(i==j) for i in range(3)) for j in range(3))
W=[(e,Z) for e in E]+[(Z,e) for e in E]


def C(x,y,z,dual):
    u,v=(adj,mat) if dual else (mat,adj)
    A=mul(mul(u(x),v(y)),u(z))
    return [[A[i][j]+A[j][i] for j in range(4)] for i in range(4)]


def contents(A):
    return [A[i][j] for i in range(4) for j in range(i,4)]


def bareiss(A):
    a=[list(row) for row in A]
    n=len(a)
    prev=1
    sign=1
    for i in range(n-1):
        if not a[i][i]:
            j=next((j for j in range(i+1,n) if a[j][i]),None)
            if j is None:
                return 0
            a[i],a[j]=a[j],a[i]
            sign=-sign
        x=a[i][i]
        for j in range(i+1,n):
            for k in range(i+1,n):
                d=a[j][k]*x-a[j][i]*a[i][k]
                assert d%prev==0
                a[j][k]=d//prev
        prev=x
    return sign*a[-1][-1]


def wedge(u,v):
    a=tuple(u[0]*v[i]-v[0]*u[i] for i in (1,2,3))
    b=tuple(u[j]*v[k]-v[j]*u[k] for j,k in ((2,3),(3,1),(1,2)))
    return a,b


def basic():
    for x,y,z,dual in product(W,W,W,(False,True)):
        A=contents(C(x,y,z,dual))
        assert [-v for v in A]==contents(C(y,x,z,dual))==contents(C(x,z,y,dual))
    M=[contents(C(*trip,False))+contents(C(*trip,True))
       for trip in combinations(W,3)]
    d=abs(bareiss(M))
    assert d!=0 and d&(d-1)==0
    print('Odd primes: 432 basis triples including both maps, absolute determinant',d)

    # Universal common line and three vectors, over a 16-variable polynomial ring.
    u,v,w,t=[[P({(4*i+j,):1}) for j in range(4)] for i in range(4)]
    det4=P()
    for s in permutations(range(4)):
        x,y,z,r=s
        inv=sum(int(i>j) for i,j in combinations(s,2))
        det4+=(-1)**inv*u[x]*v[y]*w[z]*t[r]
    frame=[wedge(u,f) for f in (v,w,t)]
    for dual in (False,True):
        F=[x[::-1] if dual else x for x in frame]
        assert C(*F,dual)==[[2*det4*x*y for y in u] for x in u]
        assert not any(contents(C(*F,not dual)))
    print('Both common-line identities and both opposite-family zeros verified over Z[u,v,w,t]')


def scaled():
    # The bottom block of the opposite cubic is exactly the Gram matrix
    # in the graph chart. This verifies both divisibility and sharpness.
    M=[[P({(3*i+j,):1}) for j in range(3)] for i in range(3)]
    F,_=basis(M)
    A=C(*F,True)
    assert [r[1:] for r in A[1:]]==[[gram(x,y) for y in F] for x in F]
    count=0
    rng=Random(12119)
    for p,e in product((3,5,7,11,31),(1,2,3,5,8)):
        for _ in range(36):
            while True:
                A=[[rng.randrange(-15,16) for j in range(3)] for i in range(3)]
                if any((A[i][j]+A[j][i])%p for i in range(3) for j in range(3)):
                    break
            M=[[p**e*A[i][j]+rng.randrange(-15,16) for j in range(3)] for i in range(3)]
            M=[[p**e*A[i][j]+M[i][j]-M[j][i] for j in range(3)] for i in range(3)]
            F,_=basis(M)
            for dual in (False,True):
                f=[x[::-1] if dual else x for x in F]
                d=gcd(*contents(C(*f,not dual)))
                assert d%p**e==0 and d%p**(e+1)!=0
                assert gcd(*contents(C(*f,dual)))%p
                count+=1
    print('Exact block identity, scaled cubics with shears:',count)


def local_chart():
    # X Y = p^e. After substitution X=p^e/Y, distinct Laurent
    # powers are independent. Check sharpness at X^ceil(a/e).
    cases=0
    for p,e,a in product((3,5,11),range(1,10),range(1,33)):
        m=(a+e-1)//e
        assert all(p**(e*i)%p**a for i in range(m))
        assert p**(e*m)%p**a==0
        for i,j in product(range(13),repeat=2):
            b=min(i,j)
            shift=e*b
            r,s=i-b,j-b
            assert not r*s
            assert shift+e*r==e*i and s-r==j-i
            if shift==0 and e*i>=a:
                assert r>=m and s==0
        cases+=1
    print('Boundary exponents and first possible unit coefficient:',cases)


def fourier():
    # A, dual A, A. Compose the Poincare tensor with its divided cube,
    # integrate the middle four positions and compare with the diagonal.
    p={ (1<<i)|(1<<(4+i)):1 for i in range(4)}
    q={ (1<<(4+i))|(1<<(8+i)):1 for i in range(4)}
    q3=multiply(multiply(q,q),q)
    assert len(q3)==4 and set(abs(u) for u in q3.values())=={6}
    z=multiply(p,{m:t//6 for m,t in q3.items()})
    tokens={m^240:u for m,u in z.items() if m&240==240}
    checks=[]
    for i in range(4):
        row=[]
        for j in range(4):
            # The complementary three-letter word needs the sign of
            # moving the omitted letter past the first i letters.
            top=multiply(tokens,{(15^(1<<i))|(1<<(8+j)):(-1)**i})
            row.append(top.get(15|(15<<8),0))
        checks.append(row)
    s=checks[0][0]
    assert abs(s)==1
    assert checks==[[s*int(i==j) for j in range(4)] for i in range(4)]
    print('Composed exterior kernel paired on opposite degrees:',checks)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Do not disable assertions')
    basic()
    scaled()
    local_chart()
    fourier()
