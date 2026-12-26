"""Expand the printed six-slot table directly from the TeX source.
Only the Python standard library is used. Coefficients are integers.
"""
from functools import cache
from itertools import combinations, permutations
from pathlib import Path
from lattices import arcs

I = tuple(range(6))
MATCH = tuple(arcs(I))
ZERO = (0,)*6
ONE = {ZERO: 1}
CLADES = {
    'S': ((0, 1), (2, 3), (4, 5)),
    'P': ((0, 1), (0, 1, 2), (4, 5)),
}


def digits(x):
    return tuple(map(int, x))


def variable(i):
    return tuple(int(j == i) for j in I)


def mul(a, b):
    out = {}
    for x, u in a.items():
        for y, v in b.items():
            z = tuple(i+j for i, j in zip(x, y))
            out[z] = out.get(z, 0)+u*v
    return {m: c for m, c in out.items() if c}


def scale(a, k):
    return {m: c*k for m, c in a.items()}


def polynomial(factors):
    f = ONE
    for i, j in factors:
        f = mul(f, {variable(j): 1, variable(i): -1})
    return f


@cache
def coefficient(row, subset):
    f = ONE
    for i, j in MATCH[row]:
        if i in subset and j in subset:
            return {}
        if i in subset:
            f = scale(f, -1)
        elif j not in subset:
            f = mul(f, polynomial([(i, j)]))
    return f


@cache
def determinant(rows, columns):
    assert len(rows) == len(columns)
    if not rows:
        return ONE
    out = {}
    for k, i in enumerate(rows):
        part = mul(coefficient(i, columns[-1]),
                   determinant(rows[:k]+rows[k+1:], columns[:-1]))
        for x, t in part.items():
            out[x] = out.get(x, 0)+(-1)**(k+len(rows)-1)*t
    return {m: c for m, c in out.items() if c}


def verify(rows, columns, factors):
    f = determinant(rows, columns)
    g = polynomial(factors)
    assert f and (f == g or f == scale(g, -1)), (rows, columns, factors)


def orbit(shape, U):
    clades = CLADES[shape]
    cuts = set(clades)
    cuts.update(tuple(i for i in I if i not in C) for C in clades)
    for order in permutations(I):
        if all(tuple(sorted(order[i] for i in C)) in cuts for C in clades):
            yield tuple(sorted(order[i] for i in U))


def table():
    source = Path(__file__).resolve().parents[1]/'papers'/'generators.tex'
    text = source.read_text(encoding='utf-8')
    rows = text.split(r'Shape & Columns & Rows & Factors & Lengths\\')[1]
    lines = [line for line in rows.split(r'\bottomrule')[0].splitlines()
             if line.startswith(('S&', 'P&'))]
    coverage = set()
    for line in lines:
        assert line.endswith('\\\\')
        shape, label, selected, terms, lengths = line[:-2].split('&')
        doubled = label.startswith('$')
        label = label.replace('$', '').replace('^{*}', '')
        U = digits(label)
        C = ((),)+tuple((i,) for i in U)+((U,) if doubled else ())
        A = digits(selected)
        assert len(set(U)) == len(U) and len(set(A)) == len(A)
        assert not doubled or len(U) == 2
        factors = tuple(digits(f) for f in terms.split('\\ '))
        verify(A, C, factors)
        for j, cut in enumerate(CLADES[shape]):
            def contained(t):
                return all(i in cut for i in t)
            e = sum(contained(t) for t in factors)
            e += sum(i in cut for Z in C for i in Z)
            e -= sum(contained(t) for a in A for t in MATCH[a])
            if len(cut) == 2:
                target = (3 if doubled else 1)*int(set(cut) <= set(U))
            else:
                target = int((doubled or len(U) == 3)
                             and (contained(U) or not set(U).intersection(cut)))
            assert e == int(lengths[j]) == target
        for X in orbit(shape, U):
            coverage.add((shape, doubled, X))
    expected = {(shape, b, X) for shape in CLADES
                for b in (True, False) for k in ((2,) if b else (1, 2, 3))
                for X in combinations(I, k)}
    assert coverage == expected
    print('Six-slot table:', len(lines), 'identities,',
          len(coverage), 'labelled cases by symmetry.')


def full():
    count = 0
    for F in combinations(I, 3):
        T = tuple(i for i in I if i not in F)
        for R in combinations(I, 2):
            C = ((),)+tuple((i,) for i in F)+(R,)
            factors = list(combinations(T, 2))+[R]
            factors.extend(combinations((i for i in I if i not in R), 2))
            verify(tuple(range(5)), C, factors)
            count += 1
    print('Full polynomial determinants:', count)


if __name__ == '__main__':
    table()
    full()
