#!/usr/bin/env python3
"""Registered 2026-12-04 Round 2: use only original permitted public-market CSVs.
Stdlib only. Import original registry/snapshot implementation, never sealed holdout.
No network or account access. All outputs are exploratory historical research.
"""
import argparse, bisect, csv, functools, hashlib, json, math, random, statistics, sys, time
from pathlib import Path
import legacy_v1 as old
HORIZONS=old.HORIZONS; U=old.UNIVERSES; NAN=float('nan'); HOUR=old.HOUR_MS
SPLITS=(old.START_TS,old.CUTOFF_TS,old.END_TS); SLIPS=(0,3,7,15)

def avg(x):
    return math.fsum(x)/len(x) if x else NAN

def sd(x):
    return statistics.stdev(x) if len(x)>1 else NAN

def ratio(a,b):
    return a/b if math.isfinite(a) and math.isfinite(b) and b>0 else NAN

def logratio(a,b):
    x=ratio(a,b); return math.log(x) if x>0 else NAN

def by_sign(x,y,s):
    return [a for a,b in zip(x,y) if s*b>0]

def percentile(x,q):
    if not x:return NAN
    a=sorted(x);j=q*(len(a)-1);k=int(j);return a[k]+(a[min(k+1,len(a)-1)]-a[k])*(j-k)

def read_manifest(root,manifest):
    h=hashlib.sha256(manifest.read_bytes()).hexdigest()
    if h!='5a2e10aaf9528999968dcc44c29be0b97460284467d38ff55ee8814fec9bd36e':raise ValueError('manifest mismatch')
    rows=manifest.read_text().splitlines()
    assert len(rows)==3894
    for line in rows:
        digest,rel=line.split('  ',1)
        if 'holdout_sealed' in rel or not rel.startswith('data/') or '..' in Path(rel).parts:raise ValueError('forbidden manifest path')
        if hashlib.sha256((root/rel).read_bytes()).hexdigest()!=digest:raise ValueError('data digest mismatch: '+rel)
    return h

def normalize_funding(series):
    counts={'snapped':0,'conflict':0}
    for s in series.values():
        d={}
        for ts,rate,it in zip(s.funding_ts,s.funding_rate,s.funding_interval):
            # Source guardrail: Binance settlement timestamps have observed 0–29 ms jitter; tolerance 30 ms.
            t=round(ts/60000)*60000
            if abs(ts-t)>30:raise ValueError('unexpected settlement timestamp offset: '+s.symbol)
            if t!=ts:counts['snapped']+=1
            if t in d and d[t]!=(rate,it):counts['conflict']+=1;raise ValueError('conflicting settlement')
            d[t]=(rate,it)
        s.funding_ts=sorted(d);s.funding_rate=[d[t][0] for t in s.funding_ts];s.funding_interval=[d[t][1] for t in s.funding_ts]
    return counts

def extras(i,s,btc,beta):
    # C31–C60 in registered order; all inputs are completed trailing bars/settlements.
    r=list(s.ret[i-167:i+1]); br=list(btc.ret[i-167:i+1]);
    o=list(s.data['open'][i-167:i+1]);hi=list(s.data['high'][i-167:i+1]);lo=list(s.data['low'][i-167:i+1]);
    q=list(s.data['quote_volume'][i-167:i+1]);cnt=list(s.data['count'][i-167:i+1]);tq=list(s.data['taker_buy_quote_volume'][i-167:i+1]);
    if not old.finite(r+br+o+hi+lo+q+cnt+tq) or not math.isfinite(beta):return [NAN]*30
    med720=statistics.median(s.data['quote_volume'][i-719:i+1]);med168=statistics.median(q)
    impact=[abs(a)/b for a,b in zip(r,q)] if min(q)>0 else []
    rg=[(a-b)/c for a,b,c in zip(hi,lo,o)] if min(o)>0 else []
    r2=[a*a for a in r];rs=math.fsum(r2);res=[a-beta*b for a,b in zip(r,br)]
    volblocks=[math.sqrt(math.fsum(r2[j:j+24])) for j in range(0,168,24)]
    order=sorted(range(168),key=lambda j:(q[j],j)); bot=order[:42];top=order[-42:]
    imb=[2*a/b-1 if b>0 else NAN for a,b in zip(tq,q)]
    out=[-avg(impact), -(avg(by_sign(impact,r,-1))-avg(by_sign(impact,r,1))) if impact else NAN,
         -sum(x<.25*med720 for x in q)/168, -avg([a/b for a,b in zip(rg,q)]) if rg and min(q)>0 else NAN,
         -logratio(avg(impact[-24:]),avg(impact[:-24])) if impact else NAN,
         avg([a for a,b in zip(r,q) if b<med720]),
         -ratio(math.fsum(a*a for a in r if a<0),rs),-abs(avg(sorted(r)[:17])),
         avg(by_sign(rg,r,1))-avg(by_sign(rg,r,-1)) if rg else NAN,
         -ratio(max(r2),rs),-logratio(avg(rg[-24:]),avg(rg[:-24])) if rg else NAN,
         -ratio(sd(volblocks),avg(volblocks)),
         avg(by_sign(res,br,-1)),avg(by_sign(res,br,1)),-math.fsum(res[-24:]),-old.corr_slope(br[:-1],r[1:]),
         -math.sqrt(avg([min(a,0)**2 for a in res])),old.corr_slope(by_sign(br,br,1),by_sign(r,br,1))-old.corr_slope(by_sign(br,br,-1),by_sign(r,br,-1)),
         ratio(math.fsum(old.sign(a)*b for a,b in zip(r,q)),math.fsum(q)),avg([r[j] for j in top])-avg([r[j] for j in bot]),
         avg([a for a,b in zip(r,q) if b<med168])-avg([a for a,b in zip(r,q) if b>=med168]),
         -avg([a for a,b in zip(r,imb) if math.isfinite(b) and a*b<0]),old.corr(r,[math.log1p(a) for a in cnt]),-old.corr(r,[a/max(b,1) for a,b in zip(q,cnt)])]
    st=old.START_TS+(i+1)*HOUR-1;ts,fr,fi,ok=old.funding_window(s,st)
    if not ok:return out+[NAN]*6
    a=[v for t,v in zip(ts,fr) if t>st-168*HOUR];b=[v for t,v in zip(ts,fr) if t<=st-168*HOUR]
    x=[];y=[]
    for t,f in zip(ts,fr):
        idx=(t-old.START_TS)//HOUR-1
        if 0<=idx<=i and math.isfinite(s.ret[idx]):x.append(f);y.append(s.ret[idx])
    out += [-math.fsum(fr)/720,-(avg(a)-avg(b)),-(percentile(fr,.9)+percentile(fr,.1)),-sd([v/j for v,j in zip(fr,fi)]),
            -old.sign(avg(fr))*sum(a*b<0 for a,b in zip(fr[:-1],fr[1:]))/(len(fr)-1) if len(fr)>1 else NAN,
            -old.corr(x,y) if len(x)>=10 else NAN]
    assert len(out)==30
    return out

def ranks(sc):
    valid=sorted((v,k) for k,v in sc.items() if math.isfinite(v));n=len(valid)
    if n<8:return {}
    out={};i=0
    while i<n:
        j=i+1
        while j<n and valid[j][0]==valid[i][0]:j+=1
        v=((i+j-1)/2-(n-1)/2)/max(1,n-1)
        for _,k in valid[i:j]:out[k]=v
        i=j
    return out

def weights_from_ranks(snap,r):
    if len(r)<8:return None
    raw={k:v/snap['vols'][k] for k,v in r.items() if math.isfinite(snap['vols'].get(k,NAN)) and snap['vols'][k]>0 and math.isfinite(snap['betas'].get(k,NAN))}
    if len(raw)!=len(r):return None
    p=math.fsum(max(0,v) for v in raw.values());n=math.fsum(max(0,-v) for v in raw.values())
    if min(p,n)<=1e-15:return None
    w={k:v/(p if v>0 else n) for k,v in raw.items() if abs(v)>1e-15}
    b=math.fsum(v*snap['betas'][k] for k,v in w.items());w['BTCUSDT']=w.get('BTCUSDT',0)-b
    g=math.fsum(abs(v) for v in w.values());return {k:2*v/g for k,v in w.items() if abs(v)>1e-12}

def score_ranks(snap,f,u):return ranks({k:snap['scores'][k][f] for k in snap['universes'][u] if k in snap['scores']})

def sleeve_weights(snap,u):
    result=[]
    for sleeve in range(5):
        rs=[score_ranks(snap,f,u) for f in range(sleeve*6,sleeve*6+6)]
        keys=set.intersection(*(set(r) for r in rs))
        r={k:avg([z[k] for z in rs]) for k in keys}
        result.append(weights_from_ranks(snap,r))
    return result

def outcome(s,entry,exit):
    if not s.present[entry] or not s.present[exit]:return None
    p0=s.data['open'][entry];p1=s.data['open'][exit]
    if min(p0,p1)<=0:return None
    t0=old.START_TS+entry*HOUR;t1=old.START_TS+exit*HOUR
    ts=s.funding_ts;it=s.funding_interval;rates=s.funding_rate
    lo=bisect.bisect_right(ts,t0);hi=bisect.bisect_right(ts,t1)
    if lo==hi:return None
    # All settlements within the period require complete observed event coverage.
    # Adjacent gaps at boundaries checked conservatively for possible missing event inside.
    for j in range(max(1,lo),min(len(ts),hi+1)):
        step=max(it[j-1],it[j])*HOUR
        if ts[j]-ts[j-1]>1.5*step and t0<ts[j-1]+step<=t1:return None
    if ts[lo]-t0>it[lo]*HOUR*1.5 or t1-ts[hi-1]>it[hi-1]*HOUR*1.5:return None
    expected=(exit-entry)/avg(it[lo:hi])
    if hi-lo<max(1,math.floor(.8*expected)):return None
    f=0.0
    for t,rate in zip(ts[lo:hi],rates[lo:hi]):
        k=(t-old.START_TS)//HOUR
        if not s.present[k]:return None
        p=s.data['open'][k]
        if not math.isfinite(p) or p<=0:return None
        f+=-p/p0*rate
    return p1/p0-1,f

def mix(ws,a):
    if any(w is None for w in ws):return None
    z={}
    for w,b in zip(ws,a):
        for k,v in w.items():z[k]=z.get(k,0)+b*v
    return {k:v for k,v in z.items() if abs(v)>1e-12}

def alloc(history,method):
    if method=='EQ5' or len(history)<8:return [.2]*5
    hist=history[-8:]
    if any(x is None for x in hist):return [.2]*5
    vs=list(zip(*hist));w=[1/max(.005,sd(list(x))) for x in vs]
    if method=='CORRPEN8':
        for i,x in enumerate(vs):
            c=[old.corr(list(x),list(y)) for j,y in enumerate(vs) if i!=j]
            if not all(math.isfinite(v) for v in c):return [.2]*5
            w[i]/=1+math.fsum(max(0,v) for v in c)
    t=math.fsum(w);return [a/t for a in w]

def simulate(weights,marks,calendar):
    # Separate cost-specific portfolios; holding a missing outcome ends the valid path.
    prev={z:{} for z in SLIPS};periods=[];failed=None
    for (ent,ex),target,m in zip(calendar,weights,marks):
        active=target is not None;w=target or {};btc=m.get('BTCUSDT')
        if btc is None or any(m.get(k) is None for k in w):failed=(ent,ex);break
        gp=math.fsum(v*m[k][0] for k,v in w.items());fund=math.fsum(v*m[k][1] for k,v in w.items());net={};turn={}
        for slip in SLIPS:
            d=prev[slip];t=math.fsum(abs(w.get(k,0)-d.get(k,0)) for k in set(w)|set(d));z=gp+fund-(5+slip)*t/10000;net[slip]=z;turn[slip]=t
            if not math.isfinite(z) or 1+z<=0:failed=(ent,ex);break
            prev[slip]={k:v*(1+m[k][0])/(1+z) for k,v in w.items()}
        if failed:break
        periods.append({'entry_ts':ent,'exit_ts':ex,'active':active,'net7':net[7],'net15':net[15],'net0':net[0],'net3':net[3],'btc':btc[0],'gross':gp,'funding':fund,'turnover':turn[7],'cost':(5+7)*turn[7]/10000})
    return periods,failed

@functools.lru_cache(maxsize=32)
def draws(n,b,starts):
    rng=random.Random(532);k=(n+b-1)//b;return [tuple(rng.randrange(len(starts)) for _ in range(k)) for _ in range(10000)]

def bootstrap(ps,h):
    n=len(ps);b={168:4,240:3,336:2}[h]
    if n<b:return NAN,NAN,1.0
    v=[p['net7'] for p in ps];starts=tuple(i for i in range(n-b+1) if all(ps[j+1]['entry_ts']-ps[j]['entry_ts']==h*HOUR for j in range(i,i+b-1)))
    if not starts:return NAN,NAN,1.0
    sums=[math.fsum(v[i:i+b]) for i in starts];rem=n-(math.ceil(n/b)-1)*b;tails=[math.fsum(v[i:i+rem]) for i in starts];observed=avg(v);means=[];exceed=0
    for j,row in enumerate(draws(n,b,starts)):
        m=(sum(sums[k] for k in row[:-1])+tails[row[-1]])/n
        if j<2000:means.append(m)
        if m-observed>=observed:exceed+=1
    means.sort();return means[int(.025*1999)],means[int(.975*1999)],(exceed+1)/10001

def metrics(ps,h,degraded=False):
    if degraded or not ps:return {'status':'DEGRADED' if degraded else 'INCONCLUSIVE','n':len(ps),'active_n':sum(p['active'] for p in ps),'p':1.0}
    v=[x['net7'] for x in ps];lo,hi,p=bootstrap(ps,h);pos=sorted((x for x in v if x>0),reverse=True)
    return {'status':'OK' if math.isfinite(lo) else 'INCONCLUSIVE','n':len(v),'active_n':sum(x['active'] for x in ps),'net':math.prod(1+x for x in v)-1,'ci_low':lo,'ci_high':hi,'p':p,'sharpe':ratio(avg(v),sd(v))*math.sqrt(365*24/h),'dd':old.max_drawdown(v),'beta':old.corr_slope([x['btc'] for x in ps],v),'stress':math.prod(1+x['net15'] for x in ps)-1,'gross':math.prod(1+x['gross'] for x in ps)-1,'funding':math.fsum(x['funding'] for x in ps),'cost':math.fsum(x['cost'] for x in ps),'avg_turnover':avg([x['turnover'] for x in ps]),'top2':ratio(sum(pos[:2]),sum(pos)) if pos else NAN}

def evaluate(tid,h,u,periods,fail):
    d=[p for p in periods if p['exit_ts']<=old.CUTOFF_TS];v=[p for p in periods if p['entry_ts']>=old.CUTOFF_TS];fd=bool(fail and fail[1]<=old.CUTOFF_TS);fv=bool(fail)
    dm=metrics(d,h,fd);vm=metrics(v,h,fv)
    years={}
    for p in periods:years.setdefault(time.gmtime(p['exit_ts']/1000).tm_year,[]).append(p['net7'])
    return {'test_id':tid,'horizon':h,'universe':u,'d':dm,'v':vm,'full_dd':old.max_drawdown([x['net7'] for x in periods]) if periods and not fail else NAN,'negative_years':sum(math.prod(1+r for r in rs)<1 for rs in years.values()) if not fail else None,'degraded_at':fail,'periods':periods}

def adjust(rows,k,tag):
    a=[(r[k].get('p',1),i) for i,r in enumerate(rows)];a.sort();m=len(a);q=1.;by=math.fsum(1/i for i in range(1,m+1))
    for j in range(m-1,-1,-1):
        p,i=a[j];q=min(q,p*m/(j+1));rows[i][k][tag]=q;rows[i][k][tag+'_BY']=min(1,q*by)

def gate(r,tag):
    d=r['d'];v=r['v'];return bool(d['status']==v['status']=='OK' and min(d['active_n'],v['active_n'])>=30 and min(d['net'],v['net'],d['ci_low'],v['ci_low'])>0 and max(d[tag],v[tag])<=.1 and r['full_dd']<=.2 and v['dd']<=.15 and abs(v['beta'])<=.2 and v['stress']>0 and v['top2']<=.4 and r['negative_years'] is not None and r['negative_years']<=1)

def write(rows,path,tag):
    path.mkdir(parents=True,exist_ok=True)
    fields=['test_id','horizon','universe','stage_candidate','full_dd','negative_years','degraded_at']+ [k+'_'+f for k in ('d','v') for f in ('status','n','active_n','net','ci_low','ci_high','p','q','q_BY','q_round','q_round_BY','sharpe','dd','beta','stress','gross','funding','cost','avg_turnover','top2')]
    with (path/'results.csv').open('w',newline='') as file:
        w=csv.DictWriter(file,fields);w.writeheader()
        for r in rows:
            flat={k:r[k] for k in ('test_id','horizon','universe','full_dd','negative_years','degraded_at')};flat['stage_candidate']=gate(r,tag)
            for k in ('d','v'):
                for f,v in r[k].items():
                    if k+'_'+f in fields:flat[k+'_'+f]=v
            w.writerow(flat)
    def summ(k):
        good=[r[k] for r in rows if r[k]['status']=='OK'];return {'valid':len(good),'degraded':sum(r[k]['status']=='DEGRADED' for r in rows),'inconclusive':sum(r[k]['status']=='INCONCLUSIVE' for r in rows),'positive':sum(r.get('net',0)>0 for r in good),'ci_positive':sum(r.get('ci_low',0)>0 for r in good),'p_lt_05':sum(r['p']<.05 for r in good),'q_min':min(r[k]['q'] for r in rows),'q_pass':sum(r[k]['q']<=.1 for r in rows)}
    report={'tests':len(rows),'discovery':summ('d'),'validation':summ('v'),'stage_candidates':sum(gate(r,tag) for r in rows)}
    (path/'summary.json').write_text(json.dumps(report,indent=2)+'\n');print(path.name,json.dumps(report),flush=True)
    return report

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,required=True);ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--phase',choices=['cocktail','all'],default='all');a=ap.parse_args();t=time.time();manifest=read_manifest(a.data,a.manifest);series=old.load_universe(a.data);snap_counts=normalize_funding(series);print('DATA',manifest,snap_counts,flush=True)
    calendars={h:[(old.START_TS+(i+1)*HOUR,old.START_TS+(i+1+h)*HOUR) for i in range(old.MIN_HISTORY-1,old.N-h-2+1,h)] for h in HORIZONS}
    indices=sorted(set((e-old.START_TS)//HOUR-1 for cal in calendars.values() for e,_ in cal));snaps={};sym=sorted(series)
    for j,i in enumerate(indices):
        s=old.compute_snapshot(i,series,sym)
        if s and a.phase=='all':
            for k in s['scores']:s['scores'][k]+=extras(i,series[k],series['BTCUSDT'],s['betas'][k])
        snaps[i]=s
        if (j+1)%100==0:print('snapshots',j+1,len(indices),flush=True)
    marks={h:[{k:outcome(s,(e-old.START_TS)//HOUR,(x-old.START_TS)//HOUR) for k,s in series.items()} for e,x in cal] for h,cal in calendars.items()}
    # Run cocktail family before any expanded single-factor results.
    crows=[]
    for h,cal in calendars.items():
        ss=[snaps[(e-old.START_TS)//HOUR-1] for e,_ in cal]
        for u in U[:2]:
            sleeves=[sleeve_weights(s,u) if s else [None]*5 for s in ss]
            sleeve_out=[]
            for k in range(5):
                ps,fail=simulate([x[k] for x in sleeves],marks[h],cal)
                sleeve_out.append({p['entry_ts']:p['net7'] for p in ps if p['active']})
            hist=[];targets={m:[] for m in ('EQ5','IVOL8','CORRPEN8')}
            for i,(e,x) in enumerate(cal):
                for m in targets:targets[m].append(mix(sleeves[i],alloc(hist,m)))
                obs=[z.get(e) for z in sleeve_out];hist.append(obs if all(v is not None for v in obs) else None)
            for m,w in targets.items():
                ps,fail=simulate(w,marks[h],cal);crows.append(evaluate(f'{m}_H{h}_{u}',h,u,ps,fail))
    for k in ('d','v'):adjust(crows,k,'q')
    write(crows,a.out/'cocktail','q')
    comparisons=[]
    for r in crows:
        if r['test_id'].startswith('EQ5'):continue
        eq=next(x for x in crows if x['test_id']==f"EQ5_H{r['horizon']}_{r['universe']}")
        for k in ('d','v'):
            aa={p['entry_ts']:p['net7'] for p in r['periods'] if (p['exit_ts']<=old.CUTOFF_TS if k=='d' else p['entry_ts']>=old.CUTOFF_TS)};bb={p['entry_ts']:p['net7'] for p in eq['periods'] if (p['exit_ts']<=old.CUTOFF_TS if k=='d' else p['entry_ts']>=old.CUTOFF_TS)};kk=aa.keys()&bb.keys();comparisons.append({'test_id':r['test_id'],'split':k,'n_common':len(kk),'mean_paired_difference_bp':10000*avg([aa[z]-bb[z] for z in sorted(kk)]),'complete_both':r[k]['status']==eq[k]['status']=='OK'})
    (a.out/'cocktail'/'paired_vs_equal.json').write_text(json.dumps(comparisons,indent=2,allow_nan=True)+'\n')
    if a.phase=='cocktail':return
    rows=[]
    for h,cal in calendars.items():
        ss=[snaps[(e-old.START_TS)//HOUR-1] for e,_ in cal]
        for f in range(60):
            for u in U:
                w=[weights_from_ranks(s,score_ranks(s,f,u)) if s else None for s in ss];ps,fail=simulate(w,marks[h],cal);rows.append(evaluate(f'C{f+1:02d}_H{h}_{u}',h,u,ps,fail))
            if (f+1)%10==0:print('tested',len(rows),'of 900',flush=True)
    rows.sort(key=lambda x:x['test_id']);assert len(rows)==900 and len({r['test_id'] for r in rows})==900
    for k in ('d','v'):
        adjust(rows,k,'q')
        for block in (rows[:450],rows[450:]):adjust(block,k,'q_round')
    report=write(rows,a.out/'all900','q');print('elapsed',round(time.time()-t,2),flush=True)
    (a.out/'run_manifest.json').write_text(json.dumps({'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'base_runner_sha256':hashlib.sha256(Path(old.__file__).read_bytes()).hexdigest(),'source_manifest_sha256':manifest,'funding_normalization':snap_counts,'sealed_holdout_read':False,'elapsed_seconds':time.time()-t},indent=2)+'\n')
if __name__=='__main__':main()
