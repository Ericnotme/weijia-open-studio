"""Run the finite checks, regenerate both CSVs in memory, and audit TeX tables.

Pass --lean /path/to/lean to check both arithmetic and group-theoretic files.
No files are downloaded. Standard library only.
"""
import argparse
import csv
from math import prod
import hashlib
import io
from pathlib import Path
import re
import subprocess
import sys

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'checks'


def execute(name,*args):
    return subprocess.run([sys.executable,'-B',str(HERE/(name+'.py')),*args],
                          cwd=ROOT,text=True,stdout=subprocess.PIPE,check=True).stdout


def regenerate(script,filename):
    data=execute(script,'--csv')
    assert data==(HERE/filename).read_text(encoding='utf-8'),filename
    return [tuple(map(int,row)) for row in list(csv.reader(io.StringIO(data)))[1:]]


def check_tables():
    first=regenerate('levels','rank22.csv')
    second=regenerate('band','determinant-ranks.csv')
    assert len(first)==252 and len(second)==sum(k+1 for k in range(3,22))-3

    def rows(name):
        source=(ROOT/'papers'/(name+'.tex')).read_text(encoding='utf-8')
        found=[]
        tables=re.findall(r'\\begin\{tabular\*?\}(.*?)\\end\{tabular\*?\}',source,re.S)
        for line in '\n'.join(tables).splitlines():
            line=line.strip().replace(r'\,','').replace(' ','')
            if re.fullmatch(r'[0-9]+(?:&[0-9]+)+\\\\',line):
                found.append(tuple(map(int,line[:-2].split('&'))))
        return found,source

    table,_=rows('hodge-powers')
    assert len(table)==8 and len(set(r[0] for r in table))==8
    for row in table:
        n,dim,rank,a,prev,now,m,*_=first[row[0]-2]
        assert (n,dim,a,prev,now,m)==row
    assert [v[0] for v in first if v[5]>v[4]]==[
        4,5,7,8,9,12,13,14,18,19,20,31,32,33,34,35]

    table,source=rows('determinant-transfer')
    assert len(table)==8 and len(set(r[0] for r in table))==8
    for row in table:
        assert (21,1,*row,row[0]-231) in second, row
    # Read the complete displayed list of binary repeat thresholds.
    array=source.split(r'\begin{gathered}',1)[1].split(r'\end{gathered}',1)[0]
    values=list(map(int,re.findall(r'\d+',array)))
    increments=sorted([2*i for i in range(1,50)]+[4*i+2 for i in range(50)])
    assert values==[sum(increments[:k]) for k in range(3,22)]
    # Compare all rows of the Kummer theorem and the six-slot identity.
    table,source=rows('kummer-cycle')
    assert table==[(1,5,15,20),(2,4,10,13),(3,3,6,7)]
    for b,r,start,end in table:
        assert b+r==6 and start==r*(r+1)//2
        assert end==max(s[2] for s in second if s[0]==r)
    items=re.findall(r'\\\((\d\d)\\,(\d\d)\\,(\d\d)\\\)&(-?\d+)',source)
    assert len(items)==15
    import kummer
    check=kummer.wedge_coefficients()
    found=set()
    for *pairs,entry in items:
        m=tuple(tuple(int(x)-1 for x in pair) for pair in pairs)
        found.add(m)
        key=[None]*6
        for i,(a,b) in enumerate(m):
            key[a],key[b]=i,5-i
        expected=(2*check[tuple(key)]+kummer.sign(key))*prod(
            kummer.pairing(key[a],key[b]) for a,b in m)
        assert int(entry)==expected, (pairs,entry,expected)
    assert found==set(kummer.matchings(kummer.FIRST))
    print('Tables: both CSVs regenerated exactly. The TeX tables and repeat list agree.')


def check_lean(path):
    proof=ROOT/'proofs'/'Levels.lean'
    assert not re.search(r'\b(sorry|admit|axiom|unsafe)\b',proof.read_text(encoding='utf-8'))
    print(subprocess.check_output([path,'--version'],text=True).strip())
    out=subprocess.check_output([path,str(proof)],text=True,cwd=ROOT)
    assert 'sorryAx' not in out and 'error:' not in out
    reports=re.findall(r"'K3Levels\.(\w+)' depends on axioms: \[([^\]]*)\]",out)
    assert set(x[0] for x in reports)=={
        'min_cost','tangent_eq','exact_cost','all_budget','inside_iff','exact_window'}
    assert all(set(xs.split(', '))<={'propext','Quot.sound','Classical.choice'}
               for _,xs in reports)
    print(out.strip())
    proof=ROOT/'proofs'/'KummerSigns.lean'
    assert not re.search(r'\b(sorry|admit|axiom|unsafe)\b',proof.read_text(encoding='utf-8'))
    out=subprocess.check_output([path,str(proof)],text=True,cwd=ROOT)
    assert 'sorryAx' not in out and 'error:' not in out and 'warning:' not in out
    for name in ('fibre_iff','distinct'):
        assert f"'KummerSigns.{name}' does not depend on any axioms" in out
    print(out.strip())


def manifest():
    sums=ROOT/'SHA256SUMS'
    if not sums.is_file():
        print('No release manifest present. Skipping checksums.')
        return
    items=sums.read_text(encoding='utf-8').splitlines()
    for item in items:
        expected,name=item.split('  ',1)
        target=(ROOT/name).resolve()
        assert ROOT in target.parents
        assert hashlib.sha256(target.read_bytes()).hexdigest()==expected,name
    print(f'Manifest: {len(items)} SHA-256 digests match.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    args=argparse.ArgumentParser()
    args.add_argument('--lean',metavar='PATH',help='also run a local Lean compiler')
    opts=args.parse_args()
    for script in ['levels','loops','lattice','determinant','band','kummer','extra_slot','residues']:
        print(execute(script).strip(),flush=True)
    check_tables()
    if opts.lean:
        check_lean(opts.lean)
    else:
        print('Lean skipped. Supply --lean PATH for both formal checks.')
    manifest()
    print('Requested checks passed. The geometric arguments still require review.')
