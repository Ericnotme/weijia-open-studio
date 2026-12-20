"""Stress-test the exceptional binary case in Note III, Section 4.2.

Enumerate all nonzero squarefree quadratic functions without a constant
in dimensions three to five. Also check a genuinely nonlinear label
specialization in complete symmetric functions of weights through five.
"""
from collections import Counter
from itertools import combinations


def basis(xs):
    pivots={}
    independent=[]
    for x in xs:
        z=x
        while z:
            i=z.bit_length()-1
            if i in pivots:
                z^=pivots[i]
            else:
                pivots[i]=z
                independent.append(x)
                break
    return independent


def binary_forms(r):
    # A truth table is stored as an integer, with the low bit at the origin.
    vectors=range(1<<r)
    coords=[sum(1<<x for x in vectors if (x>>i)&1) for i in range(r)]
    functions=coords+[x&y for x,y in combinations(coords,2)]
    tables=[0]
    for col in functions:
        tables+=[q^col for q in tables]
    assert len(set(tables))==len(tables)
    counts=Counter()
    for q in tables[1:]:
        supp=[x for x in vectors if (q>>x)&1]
        assert len(supp)>=1<<(r-2) and 0 not in supp
        bs=basis(supp)
        k=len(bs)
        counts[k]+=1
        assert k in (r-1,r)
        if k==r-1:
            # Reconstruct the affine hyperplane in its own coordinates.
            weights={0:0}
            for v in bs:
                weights.update({x^v:w+1 for x,w in weights.items()})
            assert set(supp)=={x for x,w in weights.items() if w%2}
            assert all(weights[y]>=3 for y in supp if y not in bs)
            if r>=5:
                assert len(supp)>=k+2
        if k==r and r>=5:
            assert len(supp)>r
    return counts


def product(a,b,limit):
    # Polynomials over F2 are sets of monomials, stored by weight.
    c=[set() for _ in range(limit+1)]
    for i in range(limit+1):
        for j in range(limit+1-i):
            for u in a[i]:
                for v in b[j]:
                    c[i+j]^={tuple(sorted(u+v))}
    return c


def change_of_colors():
    H=[{()}]+[{(i,)} for i in range(1,6)]
    for e in (1,2,3):
        z=H
        for _ in range(e):
            z=product(z,z,5)
        k=2**e
        expected=[{()}]+[{(i//k,)*k} if i%k==0 else set() for i in range(1,6)]
        assert expected==z
    assert product(H,H,5)[1]==set()
    # Killing every generator of an even label after reduction would fail.
    assert product(H,H,5)[2]=={(1,1)}


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    vals={r:binary_forms(r) for r in range(3,6)}
    change_of_colors()
    print('Residues:',sum(sum(v.values()) for v in vals.values()),
          'nonzero binary quadratic functions. Support and color checks passed.')
