"""Use the same tree with changed residue data, primes and roots.

The tree in Section 9.1 is encoded by binary prefixes. Each prefix
chooses two different next digits, independently of the other prefixes.
The construction works in every base in the list. Then take each mark
as a new root, comparing all distances and all maximizing triples.
"""
from itertools import combinations
from random import Random
from coordinates import actual, tree
from lattice import standard, vp
from trees import eight, triple_score

SLOPES = (27,5,86,13,662,48,120,40)
DEPTHS = (5,4,10,4,10,8,7,6)


def realize(p, rng):
    digits = {}
    T = []
    for a,r in zip(SLOPES, DEPTHS):
        u = 0
        for j in range(r):
            key = j,a % (1 << j)
            if key not in digits:
                digits[key] = rng.sample(range(p),2)
            u += p**j * digits[key][a>>j & 1]
        T.append(u)
    return T


def reroot(T, p, k):
    # The inverse basis of mark k, up to an overall scalar.
    b = p**DEPTHS[k]
    def move(t,r):
        x, y = t-T[k], p**r
        g = p**min(vp(x,p), DEPTHS[k], r)
        return ((b//g,x//g),(0,y//g))
    return [move(t,r) for t,r in zip(T, DEPTHS)]


def distances(r,d):
    return [[x+y-2*d[i][j] for j,y in enumerate(r)] for i,x in enumerate(r)]


def test():
    ref = tree(2,[standard(t,2**r) for t,r in zip(SLOPES, DEPTHS)])
    metric = distances(*ref)
    rng = Random(292007)
    count = pins = roots = direct = 0
    for p in (2,3,5,7,11,17):
        for iteration in range(4):
            T = realize(p,rng)
            L = [standard(t,p**r) for t,r in zip(T, DEPTHS)]
            assert tree(p,L) == ref
            assert sum(actual(p,L)) == eight(*ref) == 59
            count += 1
            for k in range(8):
                L2 = reroot(T,p,k)
                r,d = tree(p,L2)
                assert r[k] == 0 and distances(r,d) == metric
                roots += 1
                score = {P:triple_score(r,d,P) for P in combinations(range(8),3)}
                for P,x in score.items():
                    if x == max(score.values()):
                        assert eight(r,d,P) == 59
                        pins += 1
                if iteration == 0:
                    assert sum(actual(p,L2)) == 59
                    direct += 1
    print('Realizations',count,'across six primes, rooted trees',roots,
          'maximizing triples',pins,'rerooted tensor reductions',direct)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    test()
