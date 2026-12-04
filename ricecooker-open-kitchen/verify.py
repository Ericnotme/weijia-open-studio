from pathlib import Path
from decimal import Decimal as D
import csv
root=Path(__file__).resolve().parent/'data'
def rows(name):
    with (root/name).open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))
m=rows('2022-monthly.csv')
fields=['realized_gross_usdt','commission_usdt','recorded_funding_usdt','recorded_net_realized_usdt','recorded_commission_bnb']
s=[sum((D(r[k]) for r in m if r[k]),D(0)) for k in fields]
assert s==list(map(D,['24347.93307895','-18031.23353285','-64.83289077','6251.86665533','-15.50129162'])),s
for r in m:
    if r['pnl_records_present']=='true':
        assert sum(map(D,(r[k] for k in fields[:3])))==D(r[fields[3]])
    else: assert all(not r[k] for k in fields)
assert [r['month'] for r in m if r['pnl_records_present']=='false']==['2022-09','2022-10']
d=rows('2022-daily.csv')
assert len(d)==120 and len({r['date_utc8'] for r in d})==120
cum=D(0)
for r in m:
    if r['pnl_records_present']=='true':
        cum+=D(r[fields[3]])
        last=[a for a in d if a['date_utc8'].startswith(r['month'])][-1]
        assert abs(D(last['cumulative_recorded_net_realized_usdt'])-cum)<=D('0.005')
fam=rows('research-families.csv')
assert tuple(sum(int(r[k]) for r in fam) for k in ('configs','pass_candidate','kill'))==(44,2,42)
h=rows('holdout-periods.csv')
for name,n,expected in [('AUTO_R3_F09_336h',3,D('571.36')),('B7_2',8,D('-438.34'))]:
    values=[D(r['net_bp_report_rounded']) for r in h if r['strategy']==name]
    assert len(values)==n and abs(sum(values)-expected)<=D('0.04')
print('PASS: public aggregate arithmetic, daily/monthly reconciliation, candidate counts and rounded holdout sums. No source-level or strategy replication claimed.')
