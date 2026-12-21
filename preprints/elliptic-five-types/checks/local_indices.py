"""Independent integral tests for Note X. Python 3.10+, standard library.

The computations use only pair brackets and saturated subspaces of four slots.
No Veronese determinant, optimal leading word, degeneration or geometric
lifting is used to compute the elementary divisors. Sparse coordinates
record the secondary letters in the indicated bases. The gcd steps are
over the integers. Every row operation preserves the localized lattice
at p, except when saturation is explicitly requested in the two/four-slot
routines or to recover the full rational span.
"""
from collections import Counter
from functools import cache
from itertools import combinations, product
from math import gcd
from random import Random

INF = 10**8


def valuation(z, p):
    if not z:
        return INF
    if p == 2:
        return (z & -z).bit_length() - 1
    d = 0
    while z % p == 0:
        z //= p
        d += 1
    return d


def primitive(v, p, saturate):
    if not v:
        return {}
    g = gcd(*v.values())
    if not saturate:
        g //= p**valuation(g, p)
    return {k: t // g for k, t in v.items() if t} if g != 1 else v


def smith(rows, p, saturate=False):
    # Pick a least-valued pivot in the whole remaining matrix. Its row
    # divided by the pivot has integral coefficients at p. Clearing the
    # pivot row by column operations would not change the remaining rows
    # once they vanish in the pivot column. Store rows in original axes.
    active = [primitive(v, p, saturate) for v in rows if v]
    exps, basis = [], []
    while active:
        best, b, j = INF, 0, -1
        for i, row in enumerate(active):
            for k, val in row.items():
                h = valuation(val, p)
                if h < best:
                    best, b, j = h, i, k
                    if not best:
                        break
            if not best:
                break
        assert best < INF and (not saturate or best == 0)
        pivot = active.pop(b)
        basis.append(pivot)
        exps.append(best)
        rest = []
        for row in active:
            if j not in row:
                rest.append(row)
                continue
            x, y = pivot[j], row[j]
            z = gcd(x, y)
            x, y = x // z, y // z
            assert x % p
            v = {k: t*x for k, t in row.items()}
            for k, t in pivot.items():
                r = v.get(k, 0) - t*y
                if r:
                    v[k] = r
                else:
                    v.pop(k, None)
            if v:
                rest.append(primitive(v, p, saturate))
        active = rest
    assert exps == sorted(exps)
    return tuple(exps), basis


def times(u, v):
    w = {}
    for i, a in u.items():
        for j, b in v.items():
            w[i+j] = w.get(i+j, 0) + a*b
    return {k: t for k, t in w.items() if t}


@cache
def dimension(n):
    a = [1]
    for t in n:
        b = [0] * (len(a) + t)
        for i, u in enumerate(a):
            for j in range(t+1):
                b[i+j] += u
        a = b
    m = sum(n) // 2
    return a[m] - (a[m-1] if m else 0)


def profile(n):
    m = sum(n)//2
    for d in range(max(0, m-max(n)+1)):
        lo = sum(max(0, d-i) for i in n[1:])
        hi = min(d, n[0])
        for c in range(lo, hi+1):
            yield max(0, 2*d-c-m+n[0])


def exponent(p, t, r):
    # Type 0 is the root. The last four types must be distinct.
    def common(i, j):
        return min(r[i], r[j], valuation(t[i]-t[j], p))
    h = min(common(i, j) for i, j in combinations(range(1, 5), 2))
    g = min(r[i] - common(i, j) - common(i, k)
            for i in range(1, 5) for j, k in combinations(range(1, 5), 2)
            if i != j and i != k)
    return max(0, min(h, g))


class Local:
    def __init__(self, p, t, r, stride):
        self.p, self.t, self.r = p, t, r
        self.letters = [stride**i for i in range(len(t))]
        self.pair = {}
        for i, j in combinations(range(len(t)), 2):
            u = {self.letters[i]: -p**r[i], self.letters[j]: p**r[j]}
            if t[j] != t[i]:
                u[0] = t[j]-t[i]
            self.pair[i, j] = primitive(u, p, True)
        self.saved = {}

    def block(self, indices):
        if indices in self.saved:
            return self.saved[indices]
        if len(indices) == 2:
            return [self.pair[indices]]
        i, j, k, l = indices
        # Two products generate the rational plane. Saturate it at p.
        rows = [times(self.pair[i, j], self.pair[k, l]),
                times(self.pair[i, k], self.pair[j, l])]
        ex, bas = smith(rows, self.p, True)
        assert ex == (0, 0)
        self.saved[indices] = bas
        return bas

    def labelled(self):
        indices = tuple(range(len(self.t)))

        @cache
        def compute(ii):
            if not ii:
                return (0,), [{0: 1}]
            rows = []
            for size in [2, 4]:
                for tail in combinations(ii[1:], size-1):
                    jj = (ii[0],) + tail
                    other = tuple(a for a in ii if a not in jj)
                    left = self.block(jj)
                    right = compute(other)[1]
                    rows.extend(times(u, v) for u in left for v in right)
            result = smith(rows, self.p)
            assert len(result[0]) == dimension((1,)*len(ii))
            return result
        return compute(indices)[0]

    def diagonal(self, weights):
        assert max(weights) < self.letters[1]
        memo = {}

        def compute(n):
            if not any(n):
                return (0,), [{0: 1}]
            if n in memo:
                return memo[n]
            rows = []
            h = n.index(max(n))
            # A repeated type within a quartet has image generated by pair
            # products. Here we verify this separately on the labelled basis.
            for size in [2, 4]:
                for jj in combinations([i for i, a in enumerate(n) if a], size):
                    if h not in jj:
                        continue
                    rest = tuple(a-int(i in jj) for i, a in enumerate(n))
                    for u, v in product(self.block(jj), compute(rest)[1]):
                        rows.append(times(u, v))
            result = smith(rows, self.p)
            assert len(result[0]) == dimension(n), (n, result[0])
            memo[n] = result
            return result
        return compute(weights)[0]


def check_six(p, t, r):
    e = exponent(p, t, r)
    z = Local(p, [0]+t, [0]+r, 2).labelled()
    assert z == (0, 0, 0, 0, e), (p, t, r, e, z)
    return e


def verify_all():
    fixed = []
    for k in range(3, 9):
        fixed.append(check_six(2, [0, 0, 4, 2, 6], [0]+[k]*4))
    print("2-adic example, common depths 3 through 8:", fixed)
    assert fixed == [0, 1, 1, 1, 1, 1]
    counts = Counter()
    gen = Random(20261221)
    for p in [2, 3, 5, 11]:
        for _ in range(360):
            h = gen.randrange(6)
            stem = gen.randrange(p**h)
            t = [0] + [stem + p**h*u for u in gen.sample(range(p**6), 4)]
            r = [0]
            for i in range(1, 5):
                d = sorted([valuation(t[i]-t[j], p)
                            for j in range(1, 5) if i != j])
                r.append(d[-1] + gen.randint(0, d[-2]+h+2))
            if len({(a % (p**b), b) for a, b in zip(t, r)}) < 5:
                continue
            counts[check_six(p, t, r)] += 1
    print("Random six-slot models by last Smith exponent:", sorted(counts.items()))
    for h in range(1, 6):
        for p in [2, 3, 5, 7]:
            t = [0, 0, p**(h+1), p**h, (1+p)*p**h]
            for g in range(h+3):
                r = [0] + [2*h+1+g]*4
                assert check_six(p, t, r) == min(h, g)
    print("Prescribed depths and exact exponents:", 120)
    for N in range(1, 257):
        R, factors = 1, []
        for p in range(2, N+1):
            if N % p == 0 and gcd(p, R) == 1:
                R *= p
                factors.append(p)
        q = N**3 * R
        t = [0, 0, N*R, N, N*(R+1)]
        value = 1
        for p in factors:
            value *= p**check_six(p, t, [0]+[valuation(q, p)]*4)
        assert value == N
    print("Composite-order examples: 1 through 256")
    count = 0
    sample = []
    for p, h, g in [(2, 2, 1), (2, 2, 2), (2, 1, 4),
                    (3, 3, 2), (5, 2, 3), (7, 2, 0)]:
        t = [0, 0, p**(h+1), p**h, (1+p)*p**h]
        r = [0]+[2*h+1+g]*4
        e = exponent(p, t, r)
        model = Local(p, t, r, 12)
        for n in [(2, 1, 1, 1, 1), (3, 1, 2, 1, 1), (4, 2, 2, 2, 2),
                  (3, 2, 1, 2, 2), (2, 3, 1, 1, 3), (2, 3, 3, 2, 2),
                  (5, 3, 2, 2, 2), (6, 3, 3, 3, 3), (4, 4, 1, 1, 2)]:
            target = tuple(sorted(e*s for s in profile(n)))
            found = model.diagonal(n)
            assert found == target, (p, h, g, n, found, target)
            if p == 2 and g == h:
                sample.append((n, found))
            count += 1
    print("Diagonal models:", count)
    print("Example elementary exponents at p=2, h=g=2:")
    for x, row in sample:
        print(x, dict(sorted(Counter(row).items())))


if __name__ == "__main__":
    verify_all()
