"""Test the image of the exponent formula, with the given ordering.

No enumeration of group isomorphism classes is needed. The short
unimodal lists are enumerated by all words and checked by thresholds.
Use direct lower-product Smith computations on small realizations.
"""
from itertools import product
from math import comb
from random import Random
from indices import exponents, independent


def has_peak(word):
    top = word.index(max(word))
    return (list(word[:top+1]) == sorted(word[:top+1])
            and list(word[top:]) == sorted(word[top:], reverse=True))


def by_threshold(word):
    for q in range(1, max(word)+1):
        s = [i for i, v in enumerate(word) if v >= q]
        if s[-1]-s[0]+1 != len(s):
            return False
    return True


def realize(first, word):
    assert first >= 0 and min(word) >= 0 and has_peak(word)
    r = word.index(max(word))
    M = max(1, word[r])
    h = 2*M
    x, y = first+h, first+h+1
    ordinary = ([first+M]*(len(word)+1)
                +[y+(v if i <= r else h-v) for i, v in enumerate(word)]
                +[y+h]*3)
    assert ordinary == sorted(ordinary)
    return h, x, y, ordinary


def ordered(h, x, y, r):
    m = len(r)//2+1
    return tuple(max(0, min(r[0], r[d]-(x-h), x-r[d],
                            r[d+m-2]-y, y+h-r[d+m-2])) for d in range(m-3))


def restore(first, word, p=None):
    k = len(word)
    args = realize(first, word)
    assert ordered(*args) == tuple(word)
    values = [first] if first else []
    for i, q in enumerate(word):
        if q:
            values.extend([q]*comb(k, i+1))
    target = tuple(sorted(values))
    assert exponents(*args) == target
    if p is not None:
        assert independent(p, *args) == target


def run():
    num = accepted = direct = 0
    for k in range(1, 9):
        for w in product(range(4), repeat=k):
            num += 1
            assert has_peak(w) == by_threshold(w)
            if has_peak(w):
                for first in (0, 1, 5):
                    restore(first, w)
                    accepted += 1
    rng = Random(122712)
    for i in range(30000):
        m = rng.randint(4, 24)
        h, x, y = sorted(rng.choices(range(28), k=3))
        r = sorted(rng.choices(range(50), k=2*m-2))
        w = ordered(h, x, y, r)
        assert has_peak(w) and by_threshold(w)
    for q in (0, 1, 2, 4):
        for first in (0, 1, 3):
            restore(first, (q,), 7)
            direct += 1
    print('Threshold words:', num, 'inverse cases:', accepted)
    print('Sorted depth samples: 30000, independent eight-label lists:', direct)


if __name__ == '__main__':
    run()
