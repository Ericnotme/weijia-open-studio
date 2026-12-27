"""Data for the Smith calculation in Section 8.4 of Note XII.

In a paired list Python slots are 0,1 (alpha,beta), then ordinary
1,...,n in slots 2,...,n+1. In a list without the pair the slots
are simply in increasing order of depth. All depths include L.
"""
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "checks"))
sys.path.insert(0, str(HERE.parent / "addendum"))
from lattice import vp
from marks import Example, candidates, predicted
from determinants import bits


class Family:
    def __init__(self, p, L, B, E, slopes, depths, cut=None):
        self.p, self.L, self.B, self.E = p, L, B, E
        self.t, self.r, self.s = list(slopes), list(depths), cut
        self.m = m = len(slopes) // 2
        self.I = I = tuple(range(2 * m))
        self.pair = cut is not None
        assert m >= 2 and len(set(slopes)) == len(slopes) == len(depths) == 2 * m
        assert E > 0 and B >= (2 * m + 1) * E and L >= (10 * m + 6) * B
        self.d = [[0 if i == j else vp(slopes[i] - slopes[j], p) for j in I] for i in I]
        self.omega = sum(
            self.d[i][j] for i, j in combinations(I, 2) if not self.pair or (i, j) != (0, 1)
        )
        assert E > self.omega
        self.order = I
        if self.pair:
            assert 0 <= cut <= len(I) - 2
            assert slopes[0] == 0 and self.d[0][1] == 4 * B
            assert self.r[:2] == [L + 4 * B, L + 6 * B]
            self.order = I[2 : cut + 2] + (0, 1) + I[cut + 2 :]
            g = [self.r[i] - L - (2 if i <= cut + 1 else 9) * B for i in I[2:]]
            assert g[0] >= E and g[-1] <= B - 3 * E
            assert all(y - x >= E for x, y in zip(g, g[1:]))
        a = [self.r[i] for i in self.order]
        assert L + 2 * B <= a[0] and a[-1] <= L + 10 * B
        assert all(y - x >= E for x, y in zip(a, a[1:]))
        self.top = bits(self.reds(I))

    def reds(self, J):
        order = self.order
        if self.pair and 0 in J and 1 in J:
            order = (0,) + self.I[2:] + (1,)
        return tuple(i for i in order if i in J)[: len(J) // 2 - 1]

    def restrict(self, J):
        assert 4 <= len(J) <= len(self.I) and len(J) % 2 == 0
        assert set(J) <= set(self.I) and len(set(J)) == len(J)
        cut = None
        if self.pair and 0 in J and 1 in J:
            J = sorted(J)
            cut = sum(2 <= i <= self.s + 1 for i in J)
        else:
            J = sorted(J, key=self.r.__getitem__)
        return Family(
            self.p, self.L, self.B, self.E, [self.t[i] for i in J], [self.r[i] for i in J], cut
        )

    def primary(self):
        m, d, r = self.m, self.d, self.r
        if not self.pair:
            return r[0] - max(
                d[0][b] + d[0][q] - d[b][q] for b, q in combinations(self.I[m - 1 :], 2)
            )
        if self.s >= m - 2:
            return self.L
        D = self.I[m:]
        if self.s > 0:
            return r[2] - d[0][2] - max(d[2][q] - d[0][q] for q in D)
        j = m - 1
        price = self.L + r[j] - r[1]
        price += sum(d[j][l] - d[0][l] for l in self.I[2:j])
        price += sum(d[0][l] - d[j][l] for l in D)
        return price - max(d[0][q] - d[j][q] for q in D)

    def secondaries(self):
        if not self.pair:
            return
        d = self.d
        for mask, X, Y in candidates(self.m, self.s):
            j = Y[len(Y) // 2 - 2]
            e = self.r[1] + 4 * self.B - self.r[j] - d[0][j]
            e += sum(d[j][l] - d[0][l] for l in Y if l > j)
            e += sum(d[0][l] - d[j][l] for l in Y if l < j)
            assert 0 < e < self.B
            yield e, mask, X, Y

    def exponents(self):
        out = [self.primary()] + [e for e, *_ in self.secondaries()]
        assert self.L <= out[0] < self.L + 11 * self.B
        assert len(out) == (predicted(self.m, self.s) if self.pair else 1)
        return tuple(sorted(out))


def original(m, p, c, s):
    a = Example(m, p, c, s)
    return Family(p, a.L, a.B, a.E, a.t, [a.L + x for x in a.r], s)


def varied(p, t, cut, c=1, step=1, alpha=1):
    """Give ordinary slopes explicitly, with variable gaps."""
    assert len(t) % 2 == 0 and c > 0 and step > 0 and alpha % p
    m = len(t) // 2 + 1
    E = c + sum(vp(a - b, p) for a, b in combinations(t, 2)) + 2 * sum(vp(a, p) for a in t)
    B = (step * len(t) + 3) * E
    L = (10 * m + 6) * B
    r = [L + 4 * B, L + 6 * B] + [
        L + (2 if i <= cut else 9) * B + i * step * E for i in range(1, len(t) + 1)
    ]
    return Family(p, L, B, E, [0, alpha * p ** (4 * B)] + list(t), r, cut)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    for s in range(11):
        print("p 2, m 6, c 1, s", s, original(6, 2, 1, s).exponents())
