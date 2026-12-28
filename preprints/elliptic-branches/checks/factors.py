"""The ten eight-label determinant types, as products of differences.

Masks are written in binary with bit i corresponding to label i.
A forward pair ij denotes t_j - t_i. The residual G, if present, is
defined by the binomial in the manuscript.
"""
from itertools import combinations, permutations
from functools import cache

BASE = (0, 1, 2, 4, 8, 16)
FIRST = (3, 5, 6, 7, 9, 10)
TRIPLE = (3, 5, 6, 7, 9, 17, 24, 25)
PINS = '56^5 57^5 67^5'
TABLE = [
    (FIRST+(17, 18), 0, ''),
    (FIRST+(12, 17), -1, '01 02 12^2 13 23 34 35 36 37 45^3 46^3 47^3'),
    (FIRST+(17, 20), 1, '01 02 12^2 13 24 34 35^2 36^2 37^2 45^2 46^2 47^2'),
    (FIRST+(17, 24), -1, '01 02 12^2 13 25 26 27 34^2 35 36 37 45^2 46^2 47^2'),
    (FIRST+(12, 24), 1, '01^2 02^2 12^2 34 35 36 37 45^3 46^3 47^3'),
    (FIRST+(20, 24), -1, '01^2 02 12 34 35 36 37 45^2 46^2 47^2 G'),
    (FIRST+(11, 17), 0, ''),
    (FIRST+(11, 12), 0, ''),
    (FIRST+(11, 20), 0, ''),
    (TRIPLE, 1, '12^3 15 16 17 25 26 27 34^3 35 36 37 45 46 47'),
]


def masks(row):
    return tuple(sorted(BASE+row[0]))


def factors(row):
    for word in (row[2]+' '+PINS).split():
        if word == 'G':
            continue
        yield int(word[0]), int(word[1]), int(word[3:]) if '^' in word else 1


def permute(S, pi):
    return sum(1 << pi[i] for i in range(len(pi)) if S >> i & 1)


def cover():
    """All possible down-sets on five vertices with 14 entries."""
    def subsets(k):
        return [sum(1 << i for i in S) for S in combinations(range(5), k)]
    possible = set()
    for k in (1, 2):
        for triples in combinations(subsets(3), k):
            for pairs in combinations(subsets(2), 8-k):
                if all(e in pairs for e in subsets(2) if any(e & s == e for s in triples)):
                    possible.add(tuple(sorted(pairs+triples)))
    covered = set()
    sizes = []
    for row in TABLE:
        orbit = {tuple(sorted(permute(S, pi) for S in row[0]))
                 for pi in permutations(range(5))}
        assert covered.isdisjoint(orbit)
        covered.update(orbit)
        sizes.append(len(orbit))
    assert possible == covered
    return sizes

