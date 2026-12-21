#!/usr/bin/env python3
"""Regression tests, deliberate corruptions and small exhaustive word searches."""
from collections import defaultdict
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from itertools import combinations_with_replacement
import json
from math import gcd
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import check_certificate as cc
import check_range
import decompose
import tables
import verify


def read_example(n):
    return verify.read_json(ROOT / 'examples' / f'degree{n}.json')


class InputTests(unittest.TestCase):
    def test_known_output(self):
        buf = StringIO()
        with redirect_stdout(buf):
            verify.run()
        self.assertEqual(buf.getvalue(), (ROOT / 'check-output.txt').read_text(encoding='utf8'))

    def test_tables(self):
        for name, text in tables.print_tables(verify.read_data()).items():
            self.assertEqual(text, (ROOT / name).read_text(encoding='utf8'))

    def test_guide_data(self):
        source = (ROOT / 'guide-zh.html').read_text(encoding='utf8')
        text = source.split('<script type="application/json" id="data">')[1].split('</script>')[0]
        guide = json.loads(text, object_pairs_hook=cc.unique)
        self.assertEqual(guide['lengths'], verify.read_json(ROOT / 'lengths.json'))
        self.assertEqual(guide['products'], verify.read_data()['products'])
        self.assertEqual(guide['boundary'], [138, read_example(138)['word'][:-1]])

    def test_lean_inputs(self):
        text = (ROOT / 'proofs' / 'Words.lean').read_text(encoding='utf8')
        block = text.split('-- BEGIN DATA\n')[1].split('-- END DATA')[0]
        reps = verify.read_json(ROOT / 'lengths.json')
        self.assertEqual(block, tables.lean_data(verify.read_data(), reps))

    def test_json_errors(self):
        bad = '{"degree":23,"degree":24}'
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            json.loads(bad, object_pairs_hook=cc.unique)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'broken.json'
            for text in (bad, '[]', '{"short":{},"products":{}}', '{"short":[],"products":[]}'):
                path.write_text(text, encoding='utf8')
                with self.assertRaises(ValueError):
                    verify.read_data(path)

    def test_bad_words(self):
        for d, w in [(0, [1]), (3, []), (3, [0, 3]), (5, [True, 4]), (8, [1, 2])]:
            with self.assertRaises(ValueError):
                decompose.generate(d, w)
        with self.assertRaisesRegex(ValueError, 'at unit'):
            # Sum at unit 1 is correct but the simultaneous conjugates fail.
            verify.balance(10, [1, 4, 7, 8])

    def test_bad_incidence_rows(self):
        for row in ([0, '1', '2', '0'], [2, '*', '*', '0'], [1, '1', '*', '0'],
                    [1, '0', '0', '0'], [True, '1', '0', '0'], [1, '01', '0', '0']):
            with self.assertRaises(ValueError):
                verify.decode(row)

    def test_margin_is_needed(self):
        side = verify.read_data()['products']['35'][0]
        side['triples'][0] = [4, 29, 2]  # same ages, different branch alignment
        with self.assertRaisesRegex(ValueError, 'Strict negativity'):
            verify.check_side(35, side)

    def test_broken_geometry(self):
        data = verify.read_data()
        data['products']['68'][0]['groups'][0][0] += 1
        with self.assertRaisesRegex(ValueError, 'branch counts'):
            verify.witness(data, 68)
        data['products']['68'][1]['triples'][0] = [2, 2, 64]
        with self.assertRaisesRegex(ValueError, 'Disconnected'):
            verify.check_side(68, data['products']['68'][1])
        data['short']['55'][1][0] = 31
        with self.assertRaisesRegex(ValueError, 'stabilizer'):
            verify.witness(data, 55)


class CertificateTests(unittest.TestCase):
    def test_examples(self):
        for n in (44, 138, 156, 204):
            obj = read_example(n)
            cc.check(obj)
            self.assertEqual(obj, decompose.generate(n, obj['word']))

    def test_identity_damage(self):
        original = read_example(204)
        for field in ('generators', 'distributions', 'pairs', 'half', 'extra', 'word'):
            obj = deepcopy(original)
            if field == 'half':
                obj[field] += 1
            elif field == 'extra':
                obj[field] = []
            elif field == 'word':
                obj[field][0] += 1
            else:
                obj[field][0][-1] += 1
            with self.assertRaises(ValueError):
                cc.check(obj)
        for damage in ([4, 1, 1], [3, 68, 1], [2, True, 1], [2, 1, 1.0]):
            obj = deepcopy(original)
            obj['distributions'].append(damage)
            with self.assertRaises(ValueError):
                cc.check(obj)

    def test_parity_damage(self):
        obj = read_example(138)
        for supp in ([], [0], [46, 46], [46, 69], [1], [14], [True]):
            with self.assertRaises(ValueError):
                cc.check(dict(obj, support=supp))
        # The word and claimed support meet, but an allowed generator does too.
        with self.assertRaisesRegex(ValueError, 'generator'):
            cc.check(dict(degree=12, word=[1, 8, 9], kind='parity_obstruction', support=[1]))

    def test_trivial_cases(self):
        for n, w in ((2, [1]), (2, [1, 1]), (3, [1, 2]), (6, [1, 4, 4]), (7, [1, 2, 6, 5])):
            obj = decompose.generate(n, w)
            cc.check(obj)
            self.assertEqual(obj['generators'], [])

    def test_search_with_positive_controls(self):
        # Full-column and two-column lower bounds must be detected, and a
        # false bound must be rejected. Use the identity group action.
        cols = {i + 1: 1 << i for i in range(8)}
        action = [{i: i for i in cols}]
        for k in range(2, 9):
            yes, _ = check_range.parity_search(cols, (1 << k) - 1, k, action)
            self.assertTrue(yes)
            if k < 8:
                no, _ = check_range.parity_search(cols, (1 << (k + 1)) - 1, k, action)
                self.assertFalse(no)
        self.assertEqual(check_range.check_degree(12, {12: 3})[0], 1)
        with self.assertRaisesRegex(ValueError, 'parity target'):
            check_range.check_degree(12, {12: 4})


def small_words(d):
    """Every sorted nonempty balanced list through length 8, after removing
    inverse pairs and halves. Divide after floor(h/2), use exact balance tuples.
    """
    alphabet = [i for i in range(1, d) if 2 * i != d]
    ts = [i for i in range(1, d) if gcd(i, d) == 1]
    sides = []
    for k in range(5):
        group = defaultdict(list)
        for row in combinations_with_replacement(alphabet, k):
            if any(d - a in row for a in row):
                continue
            signature = tuple(2 * sum((t * i) % d for i in row) - k * d for t in ts)
            group[signature].append(row)
        sides.append(group)
    for h in range(1, 9):
        for sig, rows in sides[h // 2].items():
            for right in sides[(h + 1) // 2].get(tuple(-z for z in sig), ()):
                for left in rows:
                    if left and left[-1] > right[0] or any(d - a in right for a in left):
                        continue
                    yield left + right


class ExhaustiveTests(unittest.TestCase):
    def test_small_words(self):
        data = verify.read_data()
        total = 0
        for d in range(2, 25):
            for word in small_words(d):
                obj = decompose.generate(d, word, data)
                self.assertEqual(obj['kind'], 'identity')
                cc.check(obj)
                total += 1
        print(f'Exhaustive check: {total} balanced lists after removing pairs and halves, d=2..24.')
        self.assertEqual(total, 3360)


if __name__ == '__main__':
    unittest.main(verbosity=2)
