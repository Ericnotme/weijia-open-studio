"""Offline checks for the frozen stock screen and synthetic price paths.

Run with python -B -m unittest -v. These tests never write to the public ledger.
"""
from copy import deepcopy
from datetime import date, timedelta
from math import fsum
from unittest import TestCase
from unittest.mock import Mock, patch

import engine as e
import ledger as l


PICKS = ('GOOGL', 'NVDA', 'ABBV', 'PG')
ANCHOR = e.hash_bytes(b'synthetic unit test only')
AFTER = date(2028, 1, 1)


def path(last=12, changes=None):
    """Create zero-return periods except for explicit {index: {symbol: gross}}."""
    rows, prev = [], ANCHOR
    for i in range(last + 1):
        s = l.form(i)
        s['observed_utc'] = (date.fromisoformat(s['end']) + timedelta(days=1)).isoformat()
        s['checked'] = True
        for t, q in s['quotes'].items():
            if i == 0:
                q['close'] = 100
            else:
                # Each month may have a different adjustment base. Only ratios matter.
                q['prev_adj'] = 100 + i
                q['end_adj'] = (100 + i) * (changes or {}).get(i, {}).get(t, 1)
        rec = l.stamp(s, prev)
        rows.append(rec)
        prev = rec['sha256']
    return rows


class Selection(TestCase):
    def test_stock_screen_and_controls(self):
        p = e.plan(e.load())
        self.assertEqual(tuple(r['pick'] for r in p['races']), PICKS)
        for race in p['races']:
            self.assertEqual([x['drop'] for x in race['scenarios']], [None, 2023, 2024, 2025])
            for x in race['scenarios']:
                self.assertEqual(x['leaders'], [race['pick']])
                self.assertEqual(sum(x['score'].values()), 150)
        b = p['books']
        self.assertEqual(b['omaha'], {t: .25 if t in PICKS else 0 for t in e.UNIVERSE})
        self.assertEqual(b['no_veto'], b['omaha'])
        self.assertEqual(b['no_price']['MSFT'], .25)
        self.assertEqual(b['equal'], dict.fromkeys(e.UNIVERSE, 1/12))
        for w in b.values():
            self.assertAlmostEqual(fsum(w.values()), 1)

    def test_feature_denominators_and_year_gap(self):
        stock = dict(price=40, rows=[
            dict(year=2023, revenue=100, cfo=50, capex=10, diluted_m=10),
            dict(year=2024, revenue=90, cfo=20, capex=10, diluted_m=10),
            dict(year=2025, revenue=242, cfo=70, capex=10, diluted_m=20)])
        self.assertEqual(e.features(stock, 2024), [.0875, round((.4 + 60/242)/2, 12), .10])

    def test_one_cent_changes_veto_but_not_unfiltered_leader(self):
        firms = e.load()
        firms['GOOGL']['price'] = 295.58
        self.assertEqual(e.plan(firms)['races'][0]['pick'], 'GOOGL')
        firms['GOOGL']['price'] = 295.59
        p = e.plan(firms)
        group = p['races'][0]
        self.assertEqual(group['scenarios'][1]['leaders'], ['MSFT'])
        self.assertIsNone(group['pick'])
        self.assertEqual(p['books']['no_veto']['GOOGL'], .25)
        self.assertEqual([p['books']['omaha'][t] for t in e.GROUPS[0]], [1/12]*3)

    def test_ties_share_points_and_force_equal_weights(self):
        firms = e.load()
        g = e.GROUPS[0]
        for t in g[1:]:
            firms[t] = deepcopy(firms[g[0]])
        r = e.plan(firms)['races'][0]
        self.assertIsNone(r['pick'])
        for s in r['scenarios']:
            self.assertEqual(s['score'], dict.fromkeys(g, 50))
            self.assertEqual(s['points'][g[0]], [25, 15, 10])

    def test_no_future_or_replaced_inputs(self):
        for mutation in ('date', 'years', 'ticker', 'source', 'zero_shares', 'not_finite'):
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                obj = e.read(e.ROOT/'inputs.json')
                f = obj['firms'][0]
                if mutation == 'date': obj['date'] = '2027-01-05'
                if mutation == 'years': f['rows'][-1]['year'] = 2026
                if mutation == 'ticker': f['ticker'] = 'AAPL'
                if mutation == 'source': f['price_source'] = e.url('PG')
                if mutation == 'zero_shares': f['rows'][0]['diluted_m'] = 0
                if mutation == 'not_finite': f['price'] = float('nan')
                e.load(obj)

    def test_verifier_rejects_changed_lock_bytes(self):
        root = Mock()
        root.__truediv__ = Mock(return_value=Mock(read_bytes=lambda: b'{}'))
        with patch.object(e, 'ROOT', root), patch.object(e, 'founding', return_value={'changed': 1}):
            with self.assertRaisesRegex(ValueError, 'freeze mismatch'):
                e.verify()


class Integrity(TestCase):
    def test_13_observations_and_utc_gate(self):
        rows = path()
        self.assertEqual(len(rows), 13)
        self.assertEqual(rows[-1]['snapshot']['end'], '2027-12-31')
        self.assertEqual(l.check_chain(rows, ANCHOR, AFTER), rows[-1]['sha256'])
        with self.assertRaisesRegex(ValueError, 'not yet'):
            l.check_chain(rows, ANCHOR, date(2027, 12, 31))
        with self.assertRaises(ValueError):
            l.form(13)

    def test_missing_reordered_tampered_or_reanchored(self):
        rows = path(2)
        with self.assertRaises(ValueError):
            l.check_chain(rows, 'other lock', AFTER)
        with self.assertRaises(ValueError):
            l.check_chain([rows[0], rows[2]], ANCHOR, AFTER)
        with self.assertRaises(ValueError):
            l.check_chain(rows[::-1], ANCHOR, AFTER)
        rows[1]['snapshot']['quotes']['NVDA']['end_adj'] = 123.4
        with self.assertRaisesRegex(ValueError, 'digest'):
            l.check_chain(rows, ANCHOR, AFTER)
        rows[1] = l.stamp(rows[1]['snapshot'], rows[0]['sha256'])
        with self.assertRaisesRegex(ValueError, 'digest'):
            l.check_chain(rows, ANCHOR, AFTER)

    def test_bad_quotes_and_dates(self):
        original = path(1)[1]['snapshot']
        for field, bad in [('source', e.url('PG')), ('close', 100), ('prev_adj', 0),
                           ('end_adj', -1), ('end_adj', True), ('end_adj', None),
                           ('end_adj', float('nan')), ('end_adj', float('inf'))]:
            s = deepcopy(original)
            s['quotes']['NVDA'][field] = bad
            with self.subTest(field=field, bad=bad), self.assertRaises(ValueError):
                l.validate(s, 1, AFTER)
        for field, bad in [('index', True), ('start', '2027-01-05'), ('checked', False),
                           ('observed_utc', original['end']), ('observed_utc', '2029-01-01')]:
            with self.subTest(field=field, bad=bad), self.assertRaises(ValueError):
                l.validate(dict(original, **{field: bad}), 1, AFTER)
        del original['quotes']['SPY']
        with self.assertRaises(ValueError):
            l.validate(original, 1, AFTER)


class Accounting(TestCase):
    def setUp(self):
        self.books = e.plan(e.load())['books']

    def score(self, last=12, changes=None):
        rows = path(last, changes)
        l.check_chain(rows, ANCHOR, AFTER)
        return l.results(rows, self.books)

    def test_empty_and_unfinished_series(self):
        self.assertEqual(l.results([], self.books), {'status': 'pending', 'history': []})
        self.assertEqual(self.score(11, {1: {'NVDA': 10}})['status'], 'pending')

    def test_cost_once_and_81_ties(self):
        report = self.score()
        self.assertEqual(report['status'], 'not_passed')
        for r in report['history']:
            for nav in r['nav'].values():
                self.assertAlmostEqual(nav, .999)
            self.assertEqual(r['peers'], dict(ahead=0, tied=81, behind=0))

    def test_drift_without_rebalance_and_drawdown(self):
        a, b, c = self.score(2, {1: {'NVDA': 2}, 2: {'NVDA': .5}})['history']
        self.assertAlmostEqual(a['nav']['omaha'], .999)
        self.assertAlmostEqual(b['nav']['omaha'], 1.25*.999)
        self.assertAlmostEqual(c['nav']['omaha'], .999)
        self.assertAlmostEqual(c['drawdown']['omaha'], -.2)
        self.assertEqual(b['peers'], dict(ahead=54, tied=27, behind=0))

    def test_strict_three_way_gate(self):
        winners = dict.fromkeys(PICKS, 1.25)
        test = self.score(changes={1: winners})
        self.assertEqual(test['status'], 'pass')
        self.assertEqual(test['history'][-1]['peers'], dict(ahead=80, tied=1, behind=0))
        for benchmark in ('BRK.B', 'SPY'):
            for gross in (1.25, 1.50):
                case = self.score(changes={1: {**winners, benchmark: gross}})
                self.assertEqual(case['status'], 'not_passed')
        equal = dict.fromkeys(e.UNIVERSE, 1.25)
        self.assertEqual(self.score(changes={1: equal})['status'], 'not_passed')

    def test_attribution_without_top_group(self):
        changes = {1: {'NVDA': 2, 'PG': .5}}
        r = self.score(changes=changes)['history'][-1]
        self.assertAlmostEqual(fsum(r['group_contribution']), r['excess']['equal'])
        self.assertAlmostEqual(r['group_contribution'][1], .999/6)
        self.assertAlmostEqual(r['without_best_group'], -.999/12)
        self.assertGreater(r['excess']['equal'], 0)
