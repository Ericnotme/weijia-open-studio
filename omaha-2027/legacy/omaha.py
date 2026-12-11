"""Project Omaha 001. Python 3.10+, standard library only. Offline, no orders."""
from pathlib import Path
from math import log, log1p, expm1, prod, fsum
from statistics import mean
import csv,json,random,hashlib,sys
BASE=Path(__file__).resolve().parent
OUT=BASE/'results'
RULES='ac84ba8d32693da7a0d18f39a2224992191704dd21b474326710a13109be7d20'
SOURCE='05717dea83c69189a3841a0653e7a4eef89bd8e5a78c05145fdcc067856edaa4'
MODELS=['learn','fixed','raw','half','brk','sp']
def digest(f): return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def writejson(path,d): Path(path).write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8')
def savecsv(path,r):
    with open(path,'w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
def clip(x): return min(1.,max(0.,x))
def load():
    f=BASE/'data/annual.csv'
    if digest(f)!=SOURCE or digest(BASE/'PROTOCOL.md')!=RULES: raise ValueError('Input/version differs from v0.1')
    with f.open(encoding='utf8') as inp:
        a={int(t['year']):(float(t['brk_pct'])/100,float(t['sp500_pct'])/100) for t in csv.DictReader(inp)}
    assert sorted(a)==list(range(1965,2026))
    return a
# Signed weights across skip connections. The first eight units compute
# the distances of the running upper and lower extrema from each new input.
def compile_net():
    nodes=[]
    def add(name,w,b=0.,activation='relu'):
        nodes.append(dict(name=name,weights=w,bias=b,activation=activation))
    for k in range(1,5):
        hi={'x'+str(k-1):1,'x'+str(k):-1}
        lo={'x'+str(k-1):-1,'x'+str(k):1}
        if k>1:
            hi['h'+str(k-1)]=1
            lo['l'+str(k-1)]=1
        add('h'+str(k),hi);add('l'+str(k),lo)
    add('positive',{**{'x'+str(i):.25 for i in range(4)},'h4':-.25})
    add('negative',{**{'x'+str(i):-.25 for i in range(4)},'l4':-.25})
    add('up',{'positive':5,'negative':-5},.5)
    add('over',{'positive':5,'negative':-5},-.5)
    add('weight',{'up':1,'over':-1},0.,'linear')
    return nodes
NET=compile_net()
def runnet(xs,net=NET):
    assert len(xs)==5
    v={'x'+str(i):t for i,t in enumerate(xs)}
    for n in net:
        a=n['bias']+sum(v[k]*q for k,q in n['weights'].items())
        v[n['name']]=max(0.,a) if n['activation']=='relu' else a
    return clip(v['weight'])
def reference(x):
    u=[sum(x[:i]+x[i+1:])/4 for i in range(5)]
    return clip(.5+5*(max(0,min(u))+min(0,max(u))))
def plan(a,t):
    # No read of year t-1 or t. A missing year is fatal, never backfilled.
    def features(s): return [log1p(a[y][0])-log1p(a[y][1]) for y in range(s-6,s-1)]
    xx=features(t)
    num,den=1.,1.
    for s in range(1974,t-1):
        z=runnet(features(s))-.5
        b,p=a[s]
        y=(b>p)+.5*(b==p)
        num+=z*(y-.5);den+=z*z
    g=clip(num/den);w=runnet(xx)
    weights=dict(learn=.5+g*(w-.5),fixed=w,raw=clip(.5+5*mean(xx)),half=.5,brk=1.,sp=0.)
    return {'year':t,'first_input':t-6,'last_input':t-2,'n_fit':max(t-1975,0),'g':g,
            'min_mean':(sum(xx)-max(xx))/4,'max_mean':(sum(xx)-min(xx))/4,'brk_weight':weights}
def trade(w,prior,ret,bps):
    turnover=1. if prior is None else 2*abs(w-prior)
    fee=turnover*bps/10000
    b,s=ret
    gross=w*(1+b)+(1-w)*(1+s)
    return gross*(1-fee)-1, w*(1+b)/gross,turnover,fee
def walk(a,bps=10):
    allrows=[];q={m:None for m in MODELS};nav=dict.fromkeys(MODELS,1.)
    for t in range(1974,2026):
        p=plan(a,t); weights=p.pop('brk_weight')
        for m,w in weights.items():
            r,q[m],to,fee=trade(w,q[m],a[t],bps);nav[m]*=(1+r)
            allrows.append(dict(**p,model=m,target_brk=w,turnover=to,fee_rate=fee,net_return=r,wealth=nav[m],end_weight=q[m]))
    return allrows
def drawdown(rs):
    peak=nav=1.;d=0.
    for r in rs: nav*=1+r;peak=max(peak,nav);d=min(d,nav/peak-1)
    return d
def ci(v):
    rng=random.Random(1207);n=len(v);s=[]
    for _ in range(10000):
        z=[]
        while len(z)<n:
            i=rng.randrange(n);z.extend(v[(i+j)%n] for j in range(5))
        s.append(fsum(z[:n])/n)
    s.sort()
    def pct(p):
        u=p*(len(s)-1);i=int(u)
        return s[i]+(u-i)*(s[i+1]-s[i])
    return [pct(.025),pct(.975)]
def summarize(rows,start,end,boot=False):
    vals={m:[r['net_return'] for r in rows if start<=r['year']<=end and r['model']==m] for m in MODELS}
    d={}
    for m,v in vals.items():
        assert len(v)==end-start+1
        logs=[log1p(r) for r in v]
        exe=[log1p(r)-log1p(h) for r,h in zip(v,vals['half'])]
        i=exe.index(max(exe))
        d[m]={'cagr':expm1(mean(logs)),'end_year_drawdown':drawdown(v),'wealth':prod(1+r for r in v),
              'wins_vs_half':sum(x>1e-12 for x in exe),'ties_vs_half':sum(abs(x)<=1e-12 for x in exe),
              'mean_log_gap':mean(exe),'best_contribution_year':i+start if m!='half' else None,
              'drop_best_gap':mean(exe[:i]+exe[i+1:]),'n':len(v)}
        if boot and m=='learn': d[m]['ci95']=ci(exe)
    return d
def build():
    a=load();OUT.mkdir(exist_ok=True)
    writejson(OUT/'network.json',NET)
    fwd=plan(a,2027)
    writejson(OUT/'forecast_2027.json',dict(protocol=RULES,input_sha256=SOURCE,code_sha256=digest(__file__),asof='2026-12-11',status='unscored',**fwd))
    out={}
    for basis in [10,0,50]:
        rows=walk(a,basis)
        if basis==10: savecsv(OUT/'ledger.csv',rows)
        out[str(basis)]={str(i)+'-'+str(j):summarize(rows,i,j,boot=basis==10 and i==1974 and j==2025) for i,j in [(1974,2025),(1974,1999),(2000,2025)]}
    d=out['10']['1974-2025'];m=d['learn']
    gates={'ci_positive':m['ci95'][0]>0,'drop_best_positive':m['drop_best_gap']>0,
           'late_positive':out['10']['2000-2025']['learn']['mean_log_gap']>0,
           'drawdown':m['end_year_drawdown']>=d['half']['end_year_drawdown'],
           'beats_fixed':m['cagr']>d['fixed']['cagr']}
    writejson(OUT/'summary.json',dict(passed=all(gates.values()),gates=gates,results=out))
    print('Research screen:',gates)
    for k,v in out['10'].items():
        print(k,{m:round(v[m]['cagr']*100,3) for m in MODELS})
    print(d['learn'],d['half'],fwd)
if __name__=='__main__': build()
