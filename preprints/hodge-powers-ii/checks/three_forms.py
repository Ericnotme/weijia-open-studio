"""Exterior and matrix tests over Z[M_11,...,M_33] for Note VI.

In an oriented basis e_0,...,e_3 write a_i=e_0 e_i and b_i=e_j e_k
with (i,j,k) cyclic in (1,2,3). The frames N=a+M b and T=a-M^t b are
orthogonal. The independent expansion uses eight letters, four for each
of the two abelian-surface factors. Standard library only.
"""
from collections import defaultdict
from itertools import product, permutations
from math import gcd


class P(dict):
    """Sparse polynomial with monomials stored as sorted tuples."""
    @staticmethod
    def cast(n):
        return n if isinstance(n,P) else P({():n}) if n else P()

    def __add__(self,other):
        z=P(self)
        for m,c in self.cast(other).items():
            z[m]=z.get(m,0)+c
            if not z[m]:
                del z[m]
        return z

    __radd__=__add__

    def __neg__(self):
        return P((m,-c) for m,c in self.items())

    def __sub__(self,other):
        return self+(-other)

    def __rsub__(self,other):
        return -self+other

    def __mul__(self,other):
        b=self.cast(other)
        ans=defaultdict(int)
        for i,x in self.items():
            for j,y in b.items():
                ans[tuple(sorted(i+j))]+=x*y
        return P((m,c) for m,c in ans.items() if c)

    __rmul__=__mul__


def mul(a,b):
    t=list(zip(*b))
    return [[sum(u*v for u,v in zip(row,col)) for col in t] for row in a]


def form(a,b):
    A=[[0]*4 for _ in range(4)]
    for i in range(3):
        j,k=(i+1)%3,(i+2)%3
        A[0][i+1]=a[i]
        A[i+1][0]=-a[i]
        A[j+1][k+1]=b[i]
        A[k+1][j+1]=-b[i]
    return A


def adj(x):
    return form(x[1],x[0])


def mat(x):
    return form(*x)


def gram(x,y):
    a,b=x
    c,d=y
    return sum(u*v for u,v in zip(a,d))+sum(u*v for u,v in zip(b,c))


def det(A):
    (a,b,c),(d,e,f),(g,h,i)=A
    return a*(e*i-f*h)+b*(f*g-d*i)+c*(d*h-e*g)


def basis(m):
    E=[[int(i==j) for i in range(3)] for j in range(3)]
    N=list(zip(E,m))
    T=list(zip(E,[[-x for x in row] for row in zip(*m)]))
    assert all(not gram(x,y) for x in T for y in N)
    return N,T


def clifford(x,y,z,r,s,t):
    a=adj(x)
    for b in [mat(y),adj(t),mat(s),adj(r),mat(z)]:
        a=mul(a,b)
    return -sum(a[i][i] for i in range(4))


def sign(w):
    if len(set(w))<len(w):
        return 0
    return (-1)**sum(x>y for i,y in enumerate(w) for x in w[:i])


def wedge(a,b):
    z=defaultdict(P)
    for u,c in a.items():
        for v,d in b.items():
            s=sign(u+v)
            if s:
                z[tuple(sorted(u+v))]+=s*c*d
    return {k:v for k,v in z.items() if v}


def pull(alpha,linear):
    squares=mat(alpha)
    p=defaultdict(P)
    for i in range(4):
        for j in range(i+1,4):
            q=squares[i][j]
            if q:
                for word,w in wedge(linear[i],linear[j]).items():
                    p[word]+=q*w
    return {k:v for k,v in p.items() if v}


def direct(x,y,z,r,s,t):
    # On A x A take the exterior product of x(a), y(a+zeta),
    # z(a+phi zeta) and the class t(zeta) of the intersected divisor.
    phi=mul(adj(r),mat(s))
    a=[{(i,):1} for i in range(4)]
    b=[{(i+4,):1} for i in range(4)]
    c=[a[i]|b[i] for i in range(4)]
    d=[a[i]|{(4+j,):v for j,v in enumerate(row) if v} for i,row in enumerate(phi)]
    v=wedge(pull(x,a),pull(y,c))
    v=wedge(v,pull(z,d))
    v=wedge(v,pull(t,b))
    return v.get(tuple(range(8)),P())


def polynomial_check():
    M=[[P({(i*3+j,):1}) for j in range(3)] for i in range(3)]
    N,T=basis(M)
    disc=det([[gram(x,y) for y in T] for x in T])
    assert disc and all(len(k)==3 and d%2==0 for k,d in disc.items())
    traces=wedges=0
    triples=list(product(range(3),repeat=3))
    for t in triples:
        for n in triples:
            args=[T[i] for i in t]+[N[j] for j in n]
            expected=disc*(-sign(t)*sign(n))
            value=clifford(*args)
            assert 2*value==expected,(t,n)
            traces+=1
            if n==(0,1,2) or t==(0,1,2):
                assert direct(*args)==value
                wedges+=1
    return len(disc),traces,wedges


def scaled_models():
    # A shear is already removed. The graph coefficients are multiples of h.
    # Test the index-h sublattice, the rank-one obstruction on the other side,
    # and the order of the four-slot residue in several nonprimitive norms.
    count=0
    for h in (2,3,4,5,8,9,16,25,27,49):
        for diag in product((-1,0,1),repeat=3):
            M=[[h*diag[0],h,0],[0,h*diag[1],h],[0,0,h*diag[2]]]
            N,T=basis(M)
            H=[[gram(x,y) for y in T] for x in T]
            if det(H)==0:
                continue
            assert gcd(*(x for row in H for x in row),
                       *(H[i][i]//2 for i in range(3)))==h
            r,s,t=N
            phi=mul(adj(r),mat(s))
            assert all(row[j]%h==0 for row in phi for j in range(1,4))
            assert phi[3][0]%h==1
            assert all(x%h==0 for x in adj(t)[0])
            C=mul(phi,adj(t))
            assert all(x%h==0 for row in C for x in row)
            dual=mul(mul(mat(r),adj(s)),mat(t))
            assert gcd(dual[0][0],h)==1
            assert all(dual[i][j]%h==0 for i,j in product(range(4),repeat=2) if i+j)
            assert 2*clifford(*T,*N)==-det(H)
            count+=1
    return count


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    a,b,c=polynomial_check()
    print(f'Three forms: {a} terms in the discriminant, {b} trace identities '
          f'and {c} direct exterior expansions. {scaled_models()} scaled models. All passed.')

