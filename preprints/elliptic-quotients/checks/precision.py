"""Twelve-slot check of the full prime-power list in an exact example.

Work in ambient coordinates. Start with saturated proper lattices from
integer matching tensors. Reduce their products modulo p^precision.
No index prediction, chosen coefficient functional or proposed generator
enters the pivot selection. Python 3.10+ with the standard library.
"""
from lattice import Model, cat
from indices import bases


def truncated(rows, p, precision):
    # At each stage, project away the unit rows, divide remaining
    # rows by p and retain the old pivots as projection instructions.
    # An early residual may predate a later pivot. It is projected
    # against all pivots at the next stage before it can contribute.
    powers, pivots, count = [], [], 0
    for e in range(precision):
        mod = p**(precision-e)
        residual = []
        for row in rows:
            if e == 0:
                count += 1
            A = {i: r for i, z in row.items() if (r := z % mod)}
            for t, V in pivots:
                if t not in A:
                    continue
                q = A[t]
                for s, v in V.items():
                    c = (A.get(s, 0)-q*v) % mod
                    if c:
                        A[s] = c
                    else:
                        A.pop(s, None)
                assert t not in A
                if not A:
                    break
            if not A:
                continue
            t = next((s for s, v in A.items() if v % p), None)
            if t is None:
                residual.append({s: v//p for s, v in A.items()})
            else:
                z = pow(A[t], -1, mod)
                pivots.append((t, {s: v*z % mod for s, v in A.items()}))
                powers.append(e)
        rows = residual
    return tuple(powers), count


def run():
    m, p = 6, 11
    cases = [(2, 3, 3, [2]*4+[4]*6, 2, (1,)*8),
             (6, 7, 8, [2, 4, 5, 10, 10, 11, 12, 13, 13, 14],
              3, (1,)*3+(2,)*5)]
    for h, x, y, a, precision, expected in cases:
        model = Model(p, bases(p, h, x, y, a))
        result, count = truncated(model.lower(), p, precision)
        assert len(result) == cat(m) and count == 28182
        nonzero = tuple(q for q in result if q)
        assert nonzero == expected
        print('Twelve slots at p =', p, 'precision', precision, 'lower products', count)
        print('Smith pivots:', len(result), 'units:', result.count(0),
              'positive exponents:', nonzero, flush=True)


if __name__ == '__main__':
    run()
