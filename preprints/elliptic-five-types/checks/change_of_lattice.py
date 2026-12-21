"""Check the deformation lemma using actual input columns.
The initial-term and content formulas in the note are not used to evaluate a
bracket or a quartet. Doubling all depths inserts extra intermediate integral stages.
"""
from itertools import combinations, product
from functools import cache
from collections import Counter
from random import Random
from local_indices import valuation, times


def det(columns):
    if len(columns) == 2:
        (a, b), (c, d) = columns
        return a*d-b*c
    return sum((-1)**j * col[0] * det([c[1:] for i, c in enumerate(columns) if i != j])
               for j, col in enumerate(columns) if col[0])


def test(p, ts, rr):
    types = tuple(range(2, 6))
    def d(i, j):
        return valuation(ts[i]-ts[j], p)
    h = min(d(i, j) for i, j in combinations(types, 2))
    assert min(rr[i] for i in types) > 0
    assert all(d(i, j) <= min(rr[i], rr[j]) for i, j in combinations(types, 2))
    assert all((ts[0]-ts[i]) % p for i in types)
    L = {i: rr[i]-sum(d(i, j) for j in types if i != j) for i in types}
    y = min(types, key=L.get)
    q = next(i for i in types if i != y and d(i, y) == h)
    g = L[y]+h
    assert g >= 0
    e = min(h, g)

    def content(row):
        return min(valuation(z, p) for z in row.values())

    @cache
    def transform(ii, step):
        # Use original columns on the new input lattice, without changing
        # chart or renormalizing any main coefficient vector.
        states = []
        for i in ii:
            vectors = ((1, ts[y] if step and i < 2 else ts[i]),
                       (0, p**(step if i < 2 else rr[i]-2*step)))
            if len(ii) == 4:
                vectors = [tuple(a*b for a in (1, ts[i]) for b in x) for x in vectors]
            states.append(vectors)
        result = {}
        for mask in product((0, 1), repeat=len(ii)):
            row = [states[i][j] for i, j in enumerate(mask)]
            z = det(row)
            if z:
                result[sum(bit << i for i, bit in zip(ii, mask))] = z
        return result

    quad = lambda j: (0,) + tuple(i for i in types if i != j)
    pair = lambda j: (1, j)
    def B(j, step):
        return times(transform(quad(j), step), transform(pair(j), step))
    def F(step):
        u, v = B(q, step), B(y, step)
        a, b = B(q, 0)[1], B(y, 0)[1]
        return {i: u.get(i, 0)*b - v.get(i, 0)*a for i in u.keys() | v.keys()}

    f = F(0)
    base = content(B(q, 0))+content(B(y, 0))
    assert content(f) == base+e
    assert valuation(f[1 << y], p) == base+g
    assert valuation(f[3], p) == base+h
    assert not f.get(1, 0) and not f.get(2, 0)
    for j in types:
        assert valuation(B(j, 0)[1], p) == content(B(j, 0))
    for step in range(1, e):
        assert content(F(step)) == content(f)
        for j in types:
            assert content(transform(quad(j), step)) == content(transform(quad(j), 0))
            assert content(transform(pair(j), step)) == content(transform(pair(j), 0))+step
        assert content(transform(types, step)) == content(transform(types, 0))-2*step
        for i, j in combinations(types, 2):
            assert content(transform((i, j), step)) == content(transform((i, j), 0))
    return e, g, h


def random_trees():
    # Use arbitrary labelled paths including coincidences, then keep five
    # distinct vertices. The selection test uses only the distance matrix.
    rng, stats = Random(15485863), Counter()
    for _ in range(5000):
        paths = set()
        while len(paths) < 5:
            paths.add(tuple(rng.randrange(3) for _ in range(rng.randrange(10))))
        path = sorted(paths)
        labels = tuple(range(5))
        def shared(i, j):
            return next((q for q, (a, b) in enumerate(zip(path[i], path[j])) if a != b),
                        min(len(path[i]), len(path[j])))
        dist = [[len(path[i])+len(path[j])-2*shared(i, j) for j in labels]
                for i in labels]
        def score(S, i):
            return -sum(dist[u][v] for u, v in combinations(S, 2) if u != i and v != i)
        picks = [min(U, key=lambda j: (score(U, j), j)) for U in combinations(labels, 4)]
        counts = sorted(Counter(picks).values())
        assert counts in ([1, 4], [2, 3])
        stats[tuple(counts)] += 1
        for x in labels:
            I = tuple(j for j in labels if j != x)
            def common(i, j):
                return (dist[x][i]+dist[x][j]-dist[i][j])//2
            h = min(common(i, j) for i, j in combinations(I, 2))
            g = min(dist[x][i]-common(i, j)-common(i, k) for i in I
                    for j, k in combinations(I, 2) if i not in (j, k))
            if min(g, h) > 0:
                assert picks.count(x) == 4
    print("Selections among 5000 trees:", sorted(stats.items()))


if __name__ == "__main__":
    random_trees()
    stages = 0
    counts = Counter()
    for p in (2, 3, 5):
        for h in (0, 1, 2, 3):
            if h == 0 and p == 2:
                continue
            for g in (0, 1, 2, 3, 4):
                for u, v in ((1, 1), (1, 2), (3, 1)):
                    # Scale all depths by 2. This inserts further
                    # integral stages into the open interval of the lemma.
                    H, U, V = 2*h, 2*u, 2*v
                    t = [2 if p != 2 else 1]*2 + [0, p**(H+U), p**H, p**H+p**(H+V)]
                    r = [0, 0, 2*H+U+2*g, 2*H+U+2*g+2, 2*H+V+2*g, 2*H+V+2*g+4]
                    e, G, HH = test(p, t, r)
                    assert (e, G, HH) == (2*min(h, g), 2*g, 2*h)
                    counts[(G > HH)-(G < HH)] += 1
                    stages += max(e-1, 0)
    print("Comparisons g<h, g=h, g>h:", [counts[i] for i in (-1, 0, 1)])
    print("Strictly intermediate changes of lattice:", stages)
