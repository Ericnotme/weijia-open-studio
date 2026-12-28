"""Integer cross-checks in arbitrary affine charts, including negative slopes.

The symbolic script instead works at 0,1,infinity with a polynomial ring.
"""
from math import prod
from random import Random
from itertools import permutations
from factors import masks, TABLE, factors, permute
from lattice import arcs, standard
from coordinates import actual
from spectrum import spectrum, star, powers
from orders import tables, separate, bits



def determinant(A):
    """Bareiss elimination, in integers."""
    A = [list(row) for row in A]
    n = len(A)
    sign = prev = 1
    for j in range(n-1):
        k = next((i for i in range(j, n) if A[i][j]), None)
        if k is None:
            return 0
        if k != j:
            A[k], A[j] = A[j], A[k]
            sign *= -1
        for i in range(j+1, n):
            for l in range(j+1, n):
                q, r = divmod(A[i][l]*A[j][j]-A[i][j]*A[j][l], prev)
                assert not r
                A[i][l] = q
        prev = A[j][j]
    return sign*A[-1][-1]


def minor(t,C):
    def entry(i,j,S):
        if S>>i&1:
            return 0 if S>>j&1 else -1
        return 1 if S>>j&1 else t[j]-t[i]
    return determinant([[prod(entry(i,j,S) for i,j in row) for S in C]
                      for row in arcs(tuple(range(len(t))))])


def chart(t):
    seen = set()
    for row in TABLE:
        for pi in permutations(range(5)):
            pi = pi+(5,6,7)
            C = tuple(sorted(permute(S,pi) for S in masks(row)))
            if C in seen:
                continue
            seen.add(C)
            z = [t[i] for i in pi]
            v = row[1]*prod((z[j]-z[i])**h for i,j,h in factors(row))
            if 'G' in row[2]:
                A = lambda u: prod((u-z[i]) for i in [0,1,4])
                P = lambda u: prod((u-z[i]) for i in [5,6,7])
                u,w = z[2],z[3]
                g,r = divmod(A(u)*P(w)-P(u)*A(w),u-w)
                assert not r
                v *= g
            assert abs(minor(t,C)) == abs(v)
    assert len(seen) == 515


def regressions():
    # Naive discount A requires one paired block displaying the change.
    # Naive discount B applies to every alpha-only column.
    cases = [(1,7,9,[3,12,14,15,18,21],12,18,19),
             (3,4,16,[6,10,12,15,22,23],15,19,16)]
    for j,(h,x,y,a,z,good,bad) in enumerate(cases):
        r = [x,y]+a+[0]
        order = tuple(sorted(range(8),key=r.__getitem__))
        ordinary,attach,_ = tables(tuple(range(2,8)))
        hit = 1 << (a.index(z)+2)
        assert 1+hit in separate(order)
        assert not any(T==hit and r[i]<y+h and r[k]>x-h for T,i,k in attach)
        assert (hit in ordinary)==(j==0)
        assert x+z-h*(hit in ordinary)==good
        assert x+z-h*j==bad
        p = 17
        L = [standard(t,p**w) for t,w in zip([0,p**h]+list(range(1,7)),r)]
        real = actual(p,L)
        assert real == spectrum(h,x,y,a)
        trial = list(real)
        trial.remove(good)
        trial.append(bad)
        assert sorted(trial)!=real
        print('Rejected discount', 'AB'[j], 'trial',bad,'correct',good,'list',real)


def run():
    regressions()
    g = Random(8304)
    for _ in range(3):
        chart(g.sample(range(-17,18),8))
    print('Affine chart minors',3*515)
    for n in range(4,13,2):
        N = 12 if n<=10 else 2
        for _ in range(N):
            t = g.sample(range(-14,15),n)
            order = g.sample(range(n),n)
            U = [bits(order[i] for i in S) for S in star(n)]
            v = prod((t[order[j]]-t[order[i]])**b for (i,j),b in powers(n).items())
            assert abs(minor(t,U))==abs(v)
        print('Star identity slots',n,'permuted orders',N,flush=True)


if __name__ == '__main__':
    run()

