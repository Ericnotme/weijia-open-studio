"""Independent enumeration of attainable words and character dimensions.
For each n the recursion only knows the list of permitted generators.
It makes no use of the interval feasibility proof. Python 3.10+.
"""
from functools import cache
from itertools import combinations, product
from math import comb, prod
from local_indices import dimension


def tuples(k, total):
    if k == 1:
        yield (total,)
    else:
        for i in range(total+1):
            for tail in tuples(k-1, total-i):
                yield (i,)+tail


def blocks(split, special):
    for ij in combinations(range(5), 2):
        yield tuple(int(i in ij) for i in range(5)), (0, 0)
    for j in range(5):
        yield tuple(int(i != j) for i in range(5)), ((1, 0) if j in split else (0, 1))
    if special:
        yield (2, 1, 1, 1, 1), special


def recurrence(split, special):
    terms = tuple(blocks(split, special))

    @cache
    def words(n):
        if not any(n):
            return {(0, 0)}
        out = set()
        for used, (x, y) in terms:
            if all(a >= b for a, b in zip(n, used)):
                residual = tuple(a-b for a, b in zip(n, used))
                out.update((x+i, y+j) for i, j in words(residual))
        return out
    return words


def formula(n, split, special):
    m = sum(n)//2
    for d in range(m-max(n)+1):
        lo = sum(max(0, d-a) for i, a in enumerate(n) if i in split)
        hi = d - sum(max(0, d-a) for i, a in enumerate(n) if i not in split)
        for c in range(lo, hi+1):
            s = max(0, 2*d-m+n[0]-c) if special else 0
            assert 2*s+c <= n[0] and s <= min(n[1:])
            assert 2*d+s <= m
            if special == (2, 0):
                yield c+2*s, d-c-s
            else:
                yield c, d-c


def ballot(n, i):
    return comb(n, i) - (comb(n, i-1) if i else 0)


def labelled_dimension(n):
    s = 0
    for k in product(*(range(a//2+1) for a in n)):
        remaining = tuple(a-2*b for a, b in zip(n, k))
        s += prod(ballot(a, b) for a, b in zip(n, k))*dimension(remaining)
    return s


if __name__ == "__main__":
    all_weights = [n for m in range(11) for n in tuples(5, 2*m)]
    total = 0
    for m in range(11):
        dim = sum(dimension(n) for n in tuples(5, 2*m))
        assert 144*dim == (m+1)*(m+2)**2*(m+3)**2*(m+4)
        total += dim
    print("Five-type weights of even sum 0 through 20:", len(all_weights))
    print("Sum of character dimensions:", total)
    for split, special in [((1, 2, 3), None), ((1, 2, 3, 4), (0, 1)),
                            ((1, 2, 3, 4), (2, 0))]:
        generated = recurrence(split, special)
        for n in all_weights:
            w = list(formula(n, split, special))
            assert len(w) == len(set(w)) == dimension(n), (split, special, n)
            assert set(w) == generated(n), (split, special, n)
        print("Checked all words for omissions", split, "and special word", special)
    count = 0
    for m in range(8):
        target = comb(2*m, m)//(m+1)
        for n in tuples(5, 2*m):
            assert labelled_dimension(n) == target
            count += 1
    print("Labelled dimensions through fourteen positions:", count)
