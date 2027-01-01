#!/usr/bin/env python3
"""Numerical acceleration of frozen runner_v3; same observations, RNG, statistic."""
import functools, math, random, sys
from pathlib import Path
import numpy as np
import runner_v3 as r

@functools.lru_cache(maxsize=32)
def indices(n,b,starts):
    rng=random.Random(532); k=(n+b-1)//b
    return np.array([tuple(rng.randrange(len(starts)) for _ in range(k)) for _ in range(20000)], dtype=np.int32)

def bootstrap(ps,h):
    n=len(ps); b={168:4,240:3,336:2}[h]
    if n<b:return r.NAN,r.NAN,1.0
    v=[p['net7'] for p in ps]
    starts=tuple(i for i in range(n-b+1) if all(ps[j+1]['entry_ts']-ps[j]['entry_ts']==h*r.H for j in range(i,i+b-1)))
    if not starts:return r.NAN,r.NAN,1.0
    if all(x==0 for x in v):return 0.0,0.0,1.0
    sums=[math.fsum(v[i:i+b]) for i in starts]
    rem=n-(math.ceil(n/b)-1)*b
    tails=[math.fsum(v[i:i+rem]) for i in starts]
    observed=r.av(v); ix=indices(n,b,starts)
    m=(np.asarray(sums)[ix[:,:-1]].sum(axis=1)+np.asarray(tails)[ix[:,-1]])/n
    # Preserve exact null-boundary comparisons for values within floating-point error.
    tol=1e-12*max(1.,max(map(abs,v)),abs(observed));near=np.flatnonzero(np.abs((m-observed)-observed)<=tol)
    for j in near:
        row=ix[j];m[j]=(sum(sums[k] for k in row[:-1])+tails[row[-1]])/n
    lohi=np.sort(m[:2000]);return float(lohi[int(.025*1999)]),float(lohi[int(.975*1999)]),(int(np.count_nonzero((m-observed)>=observed))+1)/20001

if __name__=='__main__':
    r.bootstrap=bootstrap
    r.main()
