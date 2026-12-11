"""Run an end-to-end proof with newly mined, disposable regtest outputs only."""
import json
import shutil
import socket
import subprocess
import tempfile
from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path

from holdfast import Core, Problem, SEQUENCE, phase, read_ticket, require, save, utc


@contextmanager
def private_node():
    for tool in ("bitcoind", "bitcoin-cli"):
        require(shutil.which(tool), f"Missing {tool} in PATH. See README.md.")
    with tempfile.TemporaryDirectory(prefix="holdfast-") as tmp:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        options = ["-regtest", f"-datadir={tmp}", f"-rpcport={port}", "-networkactive=0",
                   "-listen=0", "-connect=0", "-dnsseed=0", "-discover=0", "-rpcbind=127.0.0.1",
                   "-fallbackfee=0.0001", "-printtoconsole=0", "-server=1"]
        proc = subprocess.Popen(["bitcoind"] + options)
        try:
            subprocess.run(["bitcoin-cli", "-regtest", f"-datadir={tmp}", f"-rpcport={port}",
                            "-rpcwait", "-rpcwaittimeout=20", "getblockchaininfo"],
                           check=True, stdout=subprocess.DEVNULL, timeout=25)
            require(proc.poll() is None, "Test node failed to start")
            core = Core("regtest", tmp, port)
            net = core.rpc("getnetworkinfo")
            require(not net["networkactive"] and net["connections"] == 0, "Expected isolated node")
            print(f"{net['subversion']}  ·  regtest  ·  0 peers")
            yield core, Path(tmp)
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


def check(condition, message):
    require(condition, message)
    print("✓", message, flush=True)


def must_stop(action, reason):
    try:
        action()
    except Problem as exc:
        check(reason in str(exc), f"Coordinator stopped: {reason}")
    else:
        raise Problem(f"Expected refusal: {reason}")


def sign(core, psbt, wallet):
    require(core.chain == "regtest", "Sign only in this test")
    return core.rpc("walletprocesspsbt", psbt, True, "ALL", True, True, wallet=wallet)


def accepted(core, tx, expected=None):
    result = core.rpc("testmempoolaccept", [tx])[0]
    if expected is None:
        return result["allowed"] is True
    return result["allowed"] is False and expected.lower() in result["reject-reason"].lower()


def premature_spend(core, ticket, draft, signer):
    """Sign a NEW transaction with nLockTime=0. Do not mutate an old signature.

    Only for a single-input, single-key regtest fixture. Core withholds finalization,
    so assemble the witness from its valid partial signature to test the script.
    """
    require(core.chain == "regtest" and ticket["peer"] is None, "Wrong test fixture")
    txid, n = draft["outpoint"].split(":")
    ins = [{"txid": txid, "vout": int(n), "sequence": SEQUENCE}]
    outs = [{draft["return_address"]: format(Decimal(draft["return_sats"]) / 10**8, ".8f")}]
    rpc = core.rpc
    psbt = rpc("utxoupdatepsbt", rpc("createpsbt", ins, outs, 0, True), [ticket["descriptor"]])
    partial = rpc("walletprocesspsbt", psbt, True, "ALL", True, False, wallet=signer)
    info = rpc("decodepsbt", partial["psbt"])["inputs"][0]

    def item(hex_string):
        size = len(hex_string) // 2
        require(0 < size < 253, "Unexpected witness item length")
        return f"{size:02x}" + hex_string

    unsigned = rpc("createrawtransaction", ins, outs, 0, True)
    witness = "02" + item(info["partial_signatures"][ticket["owner"]]) + item(info["witness_script"]["hex"])
    return unsigned[:8] + "0001" + unsigned[8:-8] + witness + unsigned[-8:]


def exercise(core, folder):
    rpc = core.rpc
    for name in ("miner", "alice", "bob"):
        rpc("createwallet", name)
    miner = rpc("getnewaddress", wallet="miner")
    rpc("generatetoaddress", 105, miner)
    direct = core.new("alice")
    t = direct["unlock"]

    def pair():
        return core.derive(core.new_key("alice"), core.new_key("bob"), direct["created"], "three-years")

    joint, fallback = pair(), pair()
    later = joint["solo"]
    print("T =", utc(t), " |  T + 90 days =", utc(later))
    tickets = [direct, joint, fallback]
    for i, ticket in enumerate(tickets):
        require(core.verify(ticket, "alice") == "locked", "New receipt already mature")
        save(folder / f"{i}.json", json.dumps(ticket))
        rpc("sendtoaddress", ticket["address"], "0.01000000", wallet="miner")
    rpc("generatetoaddress", 1, miner)
    rpc("backupwallet", str(folder / "alice.bak"), wallet="alice")
    rpc("unloadwallet", "alice")
    rpc("restorewallet", "restored", str(folder / "alice.bak"))
    owner = "restored"
    tickets = [read_ticket(folder / f"{i}.json") for i in range(3)]
    direct, joint, fallback = tickets
    coins = [core.scan(ticket, owner) for ticket in tickets]
    check(all(len(c) == 1 and c[0]["sats"] == 1_000_000 for c in coins),
          "Restored owner backup + receipts rediscovered all three confirmed outputs")
    points = [c[0]["outpoint"] for c in coins]
    must_stop(lambda: core.verify(dict(direct, address=joint["address"]), owner), "Receipt differs")
    must_stop(lambda: core.verify(direct, "bob"), "Owner key missing")
    must_stop(lambda: core.build(direct, owner, points[0], 500), "Not mature")
    draft = core.build(direct, owner, points[0], 500, test_path="owner")
    signed = sign(core, draft["psbt"], owner)
    check(signed["complete"] and accepted(core, signed["hex"], "non-final"),
          "Early valid owner spend rejected by Core (non-final)")
    early = premature_spend(core, direct, draft, owner)
    check(accepted(core, early, "locktime requirement not satisfied"),
          "Fresh owner signature with nLockTime=0 fails the output script (CLTV)")

    def advance(target):
        require(target > core.status()["mediantime"], "Non-increasing mock clock")
        rpc("setmocktime", target)
        rpc("generatetoaddress", 6, miner)
        require(core.status()["mediantime"] == target, "Unexpected MTP")

    def mine(tx):
        rpc("sendrawtransaction", tx)
        rpc("generatetoaddress", 1, miner)

    advance(t)
    check(accepted(core, signed["hex"], "non-final"), "Exactly MTP = T is still too early")
    advance(t + 1)
    check(accepted(core, signed["hex"]), "Identical signed transaction is accepted at MTP = T + 1")
    must_stop(lambda: core.build(direct, owner, points[1], 500), "Wrong funding script")
    must_stop(lambda: core.build(direct, owner, points[0], 50_000), "Fee must")
    mine(signed["hex"])
    joint_draft = core.build(joint, owner, points[1], 500)
    a = sign(core, joint_draft["psbt"], owner)
    b = sign(core, joint_draft["psbt"], "bob")
    check(not a["complete"] and not b["complete"], "Joint window: neither signer finalizes alone")
    ab = sign(core, a["psbt"], "bob")
    check(ab["complete"] and accepted(core, ab["hex"]), "Joint window: owner + peer accepted")
    mine(ab["hex"])
    recovery = core.build(fallback, owner, points[2], 500, test_path="owner")
    future = sign(core, recovery["psbt"], owner)
    check(future["complete"] and accepted(core, future["hex"], "non-final"),
          "Solo fallback cannot be mined during joint window")
    advance(later)
    check(phase(fallback, later) == "joint" and accepted(core, future["hex"], "non-final"),
          "Fallback boundary is strict too")
    advance(later + 1)
    final_draft = core.build(fallback, owner, points[2], 500)
    check(not sign(core, final_draft["psbt"], "bob")["complete"],
          "Peer alone still cannot finalize after the fallback date")
    recovered = sign(core, final_draft["psbt"], owner)
    check(recovered["complete"] and accepted(core, recovered["hex"]), "Owner alone recovers after 90 days")
    mine(recovered["hex"])
    check(all(not core.scan(ticket, owner) for ticket in tickets)
          and rpc("getbalances", wallet=owner)["mine"]["trusted"] == Decimal("0.02998500"),
          "All three outputs spent and confirmed back to owner, less 3 × 500 sat")


if __name__ == "__main__":
    with private_node() as (node, tmpdir):
        exercise(node, tmpdir)
    print("PASS · temporary regtest destroyed · no live funds")
