"""Replay the archived batches or campaigns from a disposable offline copy. Output aggregates only."""
import argparse
from contextlib import redirect_stdout
import importlib
import io
import json
import os
import shutil
from pathlib import Path
import sys
import tempfile


def protect_inputs(destination):
    def allowed_write(path):
        resolved = Path(os.fsdecode(path)).resolve()
        return resolved == destination or destination in resolved.parents

    def guard(event, args):
        if event in {"socket.connect", "socket.getaddrinfo", "subprocess.Popen", "os.system"}:
            raise PermissionError("Replay requires complete offline caches")
        if event == "open" and not isinstance(args[0], int):
            path, _, flags = args
            if "holdout_sealed" in Path(os.fsdecode(path)).parts:
                raise PermissionError("Historical holdout excluded")
            if flags & (os.O_CREAT | os.O_TRUNC | os.O_WRONLY | os.O_RDWR | os.O_APPEND):
                if not allowed_write(path):
                    raise PermissionError("Attempted write outside temporary results")
        if event in {"os.mkdir", "os.remove", "os.rmdir"} and not allowed_write(args[0]):
            raise PermissionError("Attempted change outside temporary results")
        if event == "os.rename" and not all(allowed_write(p) for p in args[:2]):
            raise PermissionError("Attempted rename outside temporary results")
    sys.addaudithook(guard)


def compare(original, rebuilt):
    expected = {r["config_id"]: r for r in original["tests"]}
    results = {r["config_id"]: r for r in rebuilt["tests"]}
    if set(expected) != set(results):
        raise ValueError("Configuration coverage differs")
    fields = ("discovery", "oos", "full_sample", "oos_7bp_series", "full_7bp_series",
              "coverage", "verdict", "failed_red_lines", "q_cum_oos")
    for key, row in results.items():
        if any(row[field] != expected[key][field] for field in fields):
            raise ValueError("Replay differs from archived statistics")
    return {"configurations": len(results),
            "oos_period_rows": sum(len(r["oos_7bp_series"]) for r in results.values()),
            "candidates": sum(r["verdict"] == "PASS_CANDIDATE" for r in results.values())}


def replay_batches(root, original):
    receipt = []
    for number in range(1, 13):
        name = f"batch_{number:02}"
        module = importlib.import_module("src.run_" + name)
        getattr(module, "run_" + name)(root)
        ledger = next((original / "reports").glob(name + "*ledger.json"))
        archived = json.loads(ledger.read_bytes())
        rebuilt = json.loads((root / "reports" / ledger.name).read_bytes())
        archived.pop("meta", None)
        rebuilt.pop("meta", None)
        differences = {"ci_endpoints": 0, "reason_text": 0, "other": 0}

        def compare_nodes(left, right, field=""):
            if isinstance(left, dict) and isinstance(right, dict) and left.keys() == right.keys():
                for key in left:
                    compare_nodes(left[key], right[key], key)
            elif isinstance(left, list) and isinstance(right, list) and len(left) == len(right):
                for a, b in zip(left, right):
                    compare_nodes(a, b, field)
            elif left != right:
                if field == "ci95_bp" and isinstance(left, (float, int)) and isinstance(right, (float, int)) and abs(left - right) <= 0.00010000001:
                    differences["ci_endpoints"] += 1
                elif field == "final_verdict_reasons":
                    differences["reason_text"] += 1
                else:
                    differences["other"] += 1
        compare_nodes(archived, rebuilt)
        receipt.append({"batch": number, **differences})
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive_directory", type=Path)
    parser.add_argument("campaign", choices=("1", "2", "batches"))
    args = parser.parse_args()
    original = args.archive_directory.resolve()
    sys.dont_write_bytecode = True
    # Archive code uses temporary reports for accumulated multiple-testing adjustment.
    # Keep the audit hook and temporary-file cleanup in separate process lifetimes.
    with tempfile.TemporaryDirectory(prefix="ricecooker-replay-") as d:
        scratch = Path(d).resolve()
        root = scratch / "snapshot"
        for name in ("src", "evaluator", "data", "plans", "reference_gate"):
            if not (original / name).is_dir() and name in ("plans", "reference_gate"):
                continue
            shutil.copytree(original / name, root / name,
                            ignore=shutil.ignore_patterns("*holdout*", "__pycache__", "*.pyc", ".git"))
        (root / "reports").mkdir()
        sys.path[:0] = [str(root), str(root / "evaluator/fanbao_audit_scaffold")]
        child = os.fork()
        if child == 0:
            try:
                dest = scratch / "output"
                (dest / "reports").mkdir(parents=True)
                protect_inputs(scratch)
                with redirect_stdout(io.StringIO()):
                    if args.campaign == "1":
                        from src.auto_campaign import engine
                        ctx = engine.load_campaign_context(root)
                        for num in (1, 2, 3):
                            mod = importlib.import_module("src.auto_campaign.factors_r" + str(num))
                            mod.prepare(ctx)
                            data = [engine.run_factor_config(ctx, c["config_id"], c["score_fn"],
                                    c["rebal_hours"], c.get("spec")) for c in mod.build_configs(ctx)]
                            rebuilt = engine.update_ledger_with_round(num, data, repo_root=dest, write=True)
                        name = "autonomous_factor_ledger.json"
                    elif args.campaign == "2":
                        from src.auto_campaign_c2.run_round_c2 import run_round_c2
                        rebuilt = run_round_c2(1, repo_root=root, ledger_path=dest/"c2.json",
                                               ref_ledger_path=original / "reports/autonomous_factor_ledger.json",
                                               dry_run=True)
                        name = "campaign2_factor_ledger.json"
                    if args.campaign == "batches":
                        result = replay_batches(root, original)
                    else:
                        result = compare(json.loads((original / "reports" / name).read_bytes()), rebuilt)
                print(json.dumps(result), flush=True)
            except Exception as exc:
                print("Replay stopped:", type(exc).__name__, str(exc), file=sys.stderr, flush=True)
                os._exit(1)
            os._exit(0)
        _, status = os.waitpid(child, 0)
        if os.waitstatus_to_exitcode(status):
            raise SystemExit(1)


if __name__ == "__main__":
    main()
