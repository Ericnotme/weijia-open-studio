"""Smith tests for the large common shifts. See the paper for the
single column division. The code verifies both the projected lattice
and the index after division. It never inserts a proposed exponent in
the row reduction. Python 3.10+, standard library only.
"""
from itertools import combinations
from random import Random
import sys
from families import original, varied
from branches import Filtered
from certificate import parts
from lattice import vp, cat


def fastsmith(rows, p, prec):
    q = p**prec
    mask = q - 1
    mod = (lambda x: x & mask) if p == 2 else (lambda x: x % q)
    pivots = {}
    rest = []
    count = 0
    powers = []

    def project(A):
        # Only new pivots may clear later residuals, so process
        # all pivots in their original order.
        for t, V in pivots.items():
            c = A.pop(t, 0)
            if c:
                for s, x in V.items():
                    a = mod(A.get(s, 0) - c * x)
                    if a:
                        A[s] = a
                    else:
                        A.pop(s, None)
            if not A:
                break

    e = 0
    while True:
        small = prec
        for row in rows:
            if e == 0:
                count += 1
            A = {i: z for i, v in row.items() if (z := mod(v))}
            project(A)
            if not A:
                continue
            key = next((s for s, V in A.items() if V % p), None)
            if key is None:
                val = min(vp(x, p) for x in A.values())
                small = min(small, val)
                rest.append(A)
                continue
            inv = pow(A.pop(key), -1, q)
            pivots[key] = {s: mod(x * inv) for s, x in A.items()}
            powers.append(e)
        if not rest:
            break
        assert small < prec and small >= 1
        w = p**small
        e += small
        prec -= small
        q //= w
        mask = q - 1
        rows = [{i: r // w for i, r in A.items()} for A in rest]
        rest = []
    return tuple(powers), count


class Matrix(Filtered):
    def __init__(self, ex, precision):
        super().__init__(ex, precision)
        self.K = ex.top
        self.Ksup = tuple(i for i in ex.I if (1 << i) & self.K)
        self.history = {}
        assert precision < ex.L

    def extended(self, J):
        # Calculate the exponent and unit of the actual basic
        # determinant on the intersection with the top coordinate.
        if J not in self.history:
            S = tuple(t for t in J if t in self.Ksup)
            k = len(S)
            self.history[J] = None
            if k in (len(J) // 2 - 1, len(J) // 2):
                A = tuple(i for i in J if i not in S)
                d, f = self.delta(S)
                e, g = self.delta(A)
                val = d + e + sum(self.ex.r[i] for i in S) - self.raw(J)[0]
                sign = (-1) ** (k + sum(J.index(i) for i in S))
                self.history[J] = (val, sign * f * g)
        return self.history[J]

    def candidates(self, J):
        if self.ex.pair:
            yield from super().candidates(J)
        else:
            yield self.raw(J)[1]

    def compute(self):
        p = self.p
        Q = self.Q
        ordtab = {}
        I = self.ex.I

        def single(x):
            z = [s for s, y in x.items() if y % p]
            assert len(z) == 1
            return z[0]

        for r in range(2, len(I) + 1, 2):
            for J in combinations(I, r):
                g = {}
                for x in self.candidates(J):
                    x = {i: z for i, y in x.items() if (z := y % Q)}
                    s = single(x)
                    g.setdefault(s, x)
                for A, B in parts(J):
                    for u, x in ordtab[A].items():
                        for v, y in ordtab[B].items():
                            if u + v in g:
                                continue
                            z = {
                                i + j: c
                                for i, h in x.items()
                                for j, l in y.items()
                                if (c := h * l % Q)
                            }
                            g[u + v] = z
                assert len(g) == cat(r // 2), (r, J, len(g), cat(r // 2))
                ordtab[J] = g
        selected = set(ordtab[I])
        assert self.K in selected
        self.bases = len(ordtab) - 1

        def generate(compressed):
            for A, B in parts(I):
                a = self.extended(A)
                b = self.extended(B)
                val = 0
                if a and b:
                    loss = a[0] + b[0] - self.ex.L
                    assert loss >= 0
                    if loss < self.precision and compressed:
                        val = a[1] * b[1] * p**loss % Q
                for u, x in ordtab[A].items():
                    for v, y in ordtab[B].items():
                        z = {
                            i + j: h * l
                            for i, h in x.items()
                            for j, l in y.items()
                            if i + j in selected
                        }
                        assert z.get(self.K, 0) % Q == 0
                        if (
                            val
                            and u.bit_count() == len(A) // 2 - 1
                            and v.bit_count() == len(B) // 2 - 1
                        ):
                            z[self.K] = val
                        yield z

        # Threshold below the shift. First the undivided products,
        # whose top column is zero to this precision. Then restore the
        # same column with its common factor removed. If both tests
        # reach their prescribed ranks, all necessary pivots were found.
        a, n = fastsmith(generate(False), p, self.precision)
        b, n2 = fastsmith(generate(True), p, self.precision)
        assert n == n2 and len(a) + 1 == len(b) == cat(self.ex.m)
        top = self.ex.L + sum(b) - sum(a)
        assert top >= self.precision
        return tuple(x for x in a if x) + (top,), n


def calculate(ex):
    z = Matrix(ex, (4 if ex.pair else 11) * ex.B)
    vals, n = z.compute()
    assert vals == ex.exponents(), (ex.t[2:], ex.p, ex.m, ex.s, vals, ex.exponents())
    return n, vals


def show(ex):
    n, vals = calculate(ex)
    print(
        "m",
        ex.m,
        "p",
        ex.p,
        "s",
        ex.s,
        "E",
        ex.E,
        "B",
        ex.B,
        "shift",
        ex.L,
        "products",
        n,
        "positive",
        vals,
        flush=True,
    )


def run():
    count = rows = 0
    for p in [2, 3, 5, 7]:
        for m in (2, 3, 4):
            for s in range(2 * m - 1):
                ex = original(m, p, 1, s)
                n, vals = calculate(ex)
                count += 1
                rows += n
    print("Original examples", count, "products", rows, flush=True)
    count = rows = 0
    rng = Random(20261227)
    for p in (2, 3, 5, 7):
        for trial in range(8):
            t = rng.sample([j for j in range(-24, 25) if j], 6)
            if trial == 0:
                t = [1, 2, 3 * p**2, 4 * p**2, 5 * p**2, 6 * p**2]
            ex = varied(
                p, t, trial % 7, c=1 + trial % 2, step=1 + trial % 3, alpha=1 + p * trial
            )
            for J in (ex.I, ex.I[1:-1], ex.I[2:], ex.I[2:6], ex.I[:6]):
                a = ex.restrict(J)
                n, vals = calculate(a)
                count += 1
                rows += n
    print("Varied slopes and restrictions", count, "products", rows, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    if len(sys.argv) == 1:
        run()
    elif sys.argv[1:] == ["--cuts"]:
        for s in range(11):
            show(original(6, 2, 1, s))
    elif sys.argv[1:] == ["--other-primes"]:
        for p in [3, 5, 13]:
            for s in [0, 1, 4, 5]:
                show(original(6, p, 1, s))
    elif len(sys.argv) == 5:
        show(original(*map(int, sys.argv[1:])))
    else:
        raise SystemExit("Usage: python3 -B matrices.py [--cuts|--other-primes|m p c s]")
