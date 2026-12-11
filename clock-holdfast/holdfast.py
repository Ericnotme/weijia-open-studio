"""Clock Holdfast. Bitcoin Core descriptor coordinator for disposable test coins."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

DAY = 86400
SEQUENCE = 0xfffffffd
MAX_LOCK = 2**31 - 1  # Miniscript after() accepts a positive signed 31-bit number.
NETWORKS = {"regtest": "bcrt1q", "signet": "tb1q"}


class Problem(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Problem(message)


def utc(stamp):
    return datetime.fromtimestamp(stamp, timezone.utc).isoformat().replace("+00:00", "Z")


def deadline(stamp, plan):
    require(type(stamp) is int and 500_000_000 <= stamp <= MAX_LOCK, "Invalid timestamp")
    require(plan in ("three-years", "practice"), "Unknown plan")
    when = datetime.fromtimestamp(stamp, timezone.utc)
    if plan == "practice":
        result = stamp + 3600
    else:
        # A leap-day commitment must last through February in the target year.
        try:
            result = int(when.replace(year=when.year + 3).timestamp())
        except ValueError:
            result = int(when.replace(year=when.year + 3, month=3, day=1).timestamp())
    require(result <= MAX_LOCK, "Deadline beyond Miniscript range")
    return result


def valid_key(key):
    require(isinstance(key, str) and re.fullmatch(r"0[23][0-9a-f]{64}", key),
            "Expected one compressed public key, never a secret")
    return key


def policy(owner, peer, created, plan):
    """Build only canonical, fixed-key policies. Core also validates curve points."""
    valid_key(owner)
    t = deadline(created, plan)
    solo = t
    tail = f"after({t})"
    if peer is not None:
        require(valid_key(peer) != owner, "Cosigner must use a different key")
        solo += 90 * DAY if plan == "three-years" else 3600
        require(solo <= MAX_LOCK, "Recovery beyond Miniscript range")
        tail = f"and_v(v:after({t}),or_d(pk({peer}),after({solo})))"
    return f"wsh(and_v(v:pk({owner}),{tail}))", t, solo


def phase(ticket, mtp):
    if mtp <= ticket["unlock"]:
        return "locked"
    return "joint" if mtp <= ticket["solo"] else "owner"


def encode(value):
    return value if isinstance(value, str) else json.dumps(value, separators=(",", ":"))


class Core:
    """Dispatch fixed commands through the local bitcoin-cli and its cookie auth."""
    def __init__(self, chain, datadir=None, port=None):
        require(chain in NETWORKS, "Only regtest and Signet are permitted")
        self.chain = chain
        self.cmd = ["bitcoin-cli", "-chain=" + chain, "-rpcconnect=127.0.0.1", "-rpcclienttimeout=120"]
        if datadir is not None:
            self.cmd.append("-datadir=" + str(Path(datadir).resolve()))
        if port is not None:
            require(0 < port < 65536, "Invalid RPC port")
            self.cmd.append(f"-rpcport={port}")
        self.status()

    def rpc(self, method, *args, wallet=None):
        flags = []
        if wallet is not None:
            require(isinstance(wallet, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", wallet),
                    "Use a simple, local test-wallet name")
            flags.append("-rpcwallet=" + wallet)
        values = [encode(arg) for arg in args]
        require(all("\n" not in s and "\r" not in s for s in values), "Invalid RPC argument")
        p = subprocess.run(self.cmd + flags + ["-stdin", method], text=True,
                           input="".join(s + "\n" for s in values), capture_output=True, timeout=135)
        if p.returncode:
            raise Problem(f"Core {method} failed: {p.stderr.strip()[:300]}")
        raw = p.stdout.strip()
        if raw.startswith(("{", "[")) or raw in ("true", "false", "null"):
            return json.loads(raw, parse_float=Decimal)
        return raw

    def status(self):
        info = self.rpc("getblockchaininfo")
        require(info["chain"] == self.chain, "RPC network mismatch")
        if self.chain == "signet":
            require(not info["initialblockdownload"] and info["headers"] == info["blocks"],
                    "Sync the Signet node first")
            require(abs(int(time.time()) - info["mediantime"]) <= 6 * 3600,
                    "Check the clock and Signet chain freshness")
        return info

    def check_signer(self, wallet):
        info = self.rpc("getwalletinfo", wallet=wallet)
        require(info["private_keys_enabled"] and info["descriptors"], "Use a Core descriptor signer")

    def new_key(self, wallet):
        self.check_signer(wallet)
        address = self.rpc("getnewaddress", "Holdfast-test", "bech32", wallet=wallet)
        row = self.rpc("getaddressinfo", address, wallet=wallet)
        require(row["ismine"] and row["solvable"], "Signer key unavailable")
        return valid_key(row["pubkey"])

    def describe(self, body):
        info = self.rpc("getdescriptorinfo", body)
        require(not info["hasprivatekeys"] and info["issolvable"] and not info["isrange"],
                "Unexpected descriptor")
        desc = info["descriptor"]
        return desc, self.rpc("deriveaddresses", desc)[0]

    def owns(self, wallet, pubkey):
        _, addr = self.describe(f"wpkh({valid_key(pubkey)})")
        row = self.rpc("getaddressinfo", addr, wallet=wallet)
        return row["ismine"] and row.get("pubkey") == pubkey

    def derive(self, owner, peer, created, plan):
        body, unlock, solo = policy(owner, peer, created, plan)
        desc, addr = self.describe(body)
        require(addr.startswith(NETWORKS[self.chain]), "Address/network mismatch")
        return {"format": "clock-holdfast/v1", "chain": self.chain,
                "genesis": self.rpc("getblockhash", 0), "owner": owner, "peer": peer,
                "plan": plan, "created": created, "unlock": unlock, "solo": solo,
                "unlockUTC": utc(unlock), "soloUTC": utc(solo),
                "descriptor": desc, "address": addr}

    def new(self, wallet, peer=None, plan="three-years"):
        if peer is not None:
            require(not self.owns(wallet, peer), "Use an independent cosigner wallet")
        owner = self.new_key(wallet)
        when = max(int(time.time()), self.status()["mediantime"])
        return self.derive(owner, peer, when, plan)

    def verify(self, ticket, wallet):
        require(isinstance(ticket, dict) and ticket.get("chain") == self.chain, "Wrong network")
        expected = self.derive(ticket.get("owner"), ticket.get("peer"),
                               ticket.get("created"), ticket.get("plan"))
        require(json.dumps(expected, sort_keys=True) == json.dumps(ticket, sort_keys=True),
                "Receipt differs from Core's reconstruction")
        self.check_signer(wallet)
        require(self.owns(wallet, ticket["owner"]), "Owner key missing from this signer")
        if ticket["peer"]:
            require(not self.owns(wallet, ticket["peer"]), "Cosigner key belongs to owner wallet")
        return phase(ticket, self.status()["mediantime"])

    def scan(self, ticket, wallet):
        self.verify(ticket, wallet)
        result = self.rpc("scantxoutset", "start", [ticket["descriptor"]])
        require(result["success"], "Scan did not finish")
        return [{"outpoint": f"{u['txid']}:{u['vout']}", "sats": satoshis(u["amount"]),
                 "height": u["height"]} for u in result["unspents"]]

    def build(self, ticket, wallet, point, fee, *, test_path=None):
        """One confirmed input, one fresh owner-wallet output, no signing or relay."""
        mode = self.verify(ticket, wallet)
        if test_path is not None:
            require(self.chain == "regtest", "Test overrides require a private regtest")
            mode = test_path
        require(mode in ("owner", "joint"), "Not mature at the chain's median time")
        lock = ticket["solo"] if mode == "owner" else ticket["unlock"]
        require(type(fee) is int and 0 < fee <= 10_000, "Fee must be 1..10000 sats")
        require(re.fullmatch(r"[0-9a-f]{64}:[0-9]{1,10}", point), "Expected txid:vout")
        txid, n = point.split(":")
        n = int(n)
        require(n <= 0xffffffff, "Invalid output index")
        coin = self.rpc("gettxout", txid, n, True)
        require(coin and coin["confirmations"] >= 1, "No confirmed unspent output")
        require(coin["scriptPubKey"].get("address") == ticket["address"], "Wrong funding script")
        amount = satoshis(coin["value"])
        require(amount - fee >= 1000 and fee * 10 <= amount, "Output too small or fee above 10%")
        recipient = self.rpc("getnewaddress", "Holdfast-return", "bech32", wallet=wallet)
        require(self.rpc("getaddressinfo", recipient, wallet=wallet)["ismine"], "Wrong recipient")
        inputs = [{"txid": txid, "vout": n, "sequence": SEQUENCE}]
        outputs = [{recipient: format(Decimal(amount - fee) / 100_000_000, ".8f")}]
        raw = self.rpc("createpsbt", inputs, outputs, lock, True)
        psbt = self.rpc("utxoupdatepsbt", raw, [ticket["descriptor"]])
        detail = self.rpc("decodepsbt", psbt)
        tx = detail["tx"]
        require(len(tx["vin"]) == len(tx["vout"]) == 1 and tx["locktime"] == lock
                and all(tx["vin"][0][key] == val for key, val in inputs[0].items())
                and tx["vout"][0]["scriptPubKey"].get("address") == recipient
                and satoshis(tx["vout"][0]["value"]) == amount - fee
                and satoshis(detail["fee"]) == fee
                and "witness_script" in detail["inputs"][0], "Unexpected PSBT")
        return {"psbt": psbt, "outpoint": point, "mode": mode, "locktime": lock,
                "return_address": recipient, "return_sats": amount - fee, "fee_sats": fee}


def satoshis(value):
    n = Decimal(value) * 100_000_000
    require(n == int(n), "Fractional satoshi")
    return int(n)


def no_duplicates(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def read_ticket(path):
    with Path(path).open("rb") as f:
        raw = f.read(8193)
    require(len(raw) <= 8192, "Oversized receipt")
    return json.loads(raw, object_pairs_hook=no_duplicates)


def save(path, text):
    with open(path, "x", encoding="utf-8", opener=lambda p, f: os.open(p, f, 0o600)) as out:
        out.write(text + "\n")


def fingerprint(ticket):
    return hashlib.sha256(json.dumps(ticket, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def main():
    cli = argparse.ArgumentParser(description="Clock Holdfast • disposable test coins only")
    cli.add_argument("--chain", required=True, choices=sorted(NETWORKS))
    cli.add_argument("--wallet", required=True, help="Loaded local Bitcoin Core signer")
    cli.add_argument("--datadir")
    cli.add_argument("--port", type=int)
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("key", help="Generate the peer's fresh public key")
    create = commands.add_parser("new", help="Create a test receipt, no funds sent")
    create.add_argument("receipt")
    create.add_argument("--peer", help="Independent compressed PUBLIC key")
    create.add_argument("--practice", action="store_true", help="1 hour + optional 1 hour")
    for name in ("verify", "scan", "draft"):
        cmd = commands.add_parser(name)
        cmd.add_argument("receipt")
        if name == "draft":
            cmd.add_argument("point", help="Confirmed txid:vout")
            cmd.add_argument("--fee-sats", type=int, required=True)
            cmd.add_argument("--out", required=True, help="New base64 PSBT file")
    opt = cli.parse_args()
    core = Core(opt.chain, opt.datadir, opt.port)
    if opt.command == "key":
        print(core.new_key(opt.wallet))
        return
    if opt.command == "new":
        ticket = core.new(opt.wallet, opt.peer, "practice" if opt.practice else "three-years")
        core.verify(ticket, opt.wallet)
        save(opt.receipt, json.dumps(ticket, indent=2))
    else:
        ticket = read_ticket(opt.receipt)
    core.verify(ticket, opt.wallet)
    mtp = core.status()["mediantime"]
    # Wall time is an estimate for humans. MTP controls transaction finality.
    seconds = ticket["unlock"] - int(time.time())
    report = {"test_coins_only": True, "receipt": ticket, "receipt_sha256": fingerprint(ticket),
              "phase": phase(ticket, mtp), "tip_mtp_utc": utc(mtp),
              "wall_seconds_until_first_deadline": max(0, seconds),
              "warning": ("Absolute deadline. Late deposits get LESS time. Never reuse this address."
                          if seconds > 0 and mtp < ticket["unlock"]
                          else "EXPIRED OR AT BOUNDARY. Do not deposit. This address cannot restart a lock.")}
    if opt.command == "scan":
        report["confirmed_snapshot"] = core.scan(ticket, opt.wallet)
    if opt.command == "draft":
        draft = core.build(ticket, opt.wallet, opt.point, opt.fee_sats)
        save(opt.out, draft.pop("psbt"))
        report["unsigned"] = draft
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        sys.exit(f"Stopped: {exc}")
