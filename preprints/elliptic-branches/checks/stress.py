"""Tests against direct tensor calculations, with pinned random seeds.

Use 'python3 -B stress.py --extended' to include the larger cases.
No imports from older repositories are needed.
"""
from collections import Counter
from itertools import combinations
from random import Random
import sys
from coordinates import actual, modular, ray, rebase, tree
from lattice import vp, standard
from trees import eight, triple_score
from spectrum import spectrum, bound


def explicit():
    p = 2
    t = [27,5,86,13,662,48,120,40]
    L = [standard(z,2**r) for z,r in zip(t,[5,4,10,4,10,8,7,6])]
    r,d = tree(p,L)
    true = actual(p,L)
    assert true == [0,1,2,3,3,4,4,5,5,5,6,7,7,7]
    for P in ((0,2,5),(0,4,5)):
        val,groups = eight(r,d,P,audit=True)
        assert val == sum(true)
        g = {k:v[0] for k,v in groups.items()}
        assert g == dict(pure=60, different=61, single=59)
        print('p = 2, pins',P,'tied-product case needed:',g)
    p = 7
    a = [0,0,3,3,3,3]
    L = ray(p,2,2,2,a,Random(84))
    r,d = tree(p,L)
    true = actual(p,L)
    assert true == spectrum(2,2,2,a) and sum(true) == eight(r,d) == 15
    from itertools import permutations
    # For speed, evaluate each permutation separately with a fixed normalization.
    from trees import normalization
    from spectrum import powers, star
    g = normalization(d)
    c = [sum(j in S for S in star(8)) for j in range(8)]
    b = powers(8)
    best = min(sum(k*r[j] for k,j in zip(c,U))+b[tuple(sorted((U.index(0),U.index(1))))]*2-g
               for U in permutations(range(8)))
    assert best == 16
    print('All 40320 star orders, best bound',best,'true index valuation',sum(true))


def single(long):
    rng = Random(271238)
    for m,n in ([(2,120),(3,250),(4,420),(5,110),(6,12),(7,2)] if long
                else [(2,20),(3,20),(4,10),(5,2)]):
        for i in range(n):
            p = rng.choice([2,3,5,7,11,13,17,19]) if i%2 else 17
            x,y = sorted([rng.randrange(10) for _ in range(2)])
            h = rng.randint(0,x)
            k = min(p-int(not h),2*m-2)
            a = sorted([0]*(2*m-2-k)+[rng.randrange(12) for _ in range(k)])
            if m == 7:
                p,x,y,h,a = 13,4,4,3,[1]*6+[3]*4+[5]*2
                if i:
                    x,y,h,a = 7,17,6,[0]*3+[1,2,2,3,4,4,5,6,7]
            L = ray(p,h,x,y,a,rng)
            if m <= 4:
                L = rebase(L,rng)
            guess = spectrum(h,x,y,a)
            if m <= 4:
                real = actual(p,L,full=True)
            else:
                real = modular(p,L,(m-1)*max([x,y]+a)+1 if m < 7 else 21)
            assert guess == real, (p,h,x,y,a,guess,real)
            r,d = tree(p,L)
            assert sum(real) <= bound(r,d)
            if m == 4:
                assert sum(real) == eight(r,d)
        print('Single path, slots',2*m,'lists',n,flush=True)


def eight_slots(long):
    rng = Random(420817)
    types = Counter()
    pins = 0
    for i in range(900 if long else 25):
        p = rng.choice([2,2,3,5,7,11])
        t = rng.sample(range(p**9),8)
        r = [max(vp(u-v,p) for v in t if v!=u)+rng.randrange(6) for u in t]
        t = [z % (p**k) for z,k in zip(t,r)]
        if i%4 == 1:
            r = [rng.randrange(7) for _ in range(8)]
            t[5:] = t[:3]
        if i%4 == 2:
            t = [p**2*z+1 for z in t]
            r = [k+2 for k in r]
        if i%4 == 3:
            # Deeply separated prices. Repeated directions are not used.
            depths = [[vp(u-v,p) if u!=v else 0 for v in t] for u in t]
            step = 1+max(sum(abs(a-b) for a,b in zip(U,V)) for U in depths for V in depths)
            r = [step*(j+1) for j in range(8)]
            if len(set(t))!=8:
                t = rng.sample(range(p**9),8)
                r = [64*(j+1) for j in range(8)]
        L = [standard(z,p**a) for z,a in zip(t,r)]
        if i%4 != 3:
            L = rebase(L,rng)
        r,d = tree(p,L)
        real = actual(p,L)
        val,groups = eight(r,d,audit=True)
        upper = bound(r,d)
        assert sum(real) == val <= upper, (p,t,L,real,val,groups)
        if i%4 == 3:
            assert val == upper
        types[tuple(sorted(k for k,v in groups.items() if v[0]==val))] += 1
        if i%9 == 0:
            scores = {P:triple_score(r,d,P) for P in combinations(range(8),3)}
            for P,v in scores.items():
                if v==max(scores.values()):
                    assert val == eight(r,d,P)
                    pins += 1
    print('Arbitrary eight-slot lists',sum(types.values()),'extra pin tests',pins)
    for k,v in sorted(types.items()):
        print('Minimum attained by',k,'in',v,'tests')


if __name__ == '__main__':
    extra = '--extended' in sys.argv
    explicit()
    single(extra)
    eight_slots(extra)


