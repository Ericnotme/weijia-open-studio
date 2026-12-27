"""Verify the coupled determinant at the growth examples.

Calculations use the integer centres. Base depths are recorded separately
from integer coefficients and added to valuations. The uniform shift is
never exponentiated. Direct tests use minors with no Taylor expansion.
"""
from itertools import combinations
from math import prod
from lattice import vp, times
from marks import Example, basic, candidates
from determinants import bits, columns, transversal, determinant, difference
from coupled import joined


class Lines(Example):
    def __init__(self, *args):
        super().__init__(*args)
        self.lines = {}

    def delta(self, J):
        return prod(self.t[j]-self.t[i] for i, j in combinations(J, 2))

    def raw(self, J):
        """Use coordinates 1,t,t^2,... in the auxiliary space and
        place the two input coordinates consecutively in each copy."""
        if J not in self.lines:
            k, vals = len(J)//2, {}
            for w in (k-1, k):
                for S in combinations(J, w):
                    W = tuple(i for i in J if i not in S)
                    sign = (-1)**(sum(J.index(i) for i in S)+w)
                    vals[bits(S)] = sign*self.delta(S)*self.delta(W)
            self.lines[J] = vals
        return self.lines[J]

    def reduces(self, row, goal, degree):
        assert goal.bit_count() == degree and row[goal]
        val = self.depth(goal)+vp(row[goal], self.p)
        assert val <= (10*self.m+4)*self.B+self.omega
        for s, c in row.items():
            assert c and s.bit_count() >= degree
            if s == goal:
                continue
            w = self.depth(s)+(s.bit_count()-degree)*self.L
            assert w >= val+self.a or w+vp(c, self.p) >= val+self.a

    def normal(self, exhaustive):
        count = 0
        for k in range(1, self.m+1):
            if not exhaustive and k != self.m:
                continue
            for J in combinations(self.I, 2*k):
                self.reduces(self.raw(J), basic(J, self.order), k-1)
                count += 1
        return count

    def coupled(self, goal, X, Y, direct=False):
        if len(X) > len(Y):
            X, Y = Y, X
        h, l = len(X)//2, len(Y)//2
        m, t = self.m, self.t
        assert h+l+1 == m and X and Y
        def f(J):
            return prod(t[i]-t[0] for i in J)
        left = times(self.raw(X+(0, 1)), self.raw(Y))
        right = times(self.raw(X), self.raw(Y+(0, 1)))
        row = difference(left, f(Y), right, f(X))
        self.reduces(row, goal, m-2)
        # Direct construction with one shared auxiliary dimension.
        main = [b[0] for b in self.bases]
        U = joined(X, Y, main)
        pairs = columns(U, self.bases)
        factor = t[1]*(-1)**sum(i > j for i in X for j in Y)
        if direct:
            direct_row = transversal(pairs)
            assert row == {s: factor*z for s, z in direct_row.items()}
        else:
            for mask in set(self.indices) | {goal}:
                v = determinant(pairs[i][(mask >> i) & 1] for i in self.I)
                assert factor*v == row.get(mask, 0)
        return len(row)

    def loss(self):
        n = 0
        for A, B in self.splits():
            z = basic(A, self.order)+basic(B, self.order)
            assert z not in self.indices and z.bit_count() == self.m-2
            n += 1
        return n


def run():
    normal = full = selected = cuts = count = lines = coeffs = 0
    for m, p, a, s in [(4, 2, 1, 1), (4, 3, 3, 2), (5, 2, 2, 3),
                       (5, 11, 1, 4), (6, 13, 1, 4), (6, 3, 1, 3),
                       (7, 17, 3, 5), (8, 17, 1, 6)]:
        ex = Lines(m, p, a, s)
        normal += ex.normal(m <= 5)
        cuts += ex.loss()
        for j, (goal, X, Y) in enumerate(candidates(m, s, False)):
            direct = m <= 5 or (m == 6 and p == 13 and j in (0, 3, 6))
            coeffs += ex.coupled(goal, X, Y, direct)
            lines += 1
            if direct:
                full += 1 << (2*m)
            else:
                selected += len(set(ex.indices) | {goal})
        count += 1
        print('m =', m, 's =', s, 'p =', p, 'a =', a,
              'target rank', len(ex.indices), flush=True)
    print('Basic blocks:', normal, 'full-set two-block splits:', cuts, 'inputs:', count)
    print('Coupled determinants:', lines, 'nonzero coefficients:', coeffs)
    print('Direct minors:', full, 'in complete arrays and', selected, 'in selected columns')


if __name__ == '__main__':
    run()
