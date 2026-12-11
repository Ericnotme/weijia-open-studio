import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from holdfast import (Core, DAY, MAX_LOCK, Problem, deadline, no_duplicates, phase,
                      policy, read_ticket, save, utc)

A = "02" + "11" * 32
B = "03" + "22" * 32


def stamp(iso):
    return int(datetime.fromisoformat(iso).replace(tzinfo=timezone.utc).timestamp())


class Contract(unittest.TestCase):
    def test_anniversary(self):
        t = stamp("2026-12-11T05:00:00")
        self.assertEqual(utc(deadline(t, "three-years")), "2029-12-11T05:00:00Z")
        self.assertEqual((deadline(t, "three-years") - t) // DAY, 1096)
        leap = stamp("2028-02-29T23:59:59")
        self.assertEqual(utc(deadline(leap, "three-years")), "2031-03-01T23:59:59Z")

    def test_both_boundaries(self):
        _, first, solo = policy(A, B, 1800000000, "three-years")
        self.assertEqual(solo - first, 90 * DAY)
        ticket = {"unlock": first, "solo": solo}
        states = [phase(ticket, t) for t in [first-1, first, first+1, solo, solo+1]]
        self.assertEqual(states, ["locked", "locked", "joint", "joint", "owner"])

    def test_one_key(self):
        body, first, solo = policy(A, None, 1800000000, "three-years")
        self.assertEqual(first, solo)
        self.assertEqual(body, f"wsh(and_v(v:pk({A}),after({first})))")
        self.assertEqual(phase({"unlock": first, "solo": solo}, first+1), "owner")

    def test_practice_is_short_and_explicit(self):
        _, first, solo = policy(A, B, 1800000000, "practice")
        self.assertEqual((first, solo), (1800003600, 1800007200))
        self.assertRaises(Problem, deadline, 1800000000, "hours")

    def test_timestamp_range(self):
        for bad in (0, 499999999, True, 1.8e9, 1800000000000, MAX_LOCK):
            self.assertRaises(Problem, deadline, bad, "three-years")
        self.assertRaises(Problem, policy, A, B, MAX_LOCK - 3600, "practice")

    def test_invalid_keys(self):
        for bad in ("", A, B + ")", "04" + "00"*64, ["x"], B + "\n"):
            self.assertRaises(Problem, policy, A, bad, 1800000000, "three-years")

    @patch("holdfast.subprocess.run")
    def test_reject_network_before_calling_cli(self, runner):
        for network in ("main", "mainnet", "testnet", ""):
            self.assertRaises(Problem, Core, network)
        runner.assert_not_called()

    @patch.object(Core, "rpc", return_value={"chain":"main"})
    def test_reject_misrouted_rpc(self, _):
        self.assertRaises(Problem, Core, "signet")

    @patch.object(Core, "rpc", return_value={"chain":"signet","initialblockdownload":True})
    def test_reject_unsynced_node(self, _):
        self.assertRaises(Problem, Core, "signet")

    def test_receipts(self):
        with tempfile.TemporaryDirectory() as folder:
            name = Path(folder) / "r.json"
            save(name, '{"a":1}')
            self.assertRaises(FileExistsError, save, name, "ignored")
            self.assertEqual(read_ticket(name), {"a":1})
            self.assertRaises(Problem, json.loads, '{"a":1,"a":2}', object_pairs_hook=no_duplicates)
            big = Path(folder) / "big"
            save(big, " " * 8193)
            self.assertRaises(Problem, read_ticket, big)


if __name__ == "__main__":
    unittest.main()
