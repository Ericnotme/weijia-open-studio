"""Exact index in the additional slot of Note IV.

Use a hyperbolic ambient lattice with ordered basis n_1,...,n_r,v_1,...,v_r,
in which the Gram matrix and its inverse have the block forms
    [-G,I; I,0]  and  [0,I; I,G],  where G = 2H.
The transcendentals t_i=n_i+sum G_ij v_j span a primitive complement to N
for the pairing. H represents the form before scaling. These are tensor
models only. No Hodge realization of a test model is assumed.
"""
from collections import defaultdict
from itertools import product
from math import gcd, prod
from determinant import det, signed


def charts(G):
    """All nonzero coefficients of t and the inverse form B."""
    r=len(G)
    T=[[(i,1)]+[(r+j,x) for j,x in enumerate(row) if x]
       for i,row in enumerate(G)]
    B=[(i,r+i,1) for i in range(r)]+[(r+i,i,1) for i in range(r)]
    B.extend((r+i,r+j,u) for i,row in enumerate(G) for j,u in enumerate(row) if u)
    return T,B


def partial(slots):
    if not slots:
        yield (),()
        return
    i=slots[0]
    for pairs,free in partial(slots[1:]):
        yield pairs,(i,)+free
    for j in range(1,len(slots)):
        for pairs,free in partial(slots[1:j]+slots[j+1:]):
            yield ((i,slots[j]),)+pairs,free


def volume(T):
    ans=defaultdict(int)
    for perm,sgn in signed(len(T)):
        for term in product(*(T[i] for i in perm)):
            ans[tuple(a for a,c in term)]+=sgn*prod(c for a,c in term)
    return [(word,z) for word,z in ans.items() if z]


def remove_pairs(rows,B,r):
    # A pivot for a diagram with e edges assigns one v per pair.
    # The paired indices are distinct, used nowhere else. This kills every
    # other diagram with e or more edges. Lower levels have already gone.
    # Subtract actual tensor columns, with unimodular pivots. The residual
    # rows are integral coordinates in the quotient by every matching.
    k=r+1
    count=0
    pivots=set()
    for pairs,free in sorted(partial(tuple(range(k))),key=lambda pair:len(pair[0])):
        for vals in product(range(r),repeat=len(free)):
            count+=1
            word=[None]*k
            for j,u in zip(free,vals):
                word[j]=u
            colors=[i for i in range(r) if i not in vals]
            assert len(colors)>=len(pairs)
            for (a,b),i in zip(pairs,colors):
                word[a],word[b]=r+i,i
            key=tuple(word)
            assert key not in pivots
            pivots.add(key)
            pivot=rows.pop(key,{})
            if not pivot:
                continue
            for terms in product(B,repeat=len(pairs)):
                coeff=1
                for (a,b),(x,y,z) in zip(pairs,terms):
                    word[a],word[b]=x,y
                    coeff*=z
                target=tuple(word)
                if target==key:
                    assert coeff==1
                    continue
                assert target not in pivots
                row=rows[target]
                for j,x in pivot.items():
                    u=row.get(j,0)-coeff*x
                    if u:
                        row[j]=u
                    else:
                        row.pop(j,None)
    return count


def row_index(rows,k):
    # Gcd of full-size minors by Z-span preserving integer row reduction.
    basis={}
    for src in rows:
        x=src.copy()
        while x:
            j=min(x)
            if j not in basis:
                basis[j]=x if x[j]>0 else {i:-v for i,v in x.items()}
                break
            y=basis[j]
            q,h=divmod(x[j],y[j])
            for i,c in y.items():
                z=x.get(i,0)-q*c
                if z:
                    x[i]=z
                else:
                    x.pop(i,None)
            if h:
                assert x[j]==h
                basis[j],x=x,y
    assert set(basis)==set(range(k))
    return prod(basis[j][j] for j in range(k))


def check(H):
    r=len(H)
    assert H==list(map(list,zip(*H))) and all(row[i]%2==0 for i,row in enumerate(H))
    assert gcd(*[a for row in H for a in row],*[row[i]//2 for i,row in enumerate(H)])==1
    G=[[2*z for z in row] for row in H]
    T,B=charts(G)
    rows=defaultdict(dict)
    width=r*(r+1)
    for w,z in volume(T):
        for i in range(r+1):
            sign=(-1)**(r-i)
            for j in range(r):
                # First columns are separate placements of det(T) times n_j.
                rows[w[:i]+(j,)+w[i:]][i*r+j]=sign*z
                # Last columns are exterior tensors det(T) wedge v_j.
                row=rows[w[:i]+(r+j,)+w[i:]]
                row[width+j]=row.get(width+j,0)+sign*z
    count=remove_pairs(rows,B,r)
    vectors=[]
    residual=[[] for _ in range(r)]
    for row in rows.values():
        v={j:x//4 for j,x in row.items() if j<width and x}
        assert all(row[j]==4*x for j,x in v.items())
        if v:
            vectors.append(v)
        # Every twice-lifted exterior tensor is integral after division by 4.
        for j in range(r):
            u=row.get(width+j,0)
            if u:
                residual[j].append(u)
            assert u%2==0
            # det(T) wedge t_j = 0, checked after projection.
            assert sum(G[j][i]*row.get(width+i,0) for i in range(r))==(
                -sum(row.get(i*r+j,0) for i in range(r+1)))
    # Replacing 2v_j by v_j cannot give integral classes in these models.
    assert all(gcd(*v)%4==2 for v in residual)
    index=row_index(vectors,width)
    assert index==abs(det(H)),(H,index)
    return count,len(vectors),index


def main():
    def block(d):
        return [[0,1,0],[1,0,0],[0,0,2*d]]
    def extend(H,a=1):
        r=len(H)
        return [[0,a]+[0]*r,[a,0]+[0]*r]+[[0,0]+row for row in H]
    models=[block(d) for d in (1,2,3,6,9,16,25,60)]
    models += [[[2,0,0],[0,2,0],[0,0,-2]],
               [[2,1,1],[1,0,2],[1,2,-4]],
               [[0,2,0],[2,0,2],[0,2,2]]]
    models += [extend([[0,d],[d,0]]) for d in (1,2,3,4,6)]
    models += [extend(block(-d)) for d in (1,2,3,12)]
    results=[check(H) for H in models if det(H)]
    print(f'Extra slot: {len(results)} models of ranks 3 to 5. '
          f'{sum(s[0] for s in results)} matching pivots, '
          f'{sum(s[1] for s in results)} nonzero quotient rows. '
          f'Indices {sorted(set(s[2] for s in results))}. All passed.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    main()
