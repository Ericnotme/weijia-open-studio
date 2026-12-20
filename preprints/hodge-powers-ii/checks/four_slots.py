"""Independent integral four-slot computation in rank three for Note VI.

The ambient rank-six lattice has inverse form [[0,I],[I,2H]] on
n1,n2,n3,v1,v2,v3. These are abstract models. The determinant columns
are reduced by a unit minor in the ordinary matching columns.
"""
from collections import defaultdict
from itertools import product,permutations,combinations
from math import gcd,prod
from three_forms import det,sign


def col_index(cols):
    """Index of the span in its saturation by elementary integer row steps."""
    rows=defaultdict(dict)
    for i,c in enumerate(cols):
        for key,x in c.items():
            if x:
                rows[key][i]=x
    piv={}
    for r in rows.values():
        while r:
            i=min(r)
            if i not in piv:
                piv[i]=r
                break
            q,v=divmod(r[i],piv[i][i])
            for j,c in piv[i].items():
                u=r.get(j,0)-q*c
                if u:
                    r[j]=u
                else:
                    r.pop(j,None)
            if v:
                piv[i],r=r,piv[i]
        if len(piv)==len(cols) and all(abs(z[i])==1 for i,z in piv.items()):
            return 1
    assert len(piv)==len(cols)
    return abs(prod(z[i] for i,z in piv.items()))


def check(H):
    e=range(3)
    g=gcd(*(x for row in H for x in row),*(H[i][i]//2 for i in e))
    G=[[2*x for x in row] for row in H]
    t=[[(i,1)]+[(3+j,x) for j,x in enumerate(G[i]) if x] for i in e]
    B=[(a,b,1) for i in e for a,b in ((i,i+3),(i+3,i))]
    B.extend((i+3,j+3,G[i][j]) for i in e for j in e if G[i][j])
    ds=defaultdict(int)
    for p in permutations(e):
        for abc in product(*(t[i] for i in p)):
            ds[tuple(k for k,x in abc)]+=sign(p)*prod(x for k,x in abc)
    # Build all matching columns and choose a pivot in each.
    pairs=[]
    for w in product(e,repeat=4):
        pairs.append((w,{w:1}))
    for i,j in combinations(range(4),2):
        for a,b in product(e,repeat=2):
            c=next(z for z in e if z not in (a,b))
            def label(x,y):
                w=[a,b]
                w.insert(i,x)
                w.insert(j,y)
                return tuple(w)
            pairs.append((label(3+c,c),{label(x,y):z for x,y,z in B}))
    for j in (1,2,3):
        def label(x,y,z,w):
            t=[x,z,w]
            t.insert(j,y)
            return tuple(t)
        pairs.append((label(3,0,4,1),{label(x,y,z,w):u*v
                                      for x,y,u in B for z,w,v in B}))
    assert len(pairs)==138
    for i,(key,col) in enumerate(pairs):
        assert col[key]==1 and all(key not in c for k,c in pairs[i+1:])
    def reduce(col,den):
        for key,base in pairs:
            u=col.get(key,0)
            if u:
                for w,x in base.items():
                    col[w]=col.get(w,0)-u*x
        assert all(col.get(key,0)==0 for key,c in pairs)
        assert all(x%den==0 for x in col.values())
        return {w:x//den for w,x in col.items() if x}
    def place(i,colour):
        return {w[:i]+(colour,)+w[i:]:x for w,x in ds.items()}
    base=[reduce(place(i,j),4*g) for i in range(4) for j in e]
    extra=[]
    for j in e:
        a=defaultdict(int)
        for i in range(4):
            for w,v in place(i,3+j).items():
                a[w]+=(-1)**(3-i)*v
        z=reduce(a,2)
        assert gcd(*z.values())==1
        extra.append(z)
    # The extra columns lie in the same rational space. To test saturation,
    # compute the index also after replacing the three last base columns.
    idx=col_index(base)
    assert idx==abs(det(H))//g**3
    # For each v_j use D wedge t_j=0. The three-by-three replacement matrix
    # for the final positions is, up to sign, (H/g)^{-1}.
    for j in e:
        for word in set().union(*base,*extra):
            assert sum(G[j][b]*extra[b].get(word,0) for b in e)==(
                -2*g*sum((-1)**(3-i)*base[3*i+j].get(word,0) for i in range(4)))
    assert col_index(base[:-3]+extra)==1
    return idx


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    forms=[[[0,1,0],[1,0,0],[0,0,-2*d]] for d in (1,2,3,5,16)]
    forms.extend([[[2,0,0],[0,2,0],[0,0,-2]],[[2,1,1],[1,0,2],[1,2,-4]],
                  [[0,2,0],[2,0,2],[0,2,2]],[[4,3,0],[3,-2,4],[0,4,2]]])
    vals=[check([[g*z for z in row] for row in H]) for H in forms if det(H)
          for g in (1,2,3,4,6,9,15,16,25,30,105)]
    print(f'Four slots: {len(vals)} models. Initial indices {sorted(set(vals))}. '
          'After replacing three columns every index is one.')

