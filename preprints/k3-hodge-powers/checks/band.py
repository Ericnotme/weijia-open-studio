"""Note III. Count determinant generators by two methods and test repeat costs.

Python 3 standard library. The CSV reports ranks relative to contractions.
No inference about cycles follows from a positive entry in this table.
"""
from collections import Counter
from functools import lru_cache
from math import comb, prod
import argparse
import csv
import sys


def triangle(i):
    return i*(i+1)//2


def series(r):
    # Logarithmic derivative of (7), keeping y as a Laurent variable.
    rho=22-r
    terms=[Counter({0:1})]
    for n in range(1,r+1):
        a=Counter()
        for j in range(1,n+1):
            for h in range(1,n//j+1):
                for d,c in terms[n-h*j].items():
                    a[d]+=c*j*(rho+1+j//2)
                    a[d-h]+=c*j
                    a[d+h]+=c*j
        assert all(x%n==0 for x in a.values())
        terms.append(Counter({d:x//n for d,x in a.items()}))
    return terms


@lru_cache(None)
def partitions(n,upper):
    if n==0:
        return [()]
    return [(i,)+tail for i in range(1,min(n,upper)+1)
            for tail in partitions(n-i,i)]


def direct(r):
    # Choose actual sets of r distinct lengths, with no partition transform.
    @lru_cache(None)
    def sets(largest,count,cost):
        if not count:
            return int(cost==0)
        if largest<count or cost<triangle(count) or cost>count*largest-triangle(count-1):
            return 0
        return sets(largest-1,count,cost)+sets(largest-1,count-1,cost-largest)
    det=[sets(2*r,r,triangle(r)+v) for v in range(r+1)]
    pure=[]
    pads=[]
    for v in range(r+1):
        # List divisor and unordered-pair labels explicitly, choose multisets.
        colors={j:(22-r)+len([(i,j-i) for i in range(1,j) if i<=j-i])
                for j in range(1,v+1)}
        pure.append(sum(prod(comb(colors[j]+b-1,b) for j,b in Counter(lam).items())
                        for lam in partitions(v,v)))
        pads.append(Counter(map(len,partitions(v,v))))
    result=[Counter() for i in range(r+1)]
    for s in range(r+1):
        for a in range(s+1):
            for b in range(s-a+1):
                for c in range(s-a-b+1):
                    d=s-a-b-c
                    for i,v in pads[c].items():
                        for j,w in pads[d].items():
                            result[s][i-j]+=det[a]*pure[b]*v*w
    return result


def repeat_costs(p,omit_one=False):
    # Minimum cost to get h repeats. Choose a chain length independently
    # at each base using its full cost, without the incremental-cost formula.
    H=21
    increments=sorted([p*j for j in range(1,2*H+1) if j%p]+
                      [p*(p-1)*j for j in range(1,H+1)])
    if omit_one:
        # The first two jumps in the chain of 1 coalesce.
        increments.remove(p)
        increments.remove(p*(p-1))
        increments.append(p*p)
        increments.sort()
    ref=[sum(increments[:i]) for i in range(H+1)]
    limit=ref[-1]
    costs=[0]+[limit+1]*H
    for u in range(1,limit//p+1):
        if u%p==0:
            continue
        nxt=costs[:]
        for t in range(1,H+1):
            price=u*p**(t+int(omit_one and u==1))
            if price>limit:
                break
            for i in range(H+1-t):
                nxt[i+t]=min(nxt[i+t],costs[i]+price)
        costs=nxt
    assert costs==ref
    return costs


def run(table):
    primes=[p for p in range(2,253) if all(p%j for j in range(2,p))]
    computed={p:repeat_costs(p) for p in primes}
    deleted={p:repeat_costs(p,True) for p in primes}
    assert computed[2][11:]==[88,104,122,140,160,182,204,228,254,280,308]
    rows=entries=0
    if table:
        out=csv.writer(sys.stdout,lineterminator='\n')
        out.writerow(['transcendental_rank','picard_rank','n','middle_rank',
                      'all_degrees_rank','excess_over_first_length'])
    for r in range(3,22):
        s_max={3:1,4:3}.get(r,r)
        M=triangle(r)+s_max
        for p,c in computed.items():
            assert c[r]>=M and deleted[p][r-1]>=M
            assert c[r-2]>=s_max
            if p==2:
                assert deleted[p][r-1]==c[r]
            else:
                assert c[r-1]>=M and c[r-1]>=p*((r*r)//4)
        coeff=series(r)
        assert coeff==direct(r)
        for s,row in enumerate(coeff[:s_max+1]):
            assert all(v==row[-d] for d,v in row.items())
            entries+=len(row)
            rows+=1
            if table:
                out.writerow((r,22-r,triangle(r)+s,row[0],sum(row.values()),s))
    samples={0:(1,1),1:(2,4),2:(7,15),3:(17,45),9:(2037,8541),
             15:(94355,499827),16:(169487,924361),21:(2672891,16508403)}
    for s,v in samples.items():
        assert (coeff[s][0],sum(coeff[s].values()))==v
    # Deleting the column matters. The unmodified list permits more repeats.
    assert computed[2][11] <= (triangle(13)-1)-1
    if not table:
        print(f'Band: {len(primes)} primes, 19 ranks, {rows} lengths across ranks, '
              f'{entries} bidegree counts. Both algorithms agree. '
              'Rank 21, length 252: 2672891 middle, 16508403 total.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O to enable checks.')
    ap=argparse.ArgumentParser()
    ap.add_argument('--csv',action='store_true')
    run(ap.parse_args().csv)
