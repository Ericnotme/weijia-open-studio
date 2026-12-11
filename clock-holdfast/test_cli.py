"""Opt in with HOLDFAST_CORE_TEST=1. Always creates a private regtest node."""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

from demo import private_node, sign
from holdfast import read_ticket


@unittest.skipUnless(os.getenv("HOLDFAST_CORE_TEST") == "1", "needs isolated Bitcoin Core test")
class Cli(unittest.TestCase):
    def test_lifecycle(self):
        with private_node() as (node, tmp):
            rpc = node.rpc
            for wallet in ("holder", "peer", "source"):
                rpc("createwallet", wallet)
            rpc("createwallet", "watch", True, True)
            miner = rpc("getnewaddress", wallet="source")
            rpc("generatetoaddress", 101, miner)

            def run(*args, wallet="holder", failure=False):
                command = [sys.executable, "-B", str(Path(__file__).with_name("holdfast.py")),
                           "--chain", "regtest", "--wallet", wallet, "--datadir", str(tmp),
                           "--port", next(arg.split("=")[1] for arg in node.cmd if arg.startswith("-rpcport="))]
                response = subprocess.run(command + list(args), capture_output=True, text=True, timeout=45)
                self.assertEqual(bool(response.returncode), failure, response.stderr)
                if failure:
                    return response.stderr
                return response.stdout.strip()

            peer = run("key", wallet="peer")
            ticket = tmp / "lock.json"
            result = json.loads(run("new", ticket, "--peer", peer, "--practice"))
            self.assertEqual(result["phase"], "locked")
            receipt = read_ticket(ticket)
            self.assertEqual(receipt["unlock"]-receipt["created"], 3600)
            self.assertIn("File exists", run("new", ticket, failure=True))
            self.assertIn("descriptor signer", run("verify", ticket, wallet="watch", failure=True))
            self.assertEqual(json.loads(run("verify", ticket))["receipt_sha256"], result["receipt_sha256"])
            rpc("sendtoaddress", receipt["address"], "0.01000000", wallet="source")
            rpc("generatetoaddress", 1, miner)
            coins = json.loads(run("scan", ticket))["confirmed_snapshot"]
            self.assertEqual(len(coins), 1)
            self.assertEqual(coins[0]["sats"], 1_000_000)
            out = tmp / "claim.b64"
            draft = ("draft", ticket, coins[0]["outpoint"], "--fee-sats", "500", "--out", out)
            self.assertIn("Not mature", run(*draft, failure=True))
            self.assertFalse(out.exists())
            rpc("setmocktime", receipt["unlock"] + 1)
            rpc("generatetoaddress", 6, miner)
            report = json.loads(run(*draft))
            self.assertEqual(report["unsigned"]["mode"], "joint")
            self.assertIn("EXPIRED", report["warning"])
            a = sign(node, out.read_text().strip(), "holder")
            self.assertFalse(a["complete"])
            ab = sign(node, a["psbt"], "peer")
            self.assertTrue(ab["complete"])
            self.assertTrue(rpc("testmempoolaccept", [ab["hex"]])[0]["allowed"])
            self.assertEqual(rpc("getrawmempool"), [])


if __name__ == "__main__":
    unittest.main()
