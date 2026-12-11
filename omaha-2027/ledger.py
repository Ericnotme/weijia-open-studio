"""Append only paper results. Public prices are supplied separately. All times UTC."""
from __future__ import annotations
import argparse, itertools, math, json
from datetime import date,datetime,timezone
from pathlib import Path
from engine import (ROOT, GROUPS, ASSETS, UNIVERSE, DATES, FEE_BPS, require, verify,
                    filehash, hash_bytes, positive, url, encode, read)
LOG=ROOT/'records'
LABELS={'omaha':'Omaha 27','BRK.B':'伯克希尔 B','SPY':'SPY','equal':'12 股等权',
        'no_veto':'不删年','no_price':'不看价格'}
def today():
    return datetime.now(timezone.utc).date()
def form(i):
    require(type(i)==int and 0<=i<len(DATES),'index 0 through 12')
    fields={'close':None} if i==0 else {'prev_adj':None,'end_adj':None}
    return {'index':i,'start':DATES[max(i-1,0)],'end':DATES[i],
            'observed_utc':today().isoformat(),'checked':False,
            'quotes':{t:dict(source=url(t),**fields) for t in ASSETS}}
def validate(item,i,now):
    base=form(i)
    require(set(item)==set(base) and type(item['index'])==int,'schema')
    for key in ('index','start','end'):
        require(item[key]==base[key],'nonconsecutive dates')
    obs=date.fromisoformat(item['observed_utc'])
    require(item['observed_utc']==obs.isoformat() and date.fromisoformat(DATES[i])<obs<=now,'not yet available')
    require(item['checked'] is True,'verify primary rows first')
    require(set(item['quotes'])==set(ASSETS),'missing or unexpected symbol')
    for t,row in item['quotes'].items():
        require(set(row)==set(base['quotes'][t]) and row['source']==url(t),'wrong columns or URL')
        require(all(positive(v) for k,v in row.items() if k!='source'),'missing / invalid price')
        if i>0:
            require(positive(row['end_adj']/row['prev_adj']),'invalid adjusted ratio')
def stamp(item,prev):
    body={'previous_sha256':prev,'snapshot':item}
    return dict(body,sha256=hash_bytes(encode(body).encode()))
def check_chain(records,anchor,now):
    require(len(records)<=len(DATES),'too many periods')
    for i,rec in enumerate(records):
        validate(rec['snapshot'],i,now)
        if i:
            require(rec['snapshot']['observed_utc']>=records[i-1]['snapshot']['observed_utc'],'backdated')
        require(rec==stamp(rec['snapshot'],anchor),'broken digest chain')
        anchor=rec['sha256']
    return anchor
def logread():
    files=sorted(LOG.glob('*.json'))
    require([p.name for p in files]==[f'{i:02d}.json' for i in range(len(files))],'nonconsecutive files')
    recs=[read(p) for p in files]
    return recs,check_chain(recs,filehash(ROOT/'lock.json'),today())
def outcome(vals,books):
    # vals is the per-symbol wealth from entry, without any transaction costs.
    factor=1-FEE_BPS/10000
    def net(weights):
        return factor*math.fsum(w*vals[t] for t,w in weights.items())
    nav={k:net(b) for k,b in books.items()}
    require(all(positive(v) for v in nav.values()),'invalid wealth')
    main=nav['omaha']
    diff={k:main-v for k,v in nav.items() if k!='omaha'}
    peers=[net(dict.fromkeys(combo,.25)) for combo in itertools.product(*GROUPS)]
    gaps=[main-v for v in peers]
    delta=[factor*math.fsum((books['omaha'][t]-books['equal'][t])*vals[t] for t in g) for g in GROUPS]
    return dict(nav=nav,excess=diff,
                peers=dict(ahead=sum(d>1e-12 for d in gaps),tied=sum(abs(d)<=1e-12 for d in gaps),
                           behind=sum(d< -1e-12 for d in gaps)),
                group_contribution=delta,without_best_group=math.fsum(delta)-max(delta))
def results(records,books):
    values=dict.fromkeys(ASSETS,1.0)
    points=[]
    high=dict.fromkeys(books,1.0)
    dd=dict.fromkeys(books,0.)
    for j,rec in enumerate(records):
        q=rec['snapshot']['quotes']
        if j:
            for t in ASSETS:
                values[t]*=q[t]['end_adj']/q[t]['prev_adj']
        stats=outcome(values,books)
        for k,v in stats['nav'].items():
            high[k]=max(high[k],v)
            dd[k]=min(dd[k],v/high[k]-1)
        points.append(dict(asof=DATES[j],**stats,drawdown=dict(dd)))
    status='pending'
    if len(records)==len(DATES):
        status='pass' if all(points[-1]['excess'][k]>1e-12 for k in ('BRK.B','SPY','equal')) else 'not_passed'
    return dict(status=status,history=points)
def pct(v):
    return f'{v*100:+.3f}%'
def render(report):
    rows=report['history']
    s=['# Omaha 2027 ｜ 公开计分簿','',{'pending':'全年未结算','pass':'全年同时超过三条基准','not_passed':'全年未通过三重门槛'}[report['status']],
       '', '每列是自建仓起的美元净回报。按收盘价模拟买入，统一扣建仓费 0.10%。不补数，不将缺失写成零。','',
       '| 美国交易日 | '+' | '.join(LABELS.values())+' |','|---|'+'---:|'*len(LABELS)]
    for r in rows:
        s.append('| '+r['asof']+' | '+' | '.join(pct(r['nav'][k]-1) for k in LABELS)+' |')
    if rows:
        r=rows[-1]; peer=r['peers']
        s += ['', '## 截至 '+r['asof'],'',
              'Omaha 相对三项基准的差额（百分点）为 '+'，'.join(LABELS[k]+' '+f"{100*r['excess'][k]:+.3f}" for k in ('BRK.B','SPY','equal'))+'。',
              '',f"同组各选一家共 81 种组合。引擎领先 {peer['ahead']} 种，持平 {peer['tied']} 种，落后 {peer['behind']} 种。组合高度重叠，排名不提供显著性检验。",
              '', '相对等权的四组贡献依次为 '+'、'.join(pct(x) for x in r['group_contribution'])+'。去掉最有利一组的贡献后，差额为 '+pct(r['without_best_group'])+'。',
              '', '截至各观察点的最大回撤为 '+'，'.join(LABELS[k]+' '+pct(r['drawdown'][k]) for k in LABELS)+'。不含月中波动。']
    else:
        s+=['','首笔模拟建仓计划在 2027-01-04 美股收盘。尚无可结算记录。']
    return '\n'.join(s)+'\n'
def publish(data):
    (ROOT/'SCOREBOARD.md').write_text(render(data),encoding='utf8',newline='\n')
    (ROOT/'series.json').write_text(encode(data),encoding='utf8',newline='\n')
def main():
    p=argparse.ArgumentParser()
    p.add_argument('cmd',choices=('next','record','check','report'))
    p.add_argument('path',type=Path,nargs='?')
    args=p.parse_args()
    model=verify()
    records,anchor=logread()
    if args.cmd=='next':
        print(encode(form(len(records))),end='')
        return
    if args.cmd=='record':
        require(args.path is not None,'provide snapshot JSON')
        item=read(args.path)
        row=stamp(item,anchor)
        records.append(row)
        check_chain(records,filehash(ROOT/'lock.json'),today())
        results(records,model['books'])
        LOG.mkdir(exist_ok=True)
        destination=LOG/f"{item['index']:02d}.json"
        with destination.open('x',encoding='utf8',newline='\n') as f:
            f.write(encode(row))
    report=results(records,model['books'])
    if args.cmd=='check':
        require(read(ROOT/'series.json')==report,'stale series')
        require((ROOT/'SCOREBOARD.md').read_text(encoding='utf8')==render(report),'stale scorecard')
    else:
        publish(report)
    print('snapshots',len(records),'status',report['status'])
if __name__=='__main__':
    main()
