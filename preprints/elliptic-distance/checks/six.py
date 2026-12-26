"""The two six-slot formulas. No ordering hypothesis. Standard library.
All distances are computed from actual integral input bases. The two
independent Smith tests work directly in the 64 tensor coordinates.
"""
from functools import cache
from itertools import combinations, product
from random import Random
from lattices import Model, det, vp, primitive, smith, standard, arcs

I = tuple(range(6))


def half(x):
    assert x % 2 == 0
    return x//2


def outside(S, J=I):
    return tuple(i for i in J if i not in S)


@cache
def pairs(J):
    if not J:
        return ((),)
    return tuple(((J[0], a),)+m for a in J[1:]
                 for m in pairs(outside((a, J[0]), J)))


def distances(bases, p):
    # Four pair brackets generate the bracket ideal. The volume correction
    # removes the dependence on the homotheties chosen for the two slots.
    depth = [vp(det(*B), p) for B in bases]
    return {(i, j): depth[i]+depth[j] - 2*min(
        vp(det(x, y), p) for x, y in product(bases[i], bases[j]))
        for i in range(len(bases)) for j in range(len(bases)) if i != j}


class Tree:
    def __init__(self, d):
        self.d = d
        self.val = {}
        self.top = {}
        self.blocks = {}

    def w(self, S):
        if S not in self.val:
            self.val[S] = sum(self.d[i, j] for i, j in combinations(S, 2))
        return self.val[S]

    def M(self, S):
        if S not in self.top:
            self.top[S] = max(self.w(R)+self.w(outside(R, S))
                              for R in combinations(S, len(S)//2-1))
        return self.top[S]

    def balanced(self, S, T):
        """Return the best value allowing one block, the one-block cost
        and the best cost for at least two balanced blocks."""
        if (S, T) not in self.blocks:
            F = outside(T, S)
            cost = self.M(S)-self.w(T)-self.w(F)
            best = float('inf')
            for k in range(1, len(T)):
                for X, Y in product(combinations(T, k), combinations(F, k)):
                    if T[0] not in X:
                        continue
                    part = tuple(sorted(X+Y))
                    a = self.balanced(part, X)[0]
                    b = self.balanced(outside(part, S), outside(X, T))[0]
                    best = min(best, a+b)
            self.blocks[S, T] = min(best, cost), cost, best
        return self.blocks[S, T]

    def gain(self, S, T):
        _, g, b = self.balanced(S, T)
        return half(b-g)

    def exponent(self):
        triples = list(combinations(I, 3))
        T = max(triples, key=self.w)
        e = self.gain(I, T)
        assert e >= 0
        for A in triples:
            assert self.gain(I, A) <= e
            if self.w(A) == self.w(T):
                assert self.gain(I, A) == e
        return e

    def lengths(self):
        # The distance between the two hulls of a split follows from
        # the four-point condition, taking the closest pair of paths.
        d = self.d
        def length(U):
            return max(0, half(min(
                max(d[i, k]+d[j, l], d[i, l]+d[j, k])-d[i, j]-d[k, l]
                for i, j in combinations(U, 2)
                for k, l in combinations(outside(U), 2))))
        L = [half(min(d[i, j]+d[i, k]-d[j, k]
                      for j, k in combinations(outside((i,)), 2))) for i in I]
        C = {U: length(U) for U in combinations(I, 2)}
        H = {U: length(U) for U in combinations(I, 3) if 0 in U}
        assert sum(v > 0 for v in H.values()) <= 1
        edges = dict(C)
        edges.update(H)
        # Independently reconstruct every distance from the split lengths.
        for i, j in combinations(I, 2):
            assert d[i, j] == L[i]+L[j]+sum(
                v for U, v in edges.items() if (i in U) != (j in U))
        return L, C, H

    def smith_divisors(self):
        L, C, H = self.lengths()
        def middle(U):
            return sum(v for S, v in H.items() if
                       all(i in S for i in U) or all(i not in S for i in U))
        d3 = min(L[i]+L[j]+C[i, j] for i, j in C)
        single = min(sum(L[i] for i in U)+sum(C[A] for A in combinations(U, 2))
                     +middle(U) for U in combinations(I, 3))
        double = min(2*L[i]+2*L[j]+3*C[i, j]+middle((i, j)) for i, j in C)
        d5 = half(5*sum(L)+6*sum(C.values())+7*sum(H.values())
                  -max(self.w(A) for A in combinations(I, 3))-self.M(I))
        D = (0, 0, min(L), d3, min(single, double), d5)
        return tuple(b-a for a, b in zip(D, D[1:]))


def check(bases, p):
    tree = Tree(distances(bases, p))
    m = Model(p, bases)
    D = [primitive(m.match(M), p) for M in pairs(I)]
    u = smith(D, p)[0]
    v = smith(m.lower(), p)[0]
    e = tree.exponent()
    assert u == tree.smith_divisors(), (p, bases, u, tree.smith_divisors())
    assert v == (0, 0, 0, 0, e), (p, bases, v, e)
    return u, e


def generate(rng, p, mode):
    def affine(a, b):
        return standard(a, p**b)
    if mode == 0:
        # Include the point at infinity and its residue disc.
        return [affine(rng.randrange(p**7), rng.randrange(9)) if rng.randrange(2)
                else ((p*rng.randrange(p**5), 1), (p**rng.randrange(8), 0))
                for _ in I]
    if mode == 1:
        pool = [affine(rng.randrange(p**5), rng.randrange(7)) for _ in range(4)]
        return [rng.choice(pool) for _ in I]
    # Trivalent trees with distinct leaves. At 2 the root can still have
    # three directions. Use an inverted chart for the third one.
    a, b, c = [rng.randrange(1, 5) for _ in range(3)]
    if mode == 2:
        t = [0, p**a, 1, 1+p**b, 0, p**c]
        r = [a, a, b, b, c, c]
        flipped = (4, 5)
    else:
        t = [0, p**(a+b), p**b, 0, 1, 1+p**c]
        r = [a+b, a+b, b, 0, c, c]
        flipped = (3,)
    ans = []
    for i, z in enumerate(t):
        q = p**(r[i]+rng.randrange(6))
        ans.append(((z, 1), (q, 0)) if i in flipped else standard(z, q))
    rng.shuffle(ans)
    return ans


def boundary():
    for p, s in product((3, 5, 7, 11), range(1, 6)):
        u = p**s
        t = (0, u, 2*u, 1, 1+u, 0)
        r = (3*s, 3*s, 3*s, 2*s, 2*s, 0)
        bases = [standard(z, p**h) for z, h in zip(t, r)]
        tree = Tree(distances(bases, p))
        assert tree.balanced(I, (0, 1, 3)) == (5*s, 5*s, 7*s)
        assert check(bases, p) == ((0, 0, s, 2*s, 2*s), s)
    # A noncrossing generating set must use an order adapted to the tree.
    # Here 0 and 2 are a cherry. Compare all fifteen with two orders.
    bases = [standard(t, 2**h) for t, h in zip((0, 2, 4, 1, 3, 0), (4, 3, 4, 2, 2, 0))]
    u, e = check(bases, 2)
    model = Model(2, bases)
    def selected(order):
        return smith([primitive(model.match(M), 2) for M in arcs(order)], 2)[0]
    assert u == (0, 0, 1, 2, 2) and e == 1
    assert selected((0, 2, 1, 5, 3, 4)) == u
    assert selected(I) == (0, 0, 1, 3, 3)
    # The balanced scalar test on the eight-label full determinant
    # does not give the order of the full quotient in this example.
    t = [0, 1, 2, 3, 4, 9, 634, 1259]
    r = [5, 4, 4, 6, 3, 0, 3, 3]
    bases = [standard(z, 5**h) for z, h in zip(t, r)]
    tree = Tree(distances(bases, 5))
    J = tuple(range(8))
    assert max(tree.gain(J, A) for A in combinations(J, 4)) == 0
    assert smith(Model(5, bases).lower(), 5)[0] == (0,)*13+(1,)


def run():
    rng = Random(2026122605)
    count = positive = 0
    for p, mode in product((2, 3, 5, 7, 11), range(4)):
        for _ in range(60):
            _, e = check(generate(rng, p, mode), p)
            count += 1
            positive += e > 0
    print("Six slots:", count, "comparisons of both Smith lists,",
          positive, "positive lower-product indices")
    boundary()
    print("Boundary checks: 20 family examples, one order regression and one octet passed.")


if __name__ == '__main__':
    run()
