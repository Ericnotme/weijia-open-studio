"""All minors of the proposed threefold map, and its class modulo
lower products. Uses integer arithmetic only. Run with Python 3.10+.
"""
from itertools import combinations, product
from math import gcd
from local_indices import Local, smith, times


def primes(n):
    d, out = 2, []
    while d*d <= n:
        if n % d == 0:
            out.append(d)
            while n % d == 0:
                n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


def maximal(columns):
    """Compute determinants by successively including one more row."""
    assert len(columns) == 12 and {len(col) for col in columns} == {6}
    table = {(): 1}
    for j in range(6):
        larger = {}
        for s in combinations(range(12), j+1):
            z = 0
            for i, index in enumerate(s):
                c = columns[index][j]
                if c:
                    y = c*table[s[:i]+s[i+1:]]
                    z += -y if (i+j) % 2 else y
            larger[s] = z
        table = larger
    assert len(table) == 924
    return table


def tensor(u, w):
    return tuple(a*b for a in u for b in w)


def test(N, control=False):
    factors = primes(N)
    rad = 1
    for p in factors:
        rad *= p
    Q = N**3 * rad
    t = [0, 0, 0, N*rad, N, N*(1+rad)]
    scale = 1 if control else Q
    columns = [tensor(u, w)
               for u in [(1, 1, 1), (0, 0, 1)]
               for w in [(scale, 0), (0, scale)]]
    for slope in t[2:]:
        u = (1, slope, slope*slope)
        columns.extend(tensor(u, w) for w in [(1, slope), (0, Q)])
    minors = maximal(columns)
    deg = gcd(*minors.values())
    if control:
        return deg
    assert deg == Q**4, (N, deg, Q**4)
    assert abs(minors[0, 1, 2, 3, 4, 5]) == Q**5
    idx = product(*[(2*i, 2*i+1) for i in range(6)])
    Y = {sum(1 << (i//2) for i in s if i % 2): minors[s]//deg
         for s in idx if minors[s]}
    # Actual lattice bases have secondary column (0,Q) on external slots.
    for p in factors:
        k, w = 0, N
        while w % p == 0:
            w //= p
            k += 1
        assert gcd(p, minors[1, 2, 4, 6, 8, 10]//deg) == 1
        # Construct Local with the actual second coordinates, using its
        # saturation and block routine on the base-changed pair arrays.
        loc = Local(p, t, [0]*6, 2)
        for i, j in combinations(range(6), 2):
            pair = {1 << i: -(1 if i < 2 else Q), 1 << j: 1 if j < 2 else Q}
            if t[j] != t[i]:
                pair[0] = t[j]-t[i]
            g = gcd(*pair.values())
            loc.pair[i, j] = {a: b//g for a, b in pair.items()}
        rows = []
        for ij in combinations(range(6), 2):
            rest = tuple(i for i in range(6) if i not in ij)
            rows.extend(times(loc.pair[ij], z) for z in loc.block(rest))
        assert smith(rows, p)[0] == (0, 0, 0, 0, k)
        assert smith(rows + [Y], p)[0] == (0,)*5, (N, p)
    return len(factors)


if __name__ == "__main__":
    numbers = list(range(1, 257))+[2**20, 3**16, 2**10*3**6*5**3, 2*3*5*7*11*13*17]
    count = sum(test(n) for n in numbers)
    print("Orders:", len(numbers), "including 1 through 256")
    print("Maximal minors:", len(numbers)*924)
    print("Local comparisons before/after adjoining the image class:", count)
    plain = test(2, control=True)
    assert plain == 2
    print("N = 2, degree before scaling:", plain, "after scaling:", 16**4)
