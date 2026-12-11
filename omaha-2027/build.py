"""Rebuild the self-contained viewer from the verified ledger."""
from engine import ROOT,verify,read,filehash,load,encode
from ledger import logread,results
from sensitivity import thresholds
p=verify()
records,_=logread()
multipliers={t:1.0 for t in load()}
for rec in records[1:]:
    for t in multipliers:
        q=rec['snapshot']['quotes'][t]
        multipliers[t]*=q['end_adj']/q['prev_adj']
data=encode(dict(model=p,limits=thresholds(),multipliers=multipliers,firms=load(),lock=filehash(ROOT/'lock.json'),report=results(records,p['books'])))
page=(ROOT/'viewer.template').read_text(encoding='utf8').replace('__OMAHA_DATA__',data.replace('</','<\\/'))
(ROOT/'Omaha-2027.html').write_text(page,encoding='utf8',newline='\n')
