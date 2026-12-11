"""Omaha 2027. Offline selection engine. Python 3.10+. No broker or network."""
from __future__ import annotations
from pathlib import Path
import argparse, hashlib, json, math
from statistics import fmean
from datetime import date

ROOT = Path(__file__).resolve().parent
GROUPS = (('MSFT','AAPL','GOOGL'), ('NVDA','AMD','TXN'), ('JNJ','LLY','ABBV'), ('KO','PG','COST'))
UNIVERSE = tuple(t for g in GROUPS for t in g)
ASSETS = UNIVERSE + ('BRK.B','SPY')
DATES = ('2027-01-04','2027-01-29','2027-02-26','2027-03-31','2027-04-30',
         '2027-05-28','2027-06-30','2027-07-30','2027-08-31','2027-09-30',
         '2027-10-29','2027-11-30','2027-12-31')
FEE_BPS = 10
VERSION = 'Omaha-27.1'
LOCKED = ['inputs.json','engine.py','ledger.py','PROTOCOL.md','legacy/PROTOCOL.md',
          'legacy/omaha.py','legacy/data/annual.csv','legacy/results/forecast_2027.json','legacy/settle.py']
def require(test, why):
    if not test:
        raise ValueError(why)
def encode(data):
    return json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False,sort_keys=True)+'\n'
def hash_bytes(x):
    return hashlib.sha256(x).hexdigest()
def filehash(p):
    return hash_bytes(p.read_bytes())
def read(path):
    def pairs(ps):
        require(len(ps)==len(dict(ps)), 'duplicate JSON key')
        return dict(ps)
    return json.loads(path.read_text(encoding='utf8'),object_pairs_hook=pairs)
def positive(x):
    return type(x) in (int,float) and math.isfinite(x) and x>0
def url(t):
    return 'https://stockanalysis.com/'+('etf' if t=='SPY' else 'stocks')+'/'+t.lower()+'/history/'
def load(data=None):
    obj=read(ROOT/'inputs.json') if data is None else data
    require(obj['date']=='2026-11-30','price date changed')
    firms=obj['firms']
    require(tuple(d['ticker'] for d in firms)==UNIVERSE,'universe changed')
    for f in firms:
        require(positive(f['price']) and f['price_source']==url(f['ticker']),'bad market input')
        require(f['source'].startswith('https://www.sec.gov/Archives/edgar/data/'),'SEC source')
        require([v['year'] for v in f['rows']]==[2023,2024,2025],'wrong financial years')
        for v in f['rows']:
            require(all(positive(v[k]) for k in ('revenue','diluted_m','cfo','capex')),'bad fundamental')
    return {d['ticker']:d for d in firms}
def features(row,drop=None):
    r=[v for v in row['rows'] if v['year']!=drop]
    cash=lambda v:v['cfo']-v['capex']
    per_share=lambda v:v['revenue']/v['diluted_m']
    return [round(val,12) for val in (
        fmean(cash(x)/x['diluted_m'] for x in r)/row['price'],
        fmean(cash(x)/x['revenue'] for x in r),
        (per_share(r[-1])/per_share(r[0]))**(1/(r[-1]['year']-r[0]['year']))-1)]
def race(group, firms, weights=(50,30,20)):
    scenarios=[]
    for drop in (None,2023,2024,2025):
        x={t:features(firms[t],drop) for t in group}
        pts={}
        for t in group:
            pts[t]=[w*sum((x[t][j]>x[p][j])+0.5*(x[t][j]==x[p][j]) for p in group if t!=p)/2
                    for j,w in enumerate(weights)]
        score={t:sum(v) for t,v in pts.items()}
        winners=[t for t in group if score[t]==max(score.values())]
        scenarios.append(dict(drop=drop,features=x,points=pts,score=score,leaders=winners))
    chosen=scenarios[0]['leaders']
    robust=chosen[0] if len(chosen)==1 and all(s['leaders']==chosen for s in scenarios) else None
    return dict(group=firms[group[0]]['group'],tickers=list(group),scenarios=scenarios,pick=robust)
def allocation(races):
    out={}
    for race_ in races:
        p=race_['pick']
        for t in race_['tickers']:
            out[t]=1/12 if not p else (0.25 if t==p else 0.0)
    require(math.isclose(math.fsum(out.values()),1) and max(out.values())<=0.25,'bad weights')
    return out
def plan(firms):
    races=[race(g,firms) for g in GROUPS]
    single=[dict(r,pick=r['scenarios'][0]['leaders'][0] if len(r['scenarios'][0]['leaders'])==1 else None) for r in races]
    books={'omaha':allocation(races),'equal':dict.fromkeys(UNIVERSE,1/12),
           'BRK.B':{'BRK.B':1},'SPY':{'SPY':1},'no_veto':allocation(single),
           'no_price':allocation([race(g,firms,(0,60,40)) for g in GROUPS])}
    return dict(races=races,books=books)
def founding():
    return dict(version=VERSION,sessions=list(DATES),entry_bps=FEE_BPS,
                hashes={fn:filehash(ROOT/fn) for fn in LOCKED},**plan(load()))
def verify():
    file=ROOT/'lock.json'
    require(file.read_bytes()==encode(founding()).encode(),'freeze mismatch, restore published commit')
    return read(file)
def print_report(p):
    for r in p['races']:
        print(r['group'],r['pick'] or 'PASS / equal')
        for t in r['tickers']:
            print(t,[s['score'][t] for s in r['scenarios']],f"{p['books']['omaha'][t]:.4%}")
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('command',choices=('plan','verify','freeze'),default='verify',nargs='?')
    cmd=parser.parse_args().command
    if cmd=='freeze':
        with (ROOT/'lock.json').open('x',encoding='utf8',newline='\n') as f:
            f.write(encode(founding()))
    print_report(plan(load()) if cmd=='plan' else verify())
