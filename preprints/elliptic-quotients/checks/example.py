"""The eight-label cancellation example. All detector coefficients
are fixed here by hand. Compute the lower lattice from scratch."""
from lattice import Model, times, standard, primitive, smith, vp
from determinants import bits, columns, transversal, veronese
from coupled import joined


def run():
    p = 7
    # Array indices 0,1 correspond to alpha,beta. Add one to the
    # paper's ordinary labels to obtain indices in this array.
    t = [0, p**6, 1, 2, 3, 4, 5, 6]
    r = [8, 9, 4, 12, 12, 13, 14, 15]
    bases = [standard(u, p**v) for u, v in zip(t, r)]
    I = tuple(range(8))

    def normalize(U):
        return primitive(transversal(columns(U, bases)), p)

    def Z(J):
        return normalize(veronese(J, bases))

    def evaluate(row):
        a = row.get(bits((0, 2, 3)), 0)+p**2*row.get(bits((2, 3)), 0)
        b = row.get(bits((2, 4)), 0)+8*row.get(bits((2, 3)), 0)
        return a % p**4, b % p**2

    pair = times(Z(I[:2]), Z(I[2:]))
    assert vp(pair[bits((0, 2, 3))], p) == 2
    assert pair[bits((2, 4))] % p
    assert pair[bits((2, 4))] == -8*pair[bits((2, 3))]
    assert evaluate(pair) == (0, 0)
    H = Z(I)
    G = normalize(joined((2, 3), (4, 5, 6, 7), [b[0] for b in bases]))
    assert evaluate(H)[0] % p and evaluate(H)[1] == 0
    assert evaluate(G)[1] % p
    lower = list(Model(p, bases).lower())
    assert all(evaluate(row) == (0, 0) for row in lower)
    actual, _ = smith(lower, p)
    assert actual == (0,)*12 + (2, 4)
    print('Worked example at 7:', len(lower), 'lower products, positive exponents (2, 4)')
    print('Both uncorrected tests fail on the literal pair. Both corrected tests pass.')


if __name__ == '__main__':
    run()
