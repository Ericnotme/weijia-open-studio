"""Compute all graded groups for the two-prime example on twelve factors.

Use --emit to reconstruct profiles.json. Use --matrices for the much
longer comparison of every entry against direct product reductions.
"""
import json
import sys
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path

from families import original
from matrices import calculate

PAIRS = ((2, 2), (3, 3))
HERE = Path(__file__).resolve().parent


def local(m, s):
    # Formula for a product of 2M curves, evaluated on one 2m-element
    # support containing both special labels and s shallow labels.
    return 1 + sum(comb(m - 3, i) for i in range(1, m - 2) if i <= s < i + m - 2)


def profile(M, s):
    n = 2 * M - 2
    out = [comb(2 * M + 1, 2)]
    for m in range(2, M + 1):
        x = comb(2 * M, 2 * m)
        for a in range(max(0, 2 * m - 2 - (n - s)), min(s, 2 * m - 2) + 1):
            x += comb(s, a) * comb(n - s, 2 * m - 2 - a) * (local(m, a) - 1)
        out.append(x)
    return tuple(out)


def orders(spectra):
    """List invariant factors by prime valuation, omitting units.
    Combine each pair of lists by aligning the *largest* valuations.
    Use run lengths so even very large groups take little space.
    """
    width = max(map(len, spectra))
    columns = [[0] * (width - len(v)) + sorted(v) for v in spectra]
    hist = Counter(zip(*columns))
    return [[a, b, c] for (a, b), c in sorted(hist.items())]


def comparisons(verbose=False, direct=False):
    n = 0
    rows = 0
    cases = [original(6, p, 1, s) for p, s in PAIRS]
    data = dict(factors=["alpha", "beta"] + list(range(1, 11)), local=[], graded=[])
    spectra = [[[] for _ in range(5)] for _ in cases]
    for j, ex in enumerate(cases):
        entry = dict(prime=ex.p, cut=ex.s, depths=ex.r, second_slope_exponent=4 * ex.B)
        out = []
        for m in range(2, 7):
            record = []
            for J in combinations(ex.I, 2 * m):
                a = ex.restrict(J)
                if direct:
                    count, z = calculate(a)
                    rows += count
                else:
                    z = a.exponents()
                # Each mask refers to original positions, even if the
                # restricted lattice was sorted internally by depth.
                mask = sum(1 << i for i in J)
                n += 1
                record.append([mask, *z])
                spectra[j][m - 2].extend(z)
            assert len(record) == comb(12, 2 * m)
            out.append(record)
            if verbose:
                y = spectra[j][m - 2]
                print(
                    "p",
                    ex.p,
                    "s",
                    ex.s,
                    "m",
                    m,
                    "supports",
                    len(record),
                    "generators",
                    len(y),
                    "sum",
                    sum(y),
                    "min",
                    min(y),
                    "max",
                    max(y),
                    flush=True,
                )
        assert tuple(map(len, spectra[j])) == profile(6, ex.s)[1:]
        entry["by_support"] = out
        data["local"].append(entry)
    for a, b in zip(*spectra):
        factors = orders([a, b])
        assert sum(x for _, _, x in factors) == max(len(a), len(b))
        assert sum(i * x for i, _, x in factors) == sum(a)
        assert sum(i * x for _, i, x in factors) == sum(b)
        data["graded"].append(factors)
    data["free_rank"] = 78
    data["ungraded"] = orders([sum(a, []) for a in spectra])
    data["homogeneous_minimum"] = 78 + sum(sum(n for _, _, n in r) for r in data["graded"])
    data["ungraded_minimum"] = 78 + sum(n for _, _, n in data["ungraded"])
    assert (n, data["homogeneous_minimum"], data["ungraded_minimum"]) == (3962, 2380, 2366)
    if verbose:
        print("Local supports", n, "matrix product rows", rows, flush=True)
        print(
            "Homogeneous", data["homogeneous_minimum"], "unrestricted", data["ungraded_minimum"]
        )
    return data


def serialize(z):
    return json.dumps(z, separators=(",", ":")) + "\n"


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    if sys.argv[1:] == ["--emit"]:
        sys.stdout.write(serialize(comparisons()))
    elif sys.argv[1:] in ([], ["--matrices"]):
        data = comparisons(True, bool(sys.argv[1:]))
        assert serialize(data) == (HERE / "profiles.json").read_text(encoding="utf-8")
        print("All records match profiles.json")
    else:
        raise SystemExit("Usage: python3 -B supports.py [--emit | --matrices]")
