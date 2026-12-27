"""Reproduce the arithmetic checks for the appendix to Note XII.

Requires the sibling directories checks, papers, and addendum.
Third-party Python packages are unnecessary.
"""
import argparse
import difflib
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
QUICK = [
    ("counts", []),
    ("regression", []),
    ("supports", []),
    ("matrices", []),
    ("matching", []),
    ("residues", []),
    ("residues", ["--ring"]),
    ("images", []),
    ("functionals", []),
    ("stress", []),
]
EXTENDED = [
    ("matching", ["--twelve"]),
    ("supports", ["--matrices"]),
    ("matrices", ["--cuts"]),
    ("matrices", ["--other-primes"]),
    ("functionals", ["--larger"]),
    ("matching", ["--exact"]),
]
CONSTRUCTION = [
    ("generators", []),
    ("images", ["--lifts"]),
    ("residues", ["--fourteen"]),
]
PROOFS = {"Counts": ("RingCounts", 20)}
REQUIRED = {
    "Counts.lean",
    "counts.py",
    "regression.py",
    "supports.py",
    "matrices.py",
    "matching.py",
    "functionals.py",
    "families.py",
    "profiles.json",
    "generators.json",
    "residues.py",
    "generators.py",
    "images.py",
    "stress.py",
    "construction.txt",
    "verify.py",
    "expected.txt",
    "extended.txt",
    "rings.tex",
    "rings.pdf",
    "guide-zh.html",
    "README.md",
}
SHARED = {
    "checks/" + name + ".py"
    for name in ["coupled", "marks", "determinants", "lie", "lattice", "precision", "indices"]
}
SHARED.add("papers/layout.tex")
ADDENDUM = {"branches.py", "nested.py", "certificate.py", "cycles.py", "audit.py"}


def manifest(folder, needed):
    items = set()
    for line in (folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        assert name not in items
        items.add(name)
        path = (folder / name).resolve()
        assert folder in path.parents and path.is_file(), name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, name
    assert needed <= items, needed - items
    print("Checked", len(items), "files in", folder.name, flush=True)


def arithmetic(compiler):
    print(subprocess.check_output([compiler, "--version"], text=True).strip())
    for base, (space, count) in PROOFS.items():
        script = ROOT / (base + ".lean")
        src = script.read_text(encoding="utf-8")
        assert not re.search(r"\b(sorry|admit|unsafe|axiom|native_decide)\b", src)
        assert re.findall(r"^import\s+(\S+)", src, re.M) == ["Init"]
        names = {space + "." + x for x in re.findall(r"^theorem (\w+)", src, re.M)}
        assert len(names) == count
        log = subprocess.check_output([compiler, str(script)], text=True)
        assert not any(x in log for x in ("warning:", "error:", "sorryAx"))
        checked = set(re.findall(r"'(\w+\.\w+)' does not depend on any axioms", log))
        for name, ax in re.findall(r"'(\w+\.\w+)' depends on axioms: \[([^\]]+)\]", log):
            assert set(ax.split(", ")) <= {"propext", "Quot.sound", "Classical.choice"}
            checked.add(name)
        assert checked == names
        print(log.strip(), flush=True)


def invoke(script, args):
    return subprocess.check_output(
        [sys.executable, "-B", str(ROOT / (script + ".py"))] + args, cwd=ROOT, text=True
    )


def compare(jobs, filename):
    actual = ""
    for name, args in jobs:
        print("Running", name + ".py", " ".join(args), flush=True)
        report = invoke(name, args)
        print(report, end="", flush=True)
        actual += report
    expected = (ROOT / filename).read_text(encoding="utf-8")
    if expected != actual:
        sys.stderr.writelines(
            difflib.unified_diff(
                expected.splitlines(keepends=True),
                actual.splitlines(keepends=True),
                fromfile=filename,
                tofile="run",
            )
        )
        raise SystemExit("Calculation differs from the recorded output.")
    print(len(jobs), "reports agree with", filename, flush=True)


if __name__ == "__main__":
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE", "") not in ("", "0"):
        raise SystemExit("Run with assertions enabled.")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--extended", action="store_true", help="Include slower matrix reductions.")
    ap.add_argument("--lean", metavar="PATH", help="Optional compiler, tested with Lean 4.20.0.")
    args = ap.parse_args()
    manifest(ROOT.parent, SHARED)
    manifest(ROOT.parent / "addendum", ADDENDUM)
    manifest(ROOT, REQUIRED)
    if args.lean:
        arithmetic(args.lean)
    else:
        print("No Lean compiler requested.")
    compare(QUICK, "expected.txt")
    generated = invoke("supports", ["--emit"])
    assert generated == (ROOT / "profiles.json").read_text(encoding="utf-8")
    print("All supports and both lists of invariant factors reproduced.", flush=True)
    if args.extended:
        compare(CONSTRUCTION, "construction.txt")
        compare(EXTENDED, "extended.txt")
    print("All requested checks passed. These tests cover only parts of the argument.")
