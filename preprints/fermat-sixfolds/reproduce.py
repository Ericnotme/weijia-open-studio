#!/usr/bin/env python3
"""Run finite checks locally. Optionally compile the manuscript with pdfLaTeX."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def run_script(*args):
    print('\n>>>', ' '.join(map(str, args)), flush=True)
    subprocess.run([sys.executable, '-B', '-I', '-O', *args], cwd=ROOT, check=True)


def check_hashes():
    manifest = (ROOT / 'SHA256SUMS').read_text(encoding='utf8').splitlines()
    for line in manifest:
        expected, name = line.split('  ', 1)
        if sha256((ROOT / name).read_bytes()).hexdigest() != expected:
            sys.exit(f'SHA-256 mismatch in {name}. Use an unmodified copy.')
    print(f'PASS: {len(manifest)} file checksums.')


def check_lean(executable):
    lean = shutil.which(executable)
    if not lean:
        sys.exit('No Lean executable found. Pass --lean /path/to/lean or install Lean 4.20.0.')
    lean = str(Path(lean).absolute())
    subprocess.run([lean, '--version'], cwd=ROOT, check=True)
    for name in ('Cells', 'Residual', 'Words'):
        print('Checking', name, flush=True)
        subprocess.run([lean, str(ROOT / 'proofs' / (name + '.lean'))], cwd=ROOT, check=True)


def build_pdf():
    if not shutil.which('pdflatex'):
        sys.exit('Install pdfLaTeX and the packages listed in paper.tex to use --pdf.')
    stamp = int(datetime(2026, 12, 21, tzinfo=timezone.utc).timestamp())
    env = dict(os.environ, SOURCE_DATE_EPOCH=str(stamp), FORCE_SOURCE_DATE='1', TZ='UTC')
    with tempfile.TemporaryDirectory() as out:
        for _ in range(3):
            job = subprocess.run(['pdflatex', '-halt-on-error', '-no-shell-escape',
                                  '-interaction=nonstopmode', '-output-directory=' + out,
                                  'paper.tex'], cwd=ROOT, env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if job.returncode:
                sys.exit(job.stdout.decode(errors='replace')[-4000:])
        log = (Path(out) / 'paper.log').read_text(errors='replace')
        bad = ['Overfull', 'undefined references', 'LaTeX Warning: Citation',
               'multiply defined', 'LaTeX Error', 'Missing character']
        if any(s in log for s in bad):
            sys.exit('\n'.join(line for line in log.splitlines() if any(s in line for s in bad)))
        pdf = (Path(out) / 'paper.pdf').read_bytes()
        (ROOT / 'paper.pdf').write_bytes(pdf)
        print('Built paper.pdf   SHA-256', sha256(pdf).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lean', nargs='?', const='lean', metavar='PATH',
                        help='also check three Lean files (optional compiler path)')
    parser.add_argument('--quick', action='store_true', help='omit the finite sweep through 420')
    parser.add_argument('--pdf', action='store_true', help='also rebuild paper.pdf')
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        sys.exit('Use Python 3.10 or later.')
    check_hashes()
    run_script('verify.py')
    run_script('tables.py', '--check')
    run_script('check_certificate.py', *sorted((ROOT / 'examples').glob('*.json')))
    run_script('check_lengths.py')
    run_script('check_layers.py')
    run_script('tests.py')
    if not args.quick:
        run_script('check_range.py')
    if args.lean:
        check_lean(args.lean)
    if args.pdf:
        build_pdf()
    print('PASS: requested finite checks completed. No geometric proof has been verified by code.')


if __name__ == '__main__':
    main()
