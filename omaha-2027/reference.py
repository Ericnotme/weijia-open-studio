"""Independent decimal-arithmetic reference for the 2027 Omaha portfolio."""
import json
import sys
from decimal import Decimal as D, getcontext
from fractions import Fraction
from pathlib import Path

getcontext().prec = 40
data = json.loads(Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name('inputs.json')).read_text(), parse_float=D)
assert data['date']=='2026-11-30'
groups = {}
for firm in data['firms']:
    assert [r['year'] for r in firm['rows']]==[2023,2024,2025]
    groups.setdefault(firm['group'],{})[firm['ticker']]=firm
assert len(groups)==4 and all(len(g)==3 for g in groups.values())

def metrics(firm, exclude):
    rows=[r for r in firm['rows'] if r['year']!=exclude]
    def average(key):
        return sum(D(r['cfo']-r['capex'])/r[key] for r in rows)/len(rows)
    def sales(r):
        return D(r['revenue'])/r['diluted_m']
    ratio=sales(rows[-1])/sales(rows[0])
    growth=(ratio.sqrt() if rows[-1]['year']-rows[0]['year']==2 else ratio)-1
    return tuple(round(x,12) for x in [average('diluted_m')/firm['price'],average('revenue'),growth])

weights={}
for label,pool in groups.items():
    table={t:[] for t in pool}
    top=set()
    for exclude in (None,2023,2024,2025):
        features={k:metrics(v,exclude) for k,v in pool.items()}
        for k in pool:
            score=0
            for i,wt in enumerate((50,30,20)):
                col=sorted(v[i] for v in features.values())
                ranks=[j for j,x in enumerate(col) if x==features[k][i]]
                score+=wt*sum(ranks)/(2*len(ranks))
            table[k].append(score)
        top.update(k for k in pool if table[k][-1]==max(v[-1] for v in table.values()))
    for k in pool:
        weights[k]=Fraction(int(k in top),4) if len(top)==1 else Fraction(1,12)
    print(label,table,top)
print('Weights', {k:str(v) for k,v in weights.items() if v})
assert sum(weights.values())==1
book = json.loads(Path(__file__).with_name('lock.json').read_text())['books']['omaha']
if any(abs(float(v)-book[t])>1e-12 for t,v in weights.items()):
    raise ValueError('Independent weight mismatch')
