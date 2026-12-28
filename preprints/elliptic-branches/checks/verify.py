"""Run the Note XIII tests with Python 3.10+ and its standard library."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

BASE = Path(__file__).resolve().parent.parent


def integrity():
    # Checks the published distribution against its manifest, not authorship.
    for row in (BASE/'SHA256SUMS').read_text('utf8').splitlines():
        digest, filename = row.split('  ', 1)
        obj = (BASE/filename).resolve()
        assert obj.is_relative_to(BASE) and obj.is_file(), filename
        assert sha256(obj.read_bytes()).hexdigest() == digest, filename


def components(extended):
    folder = BASE/'checks'
    names = ['crossing','layers','polynomial','minors','orders','stress']
    if extended:
        names += ['repartition','relabel']
    for name in names:
        extra = ['--extended'] if extended and name in ('orders','stress') else []
        yield '\n>> '+name+'.py'+(' --extended' if extra else '')+'\n'
        cmd = [sys.executable, '-I', '-B', '-c',
               "import runpy,sys; sys.path.insert(0, '.'); "
               "sys.argv=sys.argv[1:]; runpy.run_path(sys.argv[0],run_name='__main__')",
               name+'.py', *extra]
        yield subprocess.run(cmd,cwd=folder,check=True,stdout=subprocess.PIPE,
                             encoding='utf8').stdout
    yield '\nAll checks passed.\n'


def main():
    if sys.flags.optimize:
        raise SystemExit('Run without -O. Checks depend on assertions.')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--extended',action='store_true',help='all order and stress tests')
    p.add_argument('--lean',metavar='EXECUTABLE',help='also run Lean 4.20.0')
    p.add_argument('--audit',action='store_true',help='verify the manifest and compare transcripts')
    args = p.parse_args()
    if args.audit:
        integrity()
    report = ''
    for part in components(args.extended):
        print(part,end='',flush=True)
        report += part
    if args.audit:
        name = 'extended.txt' if args.extended else 'expected.txt'
        assert report == (BASE/'checks'/name).read_text('utf8'), name
        print('Manifest and Python report match.')
    if args.lean:
        checked = ''
        for src in ('Valuations.lean', 'Word.lean'):
            res = subprocess.run([args.lean,str(BASE/'proofs'/src)],check=True,
                                 stdout=subprocess.PIPE,encoding='utf8')
            print(res.stdout,end='')
            checked += res.stdout
        lines = checked.splitlines()
        assert len(lines) == 21 and 'sorryAx' not in checked
        assert all('depends on axioms:' in ln or 'does not depend on any axioms' in ln
                   for ln in lines)
        if args.audit:
            assert checked == (BASE/'proofs'/'expected.txt').read_text('utf8')
            print('Lean report matches.')


if __name__ == '__main__':
    main()
