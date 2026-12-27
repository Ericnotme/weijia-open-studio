"""Parameters and predictions for Note XII. Integer masks start at bit 0.
The two special labels are 0,1. Ordinary labels 2,...,2m-1 have marks
1,...,2m-2, in increasing order of depth.
"""
from itertools import combinations
from math import comb
from lattice import vp, standard
from determinants import bits


def predicted(m, s):
    assert m >= 2 and 0 <= s <= 2*m-2
    return 1+sum(comb(m-3, j) for j in range(max(1, s-m+3), min(m-3, s)+1))


def local_order(m, s):
    return tuple(range(2, s+2))+(0, 1)+tuple(range(s+2, 2*m))


def basic(J, order):
    k = len(J)//2-1
    if not k:
        return 0
    if 0 in J and 1 in J:
        return 1 + bits(sorted(i for i in J if i >= 2)[:k-1])
    return bits(sorted(J, key=order.index)[:k])


def candidates(m, s, only_new=True):
    """Return all prescribed ordinary masks with a distinguished split.
    When only_new=False also include those that are already lower products.
    """
    K = tuple(range(2, 2*m))
    for d in range(m-3):
        if s > d+m-2 or (only_new and d >= s):
            continue
        b = m-4-d
        for tau in combinations(K[d+1:d+m-2], b):
            mask = 3+bits(K[:d]+tau)
            X = K[:d+1]+tuple(i for i in K[d+1:d+m-2] if i not in tau)
            Y = tuple(i for i in K if i not in X)
            assert len(X) == 2*d+2 and len(Y) == 2*b+4
            yield mask, X, Y


def splits(I):
    for j in range(2, len(I), 2):
        for Z in combinations(I[1:], j-1):
            A = I[:1]+Z
            yield A, tuple(i for i in I if i not in A)


class Example:
    def __init__(self, m, p, a, s=None):
        if s is None:
            s = m-2
        assert m >= 2 and 0 <= s <= 2*m-2 and a >= 1
        self.m, self.p, self.a, self.s = m, p, a, s
        self.I = I = tuple(range(2*m))
        self.S, self.R = I[2:s+2], I[s+2:]
        self.order = local_order(m, s)
        t = [0, 0]+list(range(1, 2*m-1))
        self.omega = sum(vp(t[j]-t[i], p) for i, j in combinations(I, 2) if j > 1)
        self.E = E = a+self.omega
        self.B = B = (2*m+1)*E
        t[1] = p**(4*B)
        self.t = t
        self.r = [4*B, 6*B]+[(2 if i in self.S else 9)*B+(i-1)*E for i in I[2:]]
        self.L = (10*m+6)*B
        assert sum(vp(t[j]-t[i], p) for i, j in combinations(I, 2) if j > 1) == self.omega
        assert max(self.r) < 10*B
        self.bases = [standard(x, 1) for x in t]
        self.depths = {0: 0}
        self.by_mask = {z: (X, Y) for z, X, Y in candidates(m, s)}
        self.top = basic(self.I, self.order)
        self.indices = tuple(self.by_mask)+(self.top,)
        assert len(set(self.indices)) == predicted(m, s)

    def depth(self, mask):
        if mask not in self.depths:
            j = mask & -mask
            self.depths[mask] = self.r[j.bit_length()-1]+self.depth(mask-j)
        return self.depths[mask]

    def splits(self):
        return splits(self.I)
