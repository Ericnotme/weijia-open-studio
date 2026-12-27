"""Check the upper bounds in Note XII.

Evaluate both cofactor orientations and the extra interpolation at
independent integer input columns. Check the normalized costs separately.
Enumerate all maximal minors in small tests of geometric normalization.
"""
from fractions import Fraction
from math import comb, prod
from random import Random
from lattice import det, standard, vp
from determinants import determinant, balance, verify_minors, columns, transversal
from coupled import joined


def lagrange(target, nodes, values):
    return sum(values[i]*prod(Fraction(target-w, v-w) for w in nodes if w != v)
               for i, v in enumerate(nodes))


def sample(m, d, p, rng, repetition):
    # Labels 0 and 1 are the pair. The ordinary labels start at 2.
    k, n = m-3, 2*m
    i, j = d+2, d+m
    middle = list(range(i+1, j))
    P = tuple(sorted(rng.sample(middle, k-1-d)))
    X = tuple(range(2, i+1))+tuple(q for q in middle if q not in P)
    Y = P+tuple(range(j, n))
    f, g = len(X)//2, len(Y)//2
    assert (f, g) == (d+1, k-d+1)
    h = rng.randrange(2, 9)
    x = h+rng.randrange(7)
    y = x+rng.randrange(7)
    u, v = x-h, y+h
    shallow = rng.randint(d+1, j-2)
    r = [x, y]+sorted(rng.choices(range(u+1, x), k=shallow)
                      +rng.choices(range(y+1, v), k=n-2-shallow))
    if d and repetition % 3 == 0:
        r[2] = rng.choice(range(r[2]+1))
    a, b = r[i], r[j]
    assert u < a < x and y < b < v
    t = [0, p**h]+[q+p*rng.randint(-4, 4) for q in rng.sample(range(1, p), n-2)]
    w = [(rng.randint(-40, 40), rng.randint(-40, 40)) for _ in range(n)]

    def D(J):
        return determinant(tuple(t[q]**s*c for s in range(len(J)//2) for c in w[q])
                           for q in J)

    def price(J):
        both = 0 in J and 1 in J
        rr = sorted((u if q == 0 else v) if both and q < 2 else r[q] for q in J)
        return h*int(both)+sum(rr[:len(J)//2-1])

    def F(A, B, alpha=0, beta=1):
        def b(J):
            return prod(t[q]-t[alpha] for q in J)
        pair = (alpha, beta)
        z = b(B)*D(A+pair)*D(B)-b(A)*D(A)*D(B+pair)
        val, rem = divmod(z, t[beta]-t[alpha])
        assert not rem
        return val

    def paired(A, B, alpha, beta):
        assert len(A) <= len(B)
        value = 0
        for s, q in enumerate(B):
            right = B[:s]+B[s+1:]+(beta,)
            left = A+(alpha, q)
            c = prod(t[l]-t[alpha] for l in B if l != q)
            assert vp(c, p) == 0
            assert price(left)+price(right) >= weight+a+y-b
            value -= (-1)**s*c*D(left)*D(right)
        assert value == F(A, B, alpha, beta)
        return value

    T = tuple(range(2, i))+P+(j,)
    weight = sum(r[q] for q in T)
    C = weight+min(a, x+y-b)
    assert price(X+(0, 1))+price(Y) == price(X)+price(Y+(0, 1)) == weight+x
    assert C+h-weight-x == min(a-u, v-b)
    assert C-weight-a-y+b == min(x-a, b-y)
    target = F(X, Y)
    if f <= g:
        assert paired(X, Y, 0, 1) == target
    else:
        rev = paired(Y, X, 1, 0)
        def shift(J):
            delta = prod(t[q]-t[1] for q in J)-prod(t[q] for q in J)
            assert not delta % t[1]
            return delta // t[1]
        assert target+rev == (shift(X)*D(X)*D(Y+(0, 1))
                              -shift(Y)*D(X+(0, 1))*D(Y))

    if not d:
        assert a-u <= r[2]
        return 0
    saved = t[2]
    nodes, values = [], []
    for l in X[d:]:
        X0 = tuple(q for q in X if q not in (2, l))
        t[2] = t[l]
        val = F(X, Y)
        sign = (-1)**(X.index(l)-1)
        unit = sign*prod(t[q]-t[l] for q in X0)
        assert vp(unit, p) == 0
        small = F(X0, Y)
        delta = t[l]*prod(t[q] for q in Y)*D(X0+(0, 1))*D(Y)
        assert val == unit*det(w[2], w[l])*(t[l]**2*small-delta)
        assert price(X0+(0, 1))+price(Y) >= C-r[2]
        assert weight-r[2]+min(r[X0[d-1]], x, x+y-b) >= C-r[2]
        nodes.append(t[l])
        values.append(val)
    assert len(nodes) == f+1
    assert lagrange(saved, nodes, values) == target
    return len(nodes)


def balancing(rng):
    total = changed = 0
    for m in (3, 4):
        n = 2*m
        for p in (2, 3, 5, 11):
            for it in range(4):
                slopes = [0, p**(it+1)]+rng.sample(range(1, 2*n), n-2)
                if slopes[1] in slopes[2:]:
                    slopes[slopes.index(slopes[1], 2)] = 2*n+1
                bases = [standard(t, p**rng.randrange(1, 8)) for t in slopes]
                A = tuple(range(2, 4))
                B = tuple(range(4, n))
                aux = joined(A, B, [x[0] for x in bases])
                pairs = columns(aux, bases)
                row = transversal(pairs)
                assert row
                weights = balance(aux, bases, p, row)
                gap = verify_minors(aux, bases, weights, p, row)
                changed += int(gap > 0)
                total += comb(2*n, n)
    assert changed
    print('All maximal minors:', total, 'cases requiring rescaling:', changed)


def run():
    rng = Random(712273)
    count = reverse = cap = nodes = 0
    for m in range(4, 10):
        for d in range(m-3):
            for it in range(9):
                q = sample(m, d, 19, rng, it)
                nodes += q
                cap += int(q > 0)
                reverse += int(2*d > m-3)
                count += 1
    print('Signed cofactor tests:', count, 'with reversed labels:', reverse)
    print('Smallest-depth interpolation:', cap, 'polynomials,', nodes, 'nodes')
    balancing(rng)


if __name__ == '__main__':
    run()
