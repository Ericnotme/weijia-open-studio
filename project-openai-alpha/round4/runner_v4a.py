#!/usr/bin/env python3
"""Round 4a: cross-venue and premium information. No network, orders or sealed input."""
import argparse,csv,hashlib,json,math,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'round3'))
import fast_runner_v3 as fast
import runner_v3 as r3
base=r3.base;old=base.old;H=old.HOUR_MS;DAY=24*H;NAN=float('nan')
HASHES={'round2/runner_v2.py':'84e5ec8a064a78b6e8411cf35404bacf87bba72e7f924e30372a1a03755d1154','round2/legacy_v1.py':'4c5c073c936578a19ba6eb639772887fba52ca862a41bbd351f476949124a99c','round3/runner_v3.py':'8e1f1ce31cf5241940d5740f14fcffff0fee16b7e72a27ce8fdf36cd333b110b','round3/fast_runner_v3.py':'29ffe638df6354b0b63572af1d9cb9ad62b4885288f2eed5f06a2b8979eeb461'}
NEW_HASH='84a405a701c155e1c3131077eb82ee9173da100eae95d37f32cd24ca89ddf2be'
GROUPS={'fund':range(91,95),'price':range(95,99),'premium':range(99,102)}
VIEWS={'fund':('V01_CORE15',),'price':('V01_CORE15',),'premium':('P01_CORE15','P02_ALL30')}
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def av(a):return base.avg(list(a))
def file_rows(p):
    with p.open(newline='') as f:yield from csv.DictReader(f)
def verified_paths(root,manifest):
    assert digest(manifest)==NEW_HASH
    out=[]
    for line in manifest.read_text().splitlines():
        sha,rel=line.split('  ',1)
        assert '..' not in Path(rel).parts and rel.startswith(('data/exogenous/bybit_top15/','data/batch11_blueocean/premium_1d/','data/batch11_blueocean/coinm_basis_1d/','data/batch11_blueocean/spot_1d/'))
        p=root/rel;assert digest(p)==sha;out.append(p)
    assert len(out)==68
    return out

def put(d,k,v):
    if k in d:raise ValueError('duplicate source timestamp: '+str(k))
    d[k]=v

def funding(paths,series):
    out={}
    for p in paths:
        if p.parent.name!='funding':continue
        sym=p.stem.removesuffix('_funding');assert sym in old.CORE15
        s=series[sym];b={t:v for t,v,it in zip(s.funding_ts,s.funding_rate,s.funding_interval) if it==8 and t%(8*H)==0}
        d={};seen=set()
        for z in file_rows(p):
            t=int(z['settlement_ts_ms']);y=float(z['funding_rate']);it=int(float(z['funding_interval_hours']))
            if not old.START_TS<=t<old.END_TS:continue
            assert t not in seen;seen.add(t)
            if t%(8*H)==0 and it==8 and math.isfinite(y) and t in b:put(d,t,(b[t],y))
        out[sym]=d
    assert set(out)==set(old.CORE15);return out

def valid_bar(o,h,l,c,v,q):
    return all(math.isfinite(x) and x>0 for x in (o,h,l,c,v,q)) and l<=min(o,c)<=max(o,c)<=h and l*(1-1e-4)<=q/v<=h*(1+1e-4)

def price(paths,root):
    out={}
    for p in paths:
        if p.parent.name!='klines_4h':continue
        sym=p.stem.removesuffix('_4h');assert sym in old.CORE15
        b={}
        for phase in ('history_2023_2025','explore','val'):
            for f in sorted((root/'data'/phase/'universe_15/um_klines_1h'/sym).glob('*.csv')):
                for z in file_rows(f):
                    t=int(z['open_time']);end=int(z['close_time'])
                    if not old.START_TS<=t<old.END_TS:continue
                    o,h,l,c,v,q=[float(z[k]) for k in ('open','high','low','close','volume','quote_volume')]
                    put(b,t,c if t%H==0 and end==t+H-1 and valid_bar(o,h,l,c,v,q) else None)
        d={};seen=set()
        for z in file_rows(p):
            t=int(z['close_time_ms']);start=int(z['open_time_ms'])
            if not old.START_TS<t<old.END_TS:continue
            assert t not in seen;seen.add(t)
            o,h,l,c,v,q=[float(z[k]) for k in ('open','high','low','close','volume','turnover')]
            bb=[b.get(t-k*H) for k in (4,3,2,1)]
            if t%(4*H)==0 and t-start==4*H and valid_bar(o,h,l,c,v,q) and all(x is not None for x in bb):put(d,t,(math.log(bb[-1]),math.log(c)))
        out[sym]=d
    assert set(out)==set(old.CORE15);return out

def premium(paths):
    out={}
    for p in paths:
        if p.parent.name!='premium_1d':continue
        d={}
        for z in file_rows(p):
            t=int(z['open_time_ms'])+DAY
            if not old.START_TS<t<old.END_TS:continue
            o,h,l,c=[float(z[k]) for k in ('open','high','low','close')]
            put(d,t,(c,h-l) if t%DAY==0 and all(math.isfinite(x) for x in (o,h,l,c)) and l<=min(o,c)<=max(o,c)<=h else None)
        out[p.stem]=d
    assert len(out)==30;return out

def window(d,cut,step,n):
    end=cut//step*step;a=[d.get(end-j*step) for j in range(n-1,-1,-1)]
    return a if all(x is not None for x in a) else None

def scores(group,d,cut):
    step,n={'fund':(8*H,90),'price':(4*H,181),'premium':(DAY,31)}[group]
    a=window(d,cut,step,n)
    if a is None:return None
    x,y=map(list,zip(*a))
    if group=='fund':
        z=[b-c for b,c in zip(x,y)]
        return [-av(z[-21:]),-(av(z[-21:])-av(z[:-21])),-base.sd(z),-av([b*c<0 for b,c in zip(x,y)])]
    if group=='price':
        gap=[b-c for b,c in zip(x,y)];xb=r3.diff(x);yb=r3.diff(y)
        lead=old.corr(yb[:-1],xb[1:])-old.corr(xb[:-1],yb[1:])
        return [-(gap[-1]-old.median(gap[:-1])),-av([abs(z) for z in gap]),lead*math.fsum(yb[-42:]),-av([abs(b-c) for b,c in zip(xb,yb) if b<0 and c<0])]
    return [-av(x[-7:]),-(av(x[-7:])-av(x[-30:-7])),-av(y[-30:])]

def snapshot(i,series,group,data,lag):
    cut=old.START_TS+(i+1)*H-1-lag*H;sig=old.START_TS+(i+1)*H-1;sc={};bs={};vs={}
    for sym,d in sorted(data.items()):
        s=series.get(sym)
        if s is None or s.continuous[i]<old.MIN_HISTORY or not old.funding_window(s,sig)[3]:continue
        b,v=old.beta_and_vol(s,series['BTCUSDT'],i)
        if not math.isfinite(b) or not math.isfinite(v):continue
        a=scores(group,d,cut)
        if a is None:continue
        sc[sym]=a;bs[sym]=b;vs[sym]=max(1e-8,v)
    core=[k for k in old.CORE15 if k in sc]
    us={'V01_CORE15':core} if group!='premium' else {'P01_CORE15':core,'P02_ALL30':sorted(sc)}
    return {'scores':sc,'betas':bs,'vols':vs,'universes':us}

FIELDS=('status','n','active_n','net','ci_low','ci_high','p','q_round','q_round_BY','sharpe','dd','beta','stress','gross','funding','cost','avg_turnover','top2')
def stage_local(a,b):
    return bool(base.gate(a,'q_round') and max(a[k]['q_round_BY'] for k in ('d','v'))<=.1 and all(b[k]['status']=='OK' and b[k]['active_n']>=30 and b[k]['net']>0 for k in ('d','v')))
def fmt(x):
    if isinstance(x,float):return format(x,'.9g')
    return x

def main():
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();start=time.time()
    assert all(digest(HERE.parent/k)==v for k,v in HASHES.items())
    root=a.data;sm=base.read_manifest(root,root/'source_sha256sums.txt');paths=verified_paths(root,root/'round4_sha256sums.txt')
    series=old.load_universe(root);norm=base.normalize_funding(series);base.bootstrap=fast.bootstrap
    feeds={'fund':funding(paths,series),'price':price(paths,root),'premium':premium(paths)}
    calendars={h:[(old.START_TS+(i+1)*H,old.START_TS+(i+1+h)*H) for i in range(old.MIN_HISTORY-1,old.N-h-1,h)] for h in old.HORIZONS}
    indices=sorted({(e-old.START_TS)//H-1 for cal in calendars.values() for e,_ in cal});assert len(indices)==297
    marks={h:[{k:base.outcome(s,(e-old.START_TS)//H,(x-old.START_TS)//H) for k,s in series.items()} for e,x in cal] for h,cal in calendars.items()}
    bylag={};coverage={}
    for lag in (24,72):
        rows=[];coverage[str(lag)]={}
        for group,ids in GROUPS.items():
            snaps={i:snapshot(i,series,group,feeds[group],lag) for i in indices}
            coverage[str(lag)][group]={u:{'min':min(len(s['universes'][u]) for s in snaps.values()),'max':max(len(s['universes'][u]) for s in snaps.values()),'below8':sum(len(s['universes'][u])<8 for s in snaps.values())} for u in VIEWS[group]}
            for h,cal in calendars.items():
                ss=[snaps[(e-old.START_TS)//H-1] for e,_ in cal]
                for f,fid in enumerate(ids):
                    for u in VIEWS[group]:
                        w=[base.weights_from_ranks(s,base.score_ranks(s,f,u)) for s in ss];ps,fail=base.simulate(w,marks[h],cal);r=base.evaluate(f'C{fid}_H{h}_{u}',h,u,ps,fail);del r['periods'];rows.append(r)
            print('lag',lag,'group',group,'rows',len(rows),flush=True)
        rows.sort(key=lambda r:r['test_id']);assert len(rows)==len({r['test_id'] for r in rows})==42
        for k in ('d','v'):base.adjust(rows,k,'q_round')
        bylag[lag]=rows
    assert [r['test_id'] for r in bylag[24]]==[r['test_id'] for r in bylag[72]]
    for x,y in zip(bylag[24],bylag[72]):x['local_pass']=stage_local(x,y)
    a.out.mkdir(parents=True,exist_ok=False)
    cols=['test_id','lag_hours','local_pass','full_dd','negative_years','degraded_at']+[k+'_'+f for k in ('d','v') for f in FIELDS]
    for group,ids in GROUPS.items():
        with (a.out/(group+'_results.csv')).open('w',newline='') as fh:
            w=csv.DictWriter(fh,cols,lineterminator='\n');w.writeheader()
            for lag,rows in bylag.items():
                for r in rows:
                    if int(r['test_id'].split('_')[0][1:]) not in ids:continue
                    flat={k:r.get(k,'') for k in ('test_id','local_pass','full_dd','negative_years','degraded_at')};flat['lag_hours']=lag
                    for k in ('d','v'):
                        for f,v in r[k].items():
                            if f in FIELDS:flat[k+'_'+f]=v
                    w.writerow({k:fmt(v) for k,v in flat.items()})
    summary={'tests':42,'scenarios':84,'primary_24h':{k:r3.summarize(bylag[24],k,'q_round') for k in ('d','v')},'stress_72h':{k:r3.summarize(bylag[72],k,'q_round') for k in ('d','v')},'local_passes':[r['test_id'] for r in bylag[24] if r['local_pass']],'coverage':coverage,'funding_normalization':norm,'source_manifest_sha256':sm,'new_manifest_sha256':NEW_HASH,'runner_sha256':digest(__file__),'sealed_holdout_read':False,'elapsed_seconds':time.time()-start}
    (a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':main()
