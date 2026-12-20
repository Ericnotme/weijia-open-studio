"""The integral determinant index by integer row operations on actual tensors.

This checks Note III without using any of its congruence constructions.
All lattices in the experiment are abstract models. No period calculation
or construction of a cycle is involved. Python 3, standard library only.
"""
from collections import defaultdict
from itertools import permutations, product
from math import gcd, prod
from random import Random


def dot(x,y):
    n=len(x)//2
    return sum(x[i]*y[(i+n)%(2*n)] for i in range(2*n))


def graph(A, extra=0):
    # Ambient lattice U^(len(A)+extra), in two isotropic halves. The first
    # len(A) columns of each of the two bases exhibit a primitive summand.
    b=len(A)
    l=b+extra
    T,N=[],[]
    for i in range(b):
        e=tuple(int(i==j) for j in range(l))
        T.append(e+tuple(A[i])+(0,)*extra)
        N.append(e+tuple(-A[j][i] for j in range(b))+(0,)*extra)
    for i in range(b,l):
        for j in (i,i+l):
            T.append(tuple(int(k==j) for k in range(2*l)))
    assert all(dot(t,v)==0 for t in T for v in N)
    return T,N


def det(A):
    if not A:
        return 1
    return sum((-1)**j * v * det([w[:j]+w[j+1:] for w in A[1:]])
               for j,v in enumerate(A[0]) if v)


def signed(r):
    for perm in permutations(range(r)):
        sign=(-1)**sum(perm[i]>perm[j] for i in range(r) for j in range(i+1,r))
        yield perm,sign


def tensors(T,N):
    r,l=len(T),len(T[0])//2
    # Generate the full partial-matching matrix, then its extra volume column.
    def sparse(x):
        return [(i,v) for i,v in enumerate(x) if v]
    def descend(slots):
        if not slots:
            yield {():1}
            return
        if N:
            for column in descend(slots-1):
                for n in N:
                    yield {(i,)+M:v*b for i,v in sparse(n) for M,b in column.items()}
        if slots>=2:
            for j in range(1,slots):
                for column in descend(slots-2):
                    yield {(i,)+M[:j-1]+((i+l)%(2*l),)+M[j-1:]:b
                           for M,b in column.items() for i in range(2*l)}
    rows=defaultdict(dict)
    count=0
    for column in descend(r):
        for key,b in column.items():
            rows[key][count]=b
        count+=1
    volume=defaultdict(int)
    for perm,sign in signed(r):
        for choices in product(*(sparse(T[i]) for i in perm)):
            volume[tuple(i for i,b in choices)]+=sign*prod(b for i,b in choices)
    assert gcd(*volume.values())==1
    for key,v in volume.items():
        if v:
            rows[key][count]=v
    return list(rows.values()),count


def echelon(rows,k):
    # Preserve the Z-span of all rows. Each collision of two leading
    # coordinates uses Euclidean division, swapping if the remainder is
    # nonzero. The last pivot generates the ideal of possible final entries
    # among integral rows with every earlier coordinate zero.
    basis={}
    for src in rows:
        row=src.copy()
        while row:
            col=min(row)
            if col not in basis:
                basis[col]=row if row[col]>0 else {j:-v for j,v in row.items()}
                break
            old=basis[col]
            quotient,rem=divmod(row[col],old[col])
            if quotient:
                for j,v in old.items():
                    u=row.get(j,0)-quotient*v
                    if u:
                        row[j]=u
                    else:
                        row.pop(j,None)
            if rem:
                assert row[col]==rem
                basis[col],row=row,old
    assert set(basis)==set(range(k+1))
    index=basis[k][k]
    # A separate check solves the congruence D + J c = 0 mod index and
    # substitutes it into every original row. Unit pivots also verify
    # saturation of J in each example.
    assert all(basis[j][j]==1 for j in range(k))
    c={k:1}
    for i in range(k-1,-1,-1):
        c[i]=-sum(v*c[j] for j,v in basis[i].items() if j>i)%index
    assert all(sum(c[i]*v for i,v in row.items())%index==0 for row in rows)
    return index


def check(A,extra=0):
    T,N=graph(A,extra)
    G=[[dot(x,y) for x in T] for y in T]
    if not det(G):
        return None
    scale=gcd(*(x for row in G for x in row))
    norm=gcd(*(row[i] for i,row in enumerate(G)),2*scale)
    rows,k=tensors(T,N)
    actual=echelon(rows,k)
    assert actual==norm,(A,extra,actual,norm)
    return (len(T),scale,norm,actual,len(rows),k+1)


def main():
    cases=[]
    def add(A,extra=0):
        v=check(A,extra)
        if v:
            cases.append(v)
        return v
    # Equal scale, unequal indices. Both T forms have signature (2,1).
    a=add([[1,0,0],[0,1,0],[0,0,-1]])
    b=add([[0,2,0],[0,0,0],[0,0,2]])
    assert a[1]==b[1]==2 and a[3]==2 and b[3]==4
    for u in range(1,13):
        add([[u]])
        add([[u,0],[0,-u]])
        add([[0,u],[0,0]])
        add([[0,u,0],[0,0,0],[0,0,u]])
    for extra in range(1,4):
        add([],extra)
    add([[1]],2)
    add([[1,2],[0,-2]],1)
    add([[0,2,0,0],[0,0,0,0],[0,0,0,2],[0,0,0,0]])
    rng=Random(425737)
    for size,extra,count in [(2,0,40),(3,0,80),(1,1,10),(2,1,10)]:
        for _ in range(count):
            d=rng.choice([1,1,2,3,4,5,8,9,15])
            A=[[d*rng.randint(-3,3) for _ in range(size)] for _ in range(size)]
            add(A,extra)
    print(f'Determinants: {len(cases)} nonsingular models, '
          f'ranks {sorted(set(v[0] for v in cases))}, '
          f'{sum(v[4] for v in cases)} nonzero rows, '
          f'maximum width {max(v[5] for v in cases)}. '
          f'Observed indices {sorted(set(v[3] for v in cases))}. '
          'All passed including equal-scale controls.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    main()
