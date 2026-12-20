"""Compute the six-label identity of Note IV in the cohomology exterior algebra.

One computation multiplies individual one-forms. A second expands the
orthogonal tensors on all 6^6 basis words, using minors on just 15 words
to determine the matching coefficients. Python 3 standard library only.
"""
from collections import Counter
from itertools import combinations, permutations, product
from math import factorial, prod

M=((1,0,0,1,0,1),
   (0,1,0,1,1,0),
   (0,0,1,0,1,1))
PAIRS=tuple(combinations(range(4),2))
FIRST=tuple(range(6))
SWAP=(5,1,2,3,4,0)


def sign(seq):
    return (-1)**sum(x>y for i,x in enumerate(seq) for y in seq[i+1:])


def wedge_coefficients():
    # A one-form is encoded by 4*slot + color. Multiplication inserts it
    # into exterior order. Terms with more than two forms in a slot never
    # contribute to the required Kunneth component.
    terms={():1}
    for row in M:
        for color in range(4):
            new=Counter()
            for slot,coeff in enumerate(row):
                if not coeff:
                    continue
                label=4*slot+color
                for word,value in terms.items():
                    if label in word or sum(x//4==slot for x in word)>=2:
                        continue
                    bit=sum(x>label for x in word)
                    target=tuple(sorted(word+(label,)))
                    new[target]+=value*coeff*(-1)**bit
            terms={k:z for k,z in new.items() if z}
    answer=Counter()
    for word,z in terms.items():
        key=tuple(PAIRS.index((word[i]%4,word[i+1]%4)) for i in range(0,12,2))
        answer[key]+=z
    return answer


def by_minors(key):
    def minor(cols):
        return sum(sign(p)*prod(row[cols[i]] for i,row in zip(p,M))
                   for p in permutations(range(3)))
    subsets=[[i for i,k in enumerate(key) if c in PAIRS[k]] for c in range(4)]
    if any(len(s)!=3 for s in subsets):
        return 0
    return prod(minor(s) for s in subsets)*sign(
        [4*i+c for c,cols in enumerate(subsets) for i in cols])


def matchings(indices):
    if not indices:
        yield ()
        return
    for j in range(1,len(indices)):
        for rest in matchings(indices[1:j]+indices[j+1:]):
            yield ((indices[0],indices[j]),)+rest


def pairing(a,b):
    return sign(PAIRS[a]+PAIRS[b]) if a+b==5 else 0


def test():
    C=wedge_coefficients()
    assert C[FIRST]==-1 and C[SWAP]==0
    assert C[FIRST]==by_minors(FIRST) and C[SWAP]==by_minors(SWAP)
    # Inverse intersection form has three complementary pairs. On a
    # permutation word exactly one matching tensor survives.
    match=list(matchings(FIRST))
    assert len(match)==15
    coeff={}
    for m in match:
        key=[None]*6
        for c,(i,j) in enumerate(m):
            key[i],key[j]=c,5-c
        value=prod(pairing(key[i],key[j]) for i,j in m)
        coeff[m]=(2*by_minors(key)+sign(key))*value
    assert Counter(coeff.values())=={-1:7,1:6,3:2}
    alt=0
    for key in product(range(6),repeat=6):
        volume=sign(key) if len(set(key))==6 else 0
        rhs=-volume
        for m in match:
            if all(key[i]+key[j]==5 for i,j in m):
                rhs+=coeff[m]*prod(pairing(key[i],key[j]) for i,j in m)
        assert 2*C[key]==rhs,key
        assert by_minors(key)==C[key],key
        alt+=volume*C[key]
    assert 2*alt==-factorial(6)
    # The extra factor two in the quotient is necessary for primitivity.
    assert 4*abs(alt)==2*factorial(6) and 4*abs(alt)!=factorial(6)
    print(f'Kummer: {6**6} tensor coefficients, {factorial(6)} permutations, '
          f'{len(match)} matchings. Alternating sum {alt}. '
          'Volume coefficient -1/2 before descent. All passed.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    test()
