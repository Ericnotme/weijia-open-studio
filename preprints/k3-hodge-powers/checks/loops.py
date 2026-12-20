"""Check the repeated-loop calculation of Note II by actual permutations.

There are no imports outside the Python standard library. The class of
permutations of cycle type (2u)^k is represented by a fixed element. For
each second permutation, test the graph defect and the two output cycles
separately on every connected orbit. Report (and test) lower terms as well.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import factorial, gcd


def permutations(n, defect):
    # Inserting the largest letter as a singleton keeps n - number of cycles.
    # Inserting it after any old letter increases the defect by one.
    if not n:
        if not defect:
            yield ()
        return
    if defect < n-1 or not defect:
        for a in permutations(n-1, defect):
            yield a + (n-1,)
    if defect:
        for a in permutations(n-1, defect-1):
            for i, val in enumerate(a):
                yield a[:i] + (n-1,) + a[i+1:] + (val,)


def cycle_sizes(p, orbit):
    unvisited = set(orbit)
    sizes = []
    while unvisited:
        i = unvisited.pop()
        length, i = 1, p[i]
        while i in unvisited:
            unvisited.remove(i)
            length, i = length+1, p[i]
        sizes.append(length)
    return sorted(sizes)


def contribution(u, k, rho):
    n = 2*u*k
    pi = tuple(i+1 if (i+1) % (2*u) else i+1-2*u
               for i in range(n))
    out = tuple(pi[rho[i]] for i in range(n))
    coeff, pairs = (-1)**k, []
    unvisited = set(range(n))
    while unvisited:
        todo = [unvisited.pop()]
        orbit = set(todo)
        while todo:
            i = todo.pop()
            for j in (pi[i], rho[i]):
                if j in unvisited:
                    todo.append(j)
                    orbit.add(j)
                    unvisited.remove(j)
        sizes = cycle_sizes(out, orbit)
        genus2 = 2+len(orbit)-len(cycle_sizes(pi,orbit))-len(cycle_sizes(rho,orbit))-len(sizes)
        assert genus2 >= 0 and genus2 % 2 == 0
        if genus2 or len(sizes) != 2:
            return None, 0
        # The negative trace in Lehn-Sorger contributes a minus sign per orbit.
        # The equal-index bilinear term is twice the quadratic symbol.
        coeff *= -2 if sizes[0] == sizes[1] else -1
        pairs.append(tuple(sizes))
    return tuple(sorted(pairs)), coeff


def symbol_expansion(monomial):
    # Expand a product of ghost pairs in monomial symmetric functions.
    # Each direction is independent. Appending p_j to m_lambda either creates
    # a new part or increases one existing part by j.
    parts = {}
    for i,j in monomial:
        g = gcd(i,j)
        parts.setdefault((i//g,j//g),[]).append(g)
    ans = {():1}
    for key, lengths in sorted(parts.items()):
        f = {():1}
        for j in lengths:
            nxt = Counter()
            for lam,c in f.items():
                add = tuple(sorted((*lam,j)))
                nxt[add] += c*add.count(j)
                for i in set(lam):
                    L = list(lam)
                    L.remove(i)
                    L.append(i+j)
                    nxt[tuple(sorted(L))] += c*L.count(i+j)
            f = nxt
        ans = {a+((key,L),):x*y for a,x in ans.items() for L,y in f.items()}
    return ans


def check(u,k):
    n = 2*u*k
    scale = (2*u)**k * factorial(k)
    terms = Counter()
    tested = 0
    for rho in permutations(n,k):
        tested += 1
        mono, coeff = contribution(u,k,rho)
        if coeff:
            terms[mono] += F(coeff,scale)
    # Independent count of permutations from unsigned Stirling numbers.
    st = [1]+[0]*k
    for i in range(n):
        for j in range(k,0,-1):
            st[j] += i*st[j-1]
    assert tested == st[k]
    target = Counter(tuple(sorted(seq)) for seq in product(
        [(i,2*u-i) for i in range(1,u+1)], repeat=k))
    top = {mon:c for mon,c in terms.items() if len(mon) == k}
    assert all(len(mon) <= k for mon in terms)
    assert top == {mon:F(c,factorial(k)) for mon,c in target.items()}
    assert top[((u,u),)*k] == F(1,factorial(k))
    # Omitting the factor 1/2 in the loop definition changes the leading term.
    assert top[((u,u),)*k] / 2**k != F(1,factorial(k))
    expansion = Counter()
    for mon,c in terms.items():
        for key,mult in symbol_expansion(mon).items():
            expansion[key] += c*mult
    assert all(c.denominator == 1 for c in expansion.values()), expansion
    return tested, len(terms)-len(top)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Run without -O to enable checks.")
    cases = [(u,k) for u in range(1,9) for k in range(1,6)
             if 2*u*k <= 10 or k == 1 or (u,k) in [(3,2),(2,3)]]
    total = lower = 0
    for u,k in cases:
        n, l = check(u,k)
        total += n
        lower += l
    print(f'Loops: {len(cases)} cases, {total} permutations, '
          f'{lower} distinct lower terms across cases. All passed.')
