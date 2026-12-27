"""Counterchecks against three simplifications of the order bounds."""
from collections import Counter
from families import original, varied
from functionals import Audit
from matrices import calculate
from determinants import bits
from lattice import vp


def partial_values(audit, X, form):
    """Valuations on one product as successive terms of the form are added."""
    a = bits(X)
    b = audit.I ^ a
    c = audit.cost(a) + audit.cost(b)
    e, t, terms, v = form
    total = 0
    present = []
    for s, u in terms:
        total += u * audit.raw(a, s & a) * audit.raw(b, s & b)
        present.append(v + vp(total, audit.p) - c)
    assert present[-1] >= e
    return present


def run():
    ex = original(4, 2, 1, 1)
    n, got = calculate(ex)
    assert n == 280 and got == (100, 7359) and ex.r[2] == 7361
    print("Original eight slots at 2, first ordinary depth", ex.r[2], "positive", got)
    ex = varied(2, [1, 2, 8, 16, 24, 32], 1)
    n, got = calculate(ex)
    assert n == 280 and got == (337, 24684) and ex.r[2] == 24681
    a = Audit(ex, Counter())
    vals = partial_values(a, (2, 4), a.forms[0])
    assert vals == [24681, 24681, 24684]
    print("Varied eight slots at 2, positive", got, "primary partial valuations", vals)

    ex = original(7, 2, 1, 2)
    a = Audit(ex, Counter())
    # Ordinary indices 2,3,5 in slots 3,4,6. Omit ordinary label 1.
    f = next(form for form in a.forms if form[1] == bits((0, 1, 3, 4, 6)))
    e, t, terms, v = f
    assert e == 599
    assert [u for s, u in terms] == [8, 15, 40, -120]
    assert [a.depth(t) - a.depth(s) for s, u in terms] == [0, 67, 7169, 7303]
    X = (0, 1, 4, 6, 8, 9, 10, 11, 12, 13)
    vals = partial_values(a, X, f)
    assert vals[0] == 594 and vals[-1] == float("inf")
    print("Original fourteen slots at 2, secondary exponent", e, "partial valuations", vals)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    run()
