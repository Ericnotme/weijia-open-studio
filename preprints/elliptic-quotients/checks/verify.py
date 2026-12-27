"""Run the standard-library checks in Note XII and audit the release.

Pass --lean /path/to/lean to include the two Lean files. No network access,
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
PROGRAMS=['example', 'coupled', 'interpolation', 'inverse', 'walls', 'detectors', 'growth', 'restriction', 'precision', 'indices']
REPORTS={
    'Bounds': {'Bounds.'+s for s in (
        'interval', 'inverse', 'full_upper', 'full_lower', 'joined_upper',
        'small_column', 'support', 'split_tests', 'removal_wedge',
        'addition_wedge', 'high_open', 'wall', 'windows', 'large_primes',
        'growth_margin')},
    'Scans': {'Scans.'+s for s in (
        'monotone_step', 'dominates', 'covers', 'stuck', 'high_progress',
        'low_progress')},
}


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
    needed.update({'checks/'+n for n in ('lattice.py','marks.py','determinants.py',
                                           'expected.txt','extended.txt','dyadic.txt')})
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
    parser.add_argument('--extended',action='store_true',
                        help='also run 482 extra Smith tests and all eleven cuts on twelve labels')
    parser.add_argument('--dyadic',action='store_true',
                        help='also test twelve labels at 2 using large integers (slow)')
    opts=parser.parse_args()
    manifest()
    sys.stdout.flush()
    reports=[]
    commands=[(prog,[]) for prog in PROGRAMS]
    expected=(ROOT/'checks'/'expected.txt').read_text(encoding='utf-8')
    if opts.extended:
        commands.extend([('indices',['--extra-only']), ('restriction',['--cuts'])])
        expected+=(ROOT/'checks'/'extended.txt').read_text(encoding='utf-8')
    if opts.dyadic:
        commands.append(('restriction',['--dyadic']))
        expected+=(ROOT/'checks'/'dyadic.txt').read_text(encoding='utf-8')
    for prog,options in commands:
        result=subprocess.check_output([sys.executable,'-B',str(ROOT/'checks'/(prog+'.py'))]+options,
                                       cwd=ROOT,text=True)
        reports.append(result)
        print(result,end='',flush=True)
    actual=''.join(reports)
    if expected!=actual:
        sys.stderr.writelines(difflib.unified_diff(
            expected.splitlines(keepends=True),actual.splitlines(keepends=True),
            fromfile='reference output',tofile='current output'))
        raise SystemExit('Test output differs from the reference. Check the Python version and results.')
    print('All %d Python reports match the reference output.'%len(reports))
    if opts.lean:
        compiler(opts.lean)
    else:
        print('Lean skipped. Supply --lean PATH to include the arithmetic proofs.')
    print('All requested checks passed. Geometry and novelty require independent review.')
