#!/usr/bin/env python3
"""Round 3, frozen positioning factors C61-C90. No sealed data or network."""
import argparse, bisect, csv, functools, hashlib, json, math, random, statistics, sys, time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'round2'))
import runner_v2 as base
old=base.old
H=old.HOUR_MS; DAY=24*H; NAN=float('nan'); HS=old.HORIZONS
US=('M01_CORE15','M02_TOP10','M03_TOP15','M04_TOP20','M05_ALL30')
FIELDS=('count_toptrader_ls','sum_toptrader_ls','count_global_ls','sum_taker_ls_vol','sum_open_interest')
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def av(x):return base.avg(list(x))
def sub(x,y):return [a-b for a,b in zip(x,y)]
def diff(x):return sub(x[1:],x[:-1])
def ch(x,n):return x[-1]-x[-1-n]
def mean7(x):return av(x[-7:])
def read_positioning(root,manifest):
    assert digest(manifest)=='922798ef9d22d8a491f58176a3f864da235119742d85ef4e329eaf6d1e5d79a6'
    result={}
    for line in manifest.read_text().splitlines():
        sha,rel=line.split('  ',1);p=root/rel
        assert rel.startswith('data/batch12_blueocean/binance_metrics_1d/') and '..' not in Path(rel).parts
        assert digest(p)==sha
        times=[];values=[]
        with p.open() as fh:
            for r in csv.DictReader(fh):
                t=int(r['ts_ms'])
                if t>=old.END_TS:continue
                assert not times or t>times[-1]
                # Invalid source rows stay in the calendar but are not eligible.
                a=[old.safe_float(r[k]) for k in FIELDS]
                v=tuple(math.log(x) for x in a) if all(math.isfinite(x) and x>0 for x in a) else None
                times.append(t);values.append(v)
        result[p.stem]=(times,values)
    assert len(result)==30
    return result

def price_at(s,t):
    # Latest fully closed 1h bar at or before metric timestamp.
    i=(t-old.START_TS)//H-1
    if not 0<=i<old.N or not s.present[i]:return NAN
    c=s.data['close'][i];return c if math.isfinite(c) and c>0 else NAN

def scores(ts,vs,cutoff,s):
    j=bisect.bisect_right(ts,cutoff)-1
    if j<30 or cutoff-ts[j]>DAY:return None
    tt=ts[j-30:j+1];vv=vs[j-30:j+1]
    # Consecutive UTC calendar days, not a fictitious fixed publication minute.
    if any(b//DAY-a//DAY!=1 for a,b in zip(tt,tt[1:])) or any(v is None for v in vv):return None
    A,P,G,T,O=map(list,zip(*vv));dO=diff(O[-30:]);dG=diff(G[-30:]);dT=diff(T[-30:]);PA=sub(P,A);PG=sub(P,G);AG=sub(A,G)
    p1=price_at(s,tt[-1]);p0=price_at(s,tt[-8]);pr=math.log(p1/p0) if math.isfinite(p1) and math.isfinite(p0) and min(p1,p0)>0 else NAN
    v=[-ch(O,7),-ch(O,30),-(mean7(O)-av(O[-30:-7])),-base.sd(dO),-av([x>0 for x in dO]),-ch(O,7)*max(0,pr) if math.isfinite(pr) else NAN,
       -mean7(A),-ch(A,7),-(A[-1]-av(A[-30:])),-base.sd(A[-30:]),-mean7(AG),-ch(AG,7),
       mean7(PA),ch(PA,7),mean7(PG),ch(PG,7),-base.sd(PA[-30:]),-av([abs(x) for x in PA[-30:]]),
       -mean7(G),-ch(G,7),-(G[-1]-av(G[-30:])),-av([x>0 for x in G[-30:]]),-old.corr(dO,dG),-av([max(0,x)*max(0,y) for x,y in zip(G[-29:],dO)]),
       mean7(sub(T,G)),-ch(T,7),-old.corr(dO,dT),mean7(sub(P,T)),-mean7(T)*max(0,ch(O,7)),-av([x for x,y in zip(T[-29:],dO) if y<0])]
    assert len(v)==30
    return v

def snapshot(i,series,positioning,lag):
    cutoff=old.START_TS+(i+1)*H-1-lag*H;btc=series['BTCUSDT'];sc={};bs={};vol={};liquidity={}
    for sym,(ts,vs) in positioning.items():
        s=series.get(sym)
        if s is None or s.continuous[i]<old.MIN_HISTORY or not old.funding_window(s,old.START_TS+(i+1)*H-1)[3]:continue
        b,v=old.beta_and_vol(s,btc,i)
        if not math.isfinite(b) or not math.isfinite(v):continue
        q=math.fsum(s.data['quote_volume'][i-719:i+1]);x=scores(ts,vs,cutoff,s)
        if x is None or not math.isfinite(q):continue
        sc[sym]=x;bs[sym]=b;vol[sym]=max(1e-8,v);liquidity[sym]=q
    ordered=sorted(sc,key=lambda k:(-liquidity[k],k));us={US[0]:[k for k in old.CORE15 if k in sc],US[1]:ordered[:10],US[2]:ordered[:15],US[3]:ordered[:20],US[4]:ordered}
    # BTC hedge has beta 1 by definition; portfolio weights use the registered Round 2 mapper.
    return {'scores':sc,'betas':bs,'vols':vol,'universes':us}

@functools.lru_cache(maxsize=32)
def draws(n,b,starts):
    rng=random.Random(532);k=(n+b-1)//b
    return [tuple(rng.randrange(len(starts)) for _ in range(k)) for _ in range(20000)]
def bootstrap(ps,h):
    n=len(ps);b={168:4,240:3,336:2}[h]
    if n<b:return NAN,NAN,1.0
    v=[p['net7'] for p in ps];starts=tuple(i for i in range(n-b+1) if all(ps[j+1]['entry_ts']-ps[j]['entry_ts']==h*H for j in range(i,i+b-1)))
    if not starts:return NAN,NAN,1.0
    sums=[math.fsum(v[i:i+b]) for i in starts];rem=n-(math.ceil(n/b)-1)*b;tails=[math.fsum(v[i:i+rem]) for i in starts];observed=av(v);means=[];exceed=0
    for j,row in enumerate(draws(n,b,starts)):
        m=(sum(sums[k] for k in row[:-1])+tails[row[-1]])/n
        if j<2000:means.append(m)
        if m-observed>=observed:exceed+=1
    means.sort();return means[int(.025*1999)],means[int(.975*1999)],(exceed+1)/20001

def summarize(rows,k,tag):
    ok=[r[k] for r in rows if r[k]['status']=='OK']
    return {'registered':len(rows),'valid':len(ok),'degraded':sum(r[k]['status']=='DEGRADED' for r in rows),'inconclusive':sum(r[k]['status']=='INCONCLUSIVE' for r in rows),'positive':sum(r['net']>0 for r in ok),'ci_positive':sum(r['ci_low']>0 for r in ok),'raw_p_lt_05':sum(r['p']<.05 for r in ok),'q_min':min(r[k][tag] for r in rows),'q_pass':sum(r[k][tag]<=.10 for r in rows),'BY_pass':sum(r[k][tag+'_BY']<=.10 for r in rows)}
def main():
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--source-manifest',type=Path,required=True);p.add_argument('--metrics-manifest',type=Path,required=True);p.add_argument('--old-results',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    # Exact historical inputs and parent implementation; nothing outside allowlist.
    assert digest(Path(base.__file__))=='84e5ec8a064a78b6e8411cf35404bacf87bba72e7f924e30372a1a03755d1154'
    assert digest(Path(old.__file__))=='4c5c073c936578a19ba6eb639772887fba52ca862a41bbd351f476949124a99c'
    start=time.time();sm=base.read_manifest(a.data,a.source_manifest);pos=read_positioning(a.data,a.metrics_manifest)
    series=old.load_universe(a.data);norm=base.normalize_funding(series);base.bootstrap=bootstrap
    calendars={h:[(old.START_TS+(i+1)*H,old.START_TS+(i+1+h)*H) for i in range(old.MIN_HISTORY-1,old.N-h-2+1,h)] for h in HS}
    indices=sorted(set((e-old.START_TS)//H-1 for cal in calendars.values() for e,_ in cal));marks={h:[{k:base.outcome(s,(e-old.START_TS)//H,(x-old.START_TS)//H) for k,s in series.items()} for e,x in cal] for h,cal in calendars.items()}
    rows_by_lag={};coverage={};out=a.out;out.mkdir(parents=True,exist_ok=True)
    for lag in (24,72):
        snaps={i:snapshot(i,series,pos,lag) for i in indices};coverage[str(lag)]={'signal_snapshots':len(indices),'min_eligible':min(len(s['scores']) for s in snaps.values()),'max_eligible':max(len(s['scores']) for s in snaps.values()),'snapshots_below_8':sum(len(s['scores'])<8 for s in snaps.values())}
        rows=[]
        for h,cal in calendars.items():
            ss=[snaps[(e-old.START_TS)//H-1] for e,_ in cal]
            for f in range(30):
                for u in US:
                    w=[base.weights_from_ranks(s,base.score_ranks(s,f,u)) for s in ss];ps,fail=base.simulate(w,marks[h],cal)
                    r=base.evaluate(f'C{f+61}_H{h}_{u}',h,u,ps,fail);del r['periods'];rows.append(r)
            print('lag',lag,'tested',len(rows),flush=True)
        rows.sort(key=lambda r:r['test_id']);assert len(rows)==len({r['test_id'] for r in rows})==450
        for k in ('d','v'):base.adjust(rows,k,'q_round')
        rows_by_lag[lag]=rows
    with a.old_results.open() as fh:legacy=list(csv.DictReader(fh))
    assert len(legacy)==900 and len({r['test_id'] for r in legacy})==900
    p24=rows_by_lag[24];p72=rows_by_lag[72];assert [r['test_id'] for r in p24]==[r['test_id'] for r in p72]
    oldps=[{'test_id':r['test_id'],'d':{'p':float(r['d_p'])},'v':{'p':float(r['v_p'])}} for r in legacy]
    joint=oldps+p24
    for k in ('d','v'):base.adjust(joint,k,'q')
    for x,y in zip(p24,p72):
        x['stage_candidate']=base.gate(x,'q') and all(y[k]['status']=='OK' and y[k]['active_n']>=30 and y[k]['net']>0 for k in ('d','v'))
    # Export complete rows for both lags, preserving failures and all diagnostics.
    fields=('status','n','active_n','net','ci_low','ci_high','p','q','q_BY','q_round','q_round_BY','sharpe','dd','beta','stress','gross','funding','cost','avg_turnover','top2')
    cols=['test_id','lag_hours','horizon','universe','stage_candidate','full_dd','negative_years','degraded_at']+[k+'_'+f for k in ('d','v') for f in fields]
    with (out/'results.csv').open('w',newline='') as fh:
        w=csv.DictWriter(fh,cols);w.writeheader()
        for lag,rows in rows_by_lag.items():
            for r in rows:
                flat={k:r.get(k,'') for k in ('test_id','horizon','universe','full_dd','negative_years','degraded_at','stage_candidate')};flat['lag_hours']=lag
                for k in ('d','v'):
                    for f,v in r[k].items():
                        if f in fields:flat[k+'_'+f]=v
                w.writerow(flat)
    with (out/'cumulative_p_q.csv').open('w',newline='') as fh:
        w=csv.writer(fh);w.writerow(['test_id','d_p','d_q','d_q_BY','v_p','v_q','v_q_BY'])
        for r in joint:w.writerow([r['test_id']]+[r[k][f] for k in ('d','v') for f in ('p','q','q_BY')])
    summary={'primary_24h':{k:summarize(p24,k,'q_round') for k in ('d','v')},'lag_stress_72h':{k:summarize(p72,k,'q_round') for k in ('d','v')},'cumulative_1350':{k:{'q_min':min(r[k]['q'] for r in joint),'q_pass':sum(r[k]['q']<=.1 for r in joint),'BY_pass':sum(r[k]['q_BY']<=.1 for r in joint)} for k in ('d','v')},'stage_candidates':[r['test_id'] for r in p24 if r['stage_candidate']],'coverage':coverage,'funding_normalization':norm,'source_manifest_sha256':sm,'metrics_manifest_sha256':digest(a.metrics_manifest),'old_results_sha256':digest(a.old_results),'runner_sha256':digest(__file__),'sealed_holdout_read':False,'elapsed_seconds':time.time()-start}
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':main()
