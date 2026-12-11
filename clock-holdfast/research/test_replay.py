"""Synthetic data only. Run with python3 -m unittest discover -s research."""
import unittest

from replay import DAY, HORIZON, START, episodes, replay


class ReplayTest(unittest.TestCase):
    def setUp(self):
        self.bars = {START + i * DAY: (95, 100, 100) for i in range(HORIZON + 1)}

    def test_gap_refers_to_previous_hit(self):
        scores = {START + i * DAY: 10 for i in (90, 60, 29, 0)}
        scores[START + 52 * DAY] = 11
        self.assertEqual(list(episodes(scores)), [START, START + 60 * DAY])

    def test_first_crossing_includes_equal_and_fills_at_next_open(self):
        self.bars[START] = (1, 5, 100)
        self.bars[START + DAY] = (30, 90, 60)
        self.bars[START + 2 * DAY] = (47, 50, 49)
        self.bars[START + 3 * DAY] = (7, 20, 23)
        self.bars[START + HORIZON * DAY] = (90, 100, 140)
        row = replay(START, self.bars)
        self.assertEqual((row["exitDay"], row["exit"]), (2, -0.5))
        self.assertEqual((row["worstDay"], row["worst"]), (3, -0.93))
        self.assertEqual(row["path"][0], [0, 0.0])
        self.assertEqual(row["path"][-1], [HORIZON, 0.4])
        self.assertEqual(row["end"], 0.4)

    def test_intraday_breach_and_final_close_do_not_sell(self):
        self.bars[START + DAY] = (15, 100, 60.01)
        self.bars[START + HORIZON * DAY] = (29, 60, 50)
        row = replay(START, self.bars)
        self.assertIsNone(row["exitDay"])
        self.assertIsNone(row["exit"])
        self.assertEqual(row["worst"], -0.85)
        self.assertEqual(row["end"], -0.5)


if __name__ == "__main__":
    unittest.main()
