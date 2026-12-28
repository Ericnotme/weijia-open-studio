"""Two extreme scans in Section 4, with exchanges across block boundaries.

Run directly with Python 3.10+ and no -O. Labels are prices 1,...,n.
A cut i places 1,...,i below the lower marker. A cut j>=i places
j+1,...,n above the upper marker. A block is stored as (reds, blues).
"""
from itertools import combinations


def partitions(I):
    if not I:
        yield []
        return
    for size in range(2,len(I)+1,2):
        for rest in combinations(I[1:],size-1):
            S=(I[0],)+rest
            left=tuple(k for k in I if k not in S)
            b=(S[:size//2-1], S[size//2-1:])
            for tail in partitions(left):
                yield [b]+tail


def inputs(B):
    return ([x for R,_ in B for x in R],[x for _,U in B for x in U])


def valid(B):
    return all(len(R)+2==len(U) and max(R,default=0)<min(U) for R,U in B)


def low(R,U,i):
    # All available red supplies and all blue demands below the cut.
    red=set(R)
    out=[]
    pending=[]
    for x in sorted(k for k in R+U if k<=i):
        if x in red:
            pending.append(x)
        else:
            if not out or len(out[-1][1])==len(out[-1][0])+2:
                out.append((pending,[]))
                pending=[]
            out[-1][1].append(x)
    return out,pending


def high(R,U,j):
    red=set(R)
    out=[]
    ready=[]
    for x in sorted((k for k in R+U if k>j),reverse=True):
        if x in red:
            if not out or len(out[-1][1])==len(out[-1][0])+2:
                assert len(ready)>=3
                out.append(([],ready))
                ready=[]
            out[-1][0].append(x)
        else:
            ready.append(x)
    return [(r,u[:len(r)+2]) for r,u in out]


def spare(count,red,blue):
    assert count>0 and len(blue)==2*count+len(red)
    return [(red,blue[2*count-2:])]+[([],blue[2*x:2*x+2]) for x in range(count-1)]


def is_cold(b,i):
    return min(b[1])<=i


def is_hot(b,j):
    return max(b[0],default=0)>j


def compress_cold(B,i,c):
    cold=[b for b in B if is_cold(b,i)]
    if len(cold)==c:
        return B
    assert len(cold)>c
    R,U=inputs(cold)
    other=[]
    for r,u in B:
        if min(u)>i:
            # Transport every extra low red with one of its own blues.
            lowreds=[s for s in r if s<=i]
            R+=lowreds
            U+=list(u[:len(lowreds)])
            other.append(([s for s in r if s>i],u[len(lowreds):]))
    assert all(s<=i for s in R)
    new,rem=low(R,U,i)
    assert len(new)==c
    rest=[s for s in U if s>i]
    for r,u in new:
        for _ in range(len(r)+2-len(u)):
            u.append(rest.pop())
    return other+new+spare(len(cold)-c,rem,rest)


def compress_hot(B,j,d):
    hot=[b for b in B if is_hot(b,j)]
    if len(hot)==d:
        return B
    assert len(hot)>d
    R,_=inputs(hot)
    _,U=inputs(B)
    new=high(R,U,j)
    assert len(new)==d
    _,used=inputs(new)
    available=sorted(set(x for x in U if x>j)-set(used))
    other=[]
    for r,u in B:
        if max(r,default=0)<=j:
            other.append((r, [x if x<=j else available.pop() for x in u]))
    return other+new+spare(len(hot)-d,[x for x in R if x<=j],available)


def check(B,i,j):
    R,U=inputs(B)
    c=len(low(R,U,i)[0])
    d=len(high(R,U,j))
    C=compress_cold(B,i,c)
    assert valid(C)
    D=compress_hot(C,j,d)
    assert valid(D) and len(D)==len(B)
    r,u=inputs(D)
    assert sorted(r)==sorted(R) and sorted(u)==sorted(U)
    assert sum(is_cold(b,i) for b in D)==c
    assert sum(is_hot(b,j) for b in D)==d
    return c,d


def regressions():
    # The scans restricted to the original blocks can give a wrong count.
    B=[((),(2,3)),((),(4,5)),((1,6),(7,8,9,10))]
    assert len(low(*inputs(B[:2]),4)[0])==2
    assert check(B,4,5)==(1,1)
    C=[((),(1,10)),((2,),(3,4,5)),((6,),(7,8,9))]
    assert len(high(*inputs(C[1:]),1))==2
    assert check(C,1,1)==(1,1)
    print('Two restricted-union predictions 2,2 corrected to 1,1')


def run():
    regressions()
    for n in (2,4,6,8,10):
        cnt=0
        seen={}
        for B in partitions(tuple(range(1,n+1))):
            assert valid(B)
            T=tuple(sorted(inputs(B)[0]))
            for i in range(n+1):
                for j in range(i,n+1):
                    v=check(B,i,j)
                    counts=(sum(is_cold(b,i) for b in B),sum(is_hot(b,j) for b in B))
                    assert v[0]<=counts[0] and v[1]<=counts[1]
                    want,possible=seen.setdefault((T,i,j),(v,set()))
                    assert want==v
                    possible.add(counts)
                    cnt+=1
        assert all(want in possible for want,possible in seen.values())
        print('Ordinary labels',n,'partition and cut choices',cnt,
              'distinct words with cuts',len(seen),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    run()
