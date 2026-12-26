"""Direct checks of selectors, the exchange inequality and interpolation.
Integer data only. Independent of polynomial determinants.
"""
from functools import cache
from itertools import combinations, product
from math import comb
from random import Random

from lattices import cat, random_tree, vp, estimate, ordered


@cache
def parts(m):
    if not m:
        return ((),)
    return tuple((i,)+t for i in range(m) for t in parts(m-1-i))


@cache
def shuffles(z, o):
    return tuple(''.join('1' if i in a else '0' for i in range(z+o))
                 for a in combinations(range(z+o), o))


def decode(s):
    zeros = [i for i, bit in enumerate(s) if bit == '0']
    j = start = 0
    used, answer = set(), []
    while j < len(zeros):
        ones = [i for i in range(start, zeros[j]) if s[i] == '1']
        end = j + 2 + len(ones)
        block = ones + zeros[j:end]
        assert len(block) == 2*len(ones)+2
        assert not used.intersection(block)
        assert block == sorted(block)
        used.update(block)
        answer.append(len(ones))
        start = zeros[j]
        j = end
    assert used == set(range(len(s)))
    return tuple(answer)


def words(m):
    seen = set()
    for c in parts(m):
        pieces = [shuffles(1+i, j) for i, j in zip(c, c[1:]+(0,))]
        for item in product(*pieces):
            s = '1'*c[0]+''.join('0'+w for w in item)
            assert len(s) == 2*m and s not in seen
            assert c == decode(s)
            seen.add(s)
    assert len(seen) == cat(m)
    return len(seen)


class Tree:
    def __init__(self, r, d):
        self.d, self.r = d, r
        self.I = tuple(range(len(r)))
        self.A = self.I[:len(r)//2-1]
        self.B = self.I[len(self.A):]
        self._cache = {}

    def cost(self, L, S):
        return sum(self.r[i] for i in S) + sum(
            self.d[i, j] for i, j in combinations(L, 2)
            if (i in S) == (j in S))

    def least(self, L):
        if L not in self._cache:
            n = len(L)//2
            li = [(self.cost(L, S), sum(1 << i for i in S), S)
                  for S in combinations(L, n-1)]
            v, _, A = min(li)
            assert all(self.cost(L, S) >= v for S in combinations(L, n))
            self._cache[L] = v, A
        return self._cache[L]

    def distances(self, A):
        B = tuple(j for j in self.I if j not in A)
        h = min(self.d[j, k] for j, k in combinations(B, 2))
        return {i: self.r[i]+h-min(self.d[i, j] for j in B)
                -max(self.d[i, j] for j in B) for i in A}

    def weights(self, i, nodes):
        d, I = self.d, self.I
        cost, _ = self.least(I)
        return [sum(d[a, x] for x in I if x != a) - cost
                + self.least(tuple(t for t in I if t not in (i, a)))[0]
                + sum(d[i, x]-d[a, x] for x in nodes if x != a)
                for a in nodes]

    def test(self):
        d, A, B = self.d, self.A, self.B
        _, opt = self.least(self.I)
        assert opt == A
        h = min(d[j, k] for j, k in combinations(B, 2))
        ds = self.distances(A)
        for i in A:
            j = max(B, key=lambda x: d[i, x])
            k = next(k for k in B if j != k and d[j, k] == h)
            assert d[i, k] == min(d[i, x] for x in B)
            F = tuple(t for t in A if t != i)+(j, k)
            w = self.weights(i, F)
            assert min(w) == -ds[i] and w[-2:] == [-ds[i]]*2
            assert ds[i] >= 0
        # Test each balanced block, without choosing a path down the tree.
        checks = 0
        for size in range(1, len(A)+1):
            for U, V in product(combinations(A, size), combinations(B, size)):
                assert any(sum(d[i, j] for j in V)
                           -sum(d[i, j] for j in U if i != j)
                           <= max(d[i, j] for j in B) for i in U)
                checks += 1
        return len(A), checks


def run():
    print("Distinct selectors decoded up to 22 slots:", sum(words(m) for m in range(1, 12)))
    rng = Random(731225)
    slots = blocks = 0
    for m in range(2, 8):
        for j in range(64):
            p = rng.choice([2, 3, 5, 7, 13])
            t, r = random_tree(p, m, rng, j % 4)
            assert ordered(p, t, r)
            I = range(len(r))
            T = Tree(r, {(a, b): min(r[a], r[b], vp(t[a]-t[b], p))
                         for a, b in product(I, repeat=2) if a != b})
            assert min(T.distances(T.A).values()) == estimate(p, t, r)
            a, b = T.test()
            slots += a
            blocks += b
    print("Ordered local models: 384. Interpolations:", slots)
    print("Balanced subblocks checked:", blocks)


if __name__ == "__main__":
    run()
