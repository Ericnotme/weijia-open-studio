"""Run the six standard-library checks in Note XI and audit the release.

Pass --lean /path/to/lean to include the Lean file. No network access,
compiler downloads or package installation are performed by this script.
"""
import argparse
import difflib
import os
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
PROGRAMS=['lattices', 'partitions', 'six', 'minors', 'octets', 'images']
REPORTS={'Distances':{'Distances.'+s for s in ('edge', 'balanced', 'swap_step',
             'blue', 'red_expansion', 'branch', 'red', 'spacing')}}


def manifest():
    path=ROOT/'SHA256SUMS'
    if not path.is_file():
        print('No release manifest in this directory. Skipping digest check.')
        return
    seen=set()
    for line in path.read_text(encoding='utf-8').splitlines():
        digest,relative=line.split('  ',1)
        target=(ROOT/relative).resolve()
        if ROOT not in target.parents or relative in seen:
            raise ValueError(relative)
        if sha256(target.read_bytes()).hexdigest()!=digest:
            raise ValueError('Digest mismatch for '+relative)
        seen.add(relative)
    needed={'checks/'+n+'.py' for n in PROGRAMS+['verify']}
    needed.update({'proofs/'+n+'.lean' for n in REPORTS})
    assert needed.issubset(seen)
    print('Manifest: %d SHA-256 digests match.'%len(seen))


def compiler(lean):
    print(subprocess.check_output([lean,'--version'],text=True).strip())
    for name,expect in REPORTS.items():
        source=ROOT/'proofs'/(name+'.lean')
        data=source.read_text(encoding='utf-8')
        assert not re.search(r'\b(sorry|admit|axiom|unsafe)\b',data)
        assert re.findall(r'^import\s+(\S+)',data,re.M)==['Init']
        out=subprocess.check_output([lean,str(source)],text=True,cwd=ROOT)
        assert all(needle not in out for needle in ('sorryAx','error:','warning:'))
        names=set()
        for symbol,assumptions in re.findall(
                r"'(\w+\.\w+)' depends on axioms: \[([^\]]+)\]",out):
            assert set(assumptions.split(', '))<={'propext','Quot.sound','Classical.choice'}
            names.add(symbol)
        assert names==expect,(name,names)
        print(out.strip())


if __name__=='__main__':
    if not __debug__ or os.environ.get('PYTHONOPTIMIZE','0') not in ('','0'):
        raise SystemExit('Run without optimization to enable the checks.')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lean',metavar='PATH',help='optional local Lean compiler (tested with 4.20.0)')
    opts=parser.parse_args()
    manifest()
    sys.stdout.flush()
    reports=[]
    for prog in PROGRAMS:
        result=subprocess.check_output([sys.executable,'-B',str(ROOT/'checks'/(prog+'.py'))],
                                       cwd=ROOT, text=True)
        reports.append(result)
        print(result,end='',flush=True)
    expected=(ROOT/'checks'/'expected.txt').read_text(encoding='utf-8')
    actual=''.join(reports)
    if expected!=actual:
        sys.stderr.writelines(difflib.unified_diff(
            expected.splitlines(keepends=True),actual.splitlines(keepends=True),
            fromfile='expected.txt',tofile='current output'))
        raise SystemExit('Test output differs from the reference. Check the Python version and results.')
    print('The six Python reports match the reference output.')
    if opts.lean:
        compiler(opts.lean)
    else:
        print('Lean skipped. Supply --lean PATH to include the arithmetic proofs.')
    print('All requested checks passed. Geometry and novelty require independent review.')
