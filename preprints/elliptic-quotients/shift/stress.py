"""Negative controls for the order and map certificates.
The published inputs are read without changes. Each fault is injected
into a temporary in-memory copy.
"""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
from random import Random

from families import original
from residues import Case
from images import audit_map, check_indices
from matrices import fastsmith
from lattice import smith

ROOT = Path(__file__).resolve().parent


class Altered(Case):
    target = None
    change = 0

    def forms(self, ex, J):
        forms = super().forms(ex, J)
        if self.change:
            assert sum(t == self.target for t, _, _ in forms) == 1
            return [(t, c, v + self.change * (t == self.target)) for t, c, v in forms]
        return forms


def orders():
    ex = original(6, 2, 1, 4)
    test = Altered(ex)
    test.run()
    hits = Counter()
    forms = test.forms(ex, ex.I)
    for t, _, _ in forms:
        test.target = t
        for delta, reason in [(1, "divisibility"), (-1, "rank")]:
            test.change = delta
            try:
                test.certify(ex.I, True)
            except AssertionError as exc:
                assert exc.args and exc.args[0][0] == reason
                if reason == "rank":
                    assert exc.args[0][1:] == (7, 8)
                hits[reason] += 1
            else:
                raise AssertionError((t, delta))
    assert hits == {"divisibility": 8, "rank": 8}
    print("Eight increases failed divisibility and eight decreases left rank seven.")


def maps():
    z = json.loads((ROOT / "generators.json").read_text())["local"][0]
    prof = json.loads((ROOT / "profiles.json").read_text())["local"][0]
    rows = z["by_degree"][0]
    a = rows[0]
    expected = prof["by_support"][0]
    check_indices(2, 2, rows, expected, 2)
    audit_map(2, 2, a, Counter())
    for kind in ("unbalanced", "minor", "order"):
        bad = deepcopy(a)
        try:
            if kind == "order":
                bad[0] += 1
                check_indices(2, 2, [bad] + rows[1:], expected, 2)
            else:
                if kind == "minor":
                    bad[-1] += 1
                else:
                    bad[-2] = [0, 0, 0, 0]
                audit_map(2, 2, bad, Counter())
        except AssertionError:
            continue
        raise AssertionError(kind)
    print("Rejected an unbalanced map, an altered determinant valuation and a wrong order.")


def random_matrices():
    rng = Random(943417)
    tests = 0
    for p in (2, 3, 5, 13):
        for _ in range(256):
            n = rng.randrange(1, 10)
            prec = rng.randrange(1, 12)
            rows = [
                {
                    j: rng.randrange(-8, 9) * p ** rng.randrange(14)
                    for j in range(n)
                    if rng.randrange(5)
                }
                for _ in range(rng.randrange(1, 12))
            ]
            # The exact routine expects the sparse convention. A row
            # with only explicitly stored zeroes is the empty dict.
            clean = [{j: x for j, x in row.items() if x} for row in rows]
            exact, _ = smith(clean, p)
            seen, k = fastsmith(rows, p, prec)
            assert k == len(rows) and seen == tuple(a for a in exact if a < prec)
            tests += 1
    print("Truncated and integer reductions agree on", tests, "small matrices.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    random_matrices()
    maps()
    orders()
