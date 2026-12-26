"""Verify the short tables for the two octets in Rudd, Appendix A.
Independent direct comparison with all 280 lower products per case.
"""
from itertools import combinations
from lattices import Model, smith, vp, det
from partitions import Tree

I = tuple(range(8))
# Cells show non-pair blocks. Unused slots are paired in increasing order.
TABLE = (
    ("0 1 2 3 4 01 02 03 12 13 23 04",
     "0123 0135 2345 0357 4567 012345 023456 023457 0135/2467 134567 0357/1246 0123/4567",
     "0123 0125 0126 0137 4567 012345 012346 012347 012356 012357 012367 0123/4567"),
    ("0 1 2 4 6 01 02 04 14 24 06 16",
     "0123 1345 2345 0456 0467 012345 0145/2367 012456 0456/1237 234567 012467 0467/1235",
     "0123 0134 2345 0456 0467 012345 0145/2367 012456 013456 234567 012467 013467"),
)
DATA = (
    ((0, 1, 2), 2, (0, 1, 6, 7), 5, (3, 3, 3, 3), (3, 2, 3, 2), (1, 1, 1, 1)),
    ((0, 1, 2), 2, (0, 1, 6, 7), 6, (4, 4, 4, 4), (3, 2, 4, 2), (2, 2, 2, 2)),
    ((0, 1, 4), 4, (0, 1, 5, 7), 3, (3, 3, 1, 1), (1, 1, 3, 2), (1, 1, 1, 1)),
    ((0, 1, 4), 1, (0, 4, 3, 7), 3, (4, 1, 4, 1), (1, 1, 1, 1), (3, 2, 2, 2)),
)


def model(k, n):
    r = 2**n
    slopes = [0, 2, 4, 6, 1, 3] if k else list(I)
    bases = [((1, i), (0, r)) for i in slopes]
    if k:
        bases += [((j, 1), (-r, 0)) for j in (0, 2)]
    d = {(i, j): min(n, vp(det(bases[i][0], bases[j][0]), 2))
         for i in I for j in I if i != j}
    return bases, Tree([n]*8, d)


def printed_tables():
    from pathlib import Path
    text = (Path(__file__).resolve().parents[1]/'papers'/'generators.tex').read_text(encoding='utf-8')
    text = text.split(r'\label{octets}')[1].split(r'\label{image}')[0]
    def cells(s):
        body = s.split(r'\midrule')[1].split(r'\bottomrule')[0]
        return [[a.strip() for a in line[:-2].split('&')] for line in body.splitlines()
                if line.endswith(r'\\')]
    _, first, second = text.split(r'\begin{tabular}')
    expect = [list(row) for row in zip(*(entry.split() for group in TABLE for entry in group), strict=True)]
    assert cells(first) == expect
    def digits(z):
        return ''.join(map(str, z))
    rows = []
    for idx, (A, i, F, c, D, b, w) in enumerate(DATA):
        name, depth = 'PR'[idx//2], str(idx % 2+1)
        rows.append([r'\('+name+r'\)', depth, digits(A), str(c), str(i),
                     digits(F), digits(D), digits(b), digits(w), r'\(n-'+depth+r'\)'])
    assert cells(second) == rows


def run():
    printed_tables()
    count = 0
    for k in (0, 1):
        for n in range(10):
            bases, T = model(k, n)
            if n:
                table = TABLE[k]
                row = min(n, 2)
                A, i, nodes, c, sums, rest, w = DATA[2*k+row-1]
                assert T.least(I) == (c+3*n, A)
                assert len(set(table[0].split())) == 12
                for name, cell in zip(table[0].split(), table[row].split(), strict=True):
                    blocks = [tuple(map(int, g)) for g in cell.split('/')]
                    assert len({j for g in blocks for j in g}) == sum(map(len, blocks))
                    mask = sorted(x for g in blocks for x in T.least(g)[1])
                    assert mask == list(map(int, name))
                assert tuple(sum(T.d[a, b] for b in I if a != b) for a in nodes) == sums
                assert tuple(T.least(tuple(b for b in I if b not in (i, a)))[0]-2*n
                             for a in nodes) == rest
                assert [x+n for x in T.weights(i, nodes)] == list(w)
                assert min(T.distances(A).values()) == n-row
            raw = list(Model(2, bases).lower())
            assert len(raw) == 280
            assert smith(raw, 2)[0] == (0,)*13+(max(0, n-2),)
            count += 1
    print("Octet tables and", count, "full comparisons at depths 0 to 9: passed.")


if __name__ == "__main__":
    run()
