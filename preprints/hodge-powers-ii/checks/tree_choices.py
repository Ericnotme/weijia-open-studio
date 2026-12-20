"""Tests for Note IX, using the standard library only.

A rooted tree is a triple (red,blue,children), colours counted at the node.
Ignore edge lengths in the first test, which examines the obstruction to
finding distinct fixed directions at a vertex of positive defect.
The second test uses actual lengths and checks the cost formulas directly.
"""
from collections import Counter
from functools import cache
from itertools import combinations
from random import Random


@cache
def counts(node):
    a,b,children = node
    for c in children:
        r,s = counts(c)
        a += r
        b += s
    return a,b


@cache
def children_of(p,red,blue,degree):
    """Multisets of at most degree child trees with the specified total."""
    if red+blue == 0:
        return ((),)
    if degree == 0:
        return ()
    out=[]
    for a in range(red+1):
        for b in range(blue+1):
            if a+b == 0:
                continue
            tails=children_of(p,red-a,blue-b,degree-1)
            if not tails:
                continue
            # If this is a single child there must be at least one
            # local label at its parent. Reject an unmarked unary node
            # before the recursion, below.
            for first in trees(p,a,b):
                for t in tails:
                    if not t or first <= t[0]:
                        out.append((first,)+t)
    return tuple(out)


@cache
def trees(p,red,blue):
    """All reduced non-root trees. The parent uses one direction."""
    assert red+blue
    out=[]
    for r,b in ((0,0),(1,0),(0,1),(1,1),(2,0),(0,2)):
        if r>red or b>blue:
            continue
        if r+b:
            out.extend((r,b,t) for t in children_of(p,red-r,blue-b,p))
            continue
        # An unmarked node has at least two children. Generate the
        # first strictly smaller subtree separately to avoid circularity.
        for i in range(red+1):
            for j in range(blue+1):
                if not 0 < i+j < red+blue:
                    continue
                for first in trees(p,i,j):
                    for t in children_of(p,red-i,blue-j,p-1):
                        if t and first <= t[0]:
                            out.append((0,0,(first,)+t))
    assert len(out)==len(set(out))
    return tuple(out)


def excess(c):
    r,b=counts(c)
    return r-b


def defect(node,p):
    """Sum of defects at precisely the blue positions."""
    total=counts(node)[1]
    def sub(t):
        _,b,cs=t
        degree=(counts(t)[1]<total)+sum(counts(c)[1]>0 for c in cs)
        return (max(0,b+degree-p-1) if b else 0)+sum(sub(c) for c in cs)
    return sub(node)


def balanced_routes(t,path=()):
    """Every vertex reached only through edges with equal counts."""
    yield path,t
    for i,c in enumerate(t[2]):
        if excess(c)==0:
            yield from balanced_routes(c,path+(i,))


def exchange(t,path):
    def to_blue(node,q):
        r,b,ch=node
        if not q:
            assert r
            return r-1,b+1,ch
        return r,b,tuple(to_blue(c,q[1:]) if i==q[0] else c
                         for i,c in enumerate(ch))
    r,b,cs=to_blue(t,path)
    return r+1,b-1,cs


def shapes():
    outcomes=Counter()
    single=(0,1,())
    exceptional=(1,1,tuple(sorted([single,single,(2,0,(single,single))])))
    for p in (2,3):
        for m in (2,3,4):
            for r,b in ((0,1),(1,1),(0,2)):
                for cs in children_of(p,m-1-r,m+1-b,p+1):
                    root=(r,b,cs)
                    assert counts(root)==(m-1,m+1)
                    outcomes[p,'all']+=1
                    if b+sum(counts(c)[1]>0 for c in cs)<=p+1:
                        continue
                    outcomes[p,'crowded']+=1
                    routes=list(balanced_routes(root))
                    if any(excess(c)>0 for _,t in routes for c in t[2]):
                        outcomes[p,'negative']+=1
                        continue
                    # A swap along an equal route preserves the cost for
                    # all positive edge lengths. Recompute the full defect.
                    if any(defect(exchange(root,h),p)<defect(root,p)
                           for h,t in routes if h and t[0]):
                        outcomes[p,'switch']+=1
                        continue
                    assert p==2 and m==4 and root==exceptional,root
                    outcomes[p,'exception']+=1
    assert outcomes[2,'exception']==1 and outcomes[3,'exception']==0
    for p in (2,3):
        a,b,c,d,e=[outcomes[p,k] for k in
                   ('all','crowded','negative','switch','exception')]
        assert b==c+d+e
        print('p=%d: %d rooted coloured skeletons, %d crowded: '
              '%d negative paths, %d switches, %d exceptional'%(p,a,b,c,d,e))


def common(x,y):
    for i,(a,b) in enumerate(zip(x,y)):
        if a!=b:
            return i
    return min(len(x),len(y))


def weighted(rng,n,p):
    # Sample vertices as words. Repeats and internal labels are allowed.
    x=[tuple(rng.randrange(p+(j==0)) for j in range(rng.randrange(8)))
       for _ in range(n)]
    for i in range(1,n):
        if rng.randrange(3)==0:
            q=x[rng.randrange(i)]
            x[i]=q[:rng.randint(0,len(q))]
    edges={a[:j]:rng.randint(1,41) for a in x for j in range(1,len(a)+1)}
    def depth(a):
        return sum(edges[a[:j]] for j in range(1,len(a)+1))
    d=[[depth(a[:common(a,b)]) for b in x] for a in x]
    I=frozenset(range(n))
    h=[d[i][i] for i in I]
    edges=list(combinations(I,2))
    def cost(U,T):
        return (sum(h[i] for i in T)+sum(d[i][j] for i,j in edges
                if i in U and j in U and ((i in T)==(j in T))))
    @cache
    def options(U):
        table={frozenset(c):cost(U,frozenset(c))
               for c in combinations(U,len(U)//2-1)}
        return table,min(table.values())
    def L(U,T,i):
        return h[i]+sum((1 if j in T else -1)*d[i][j] for j in U if j!=i)
    tab,lowest=options(I)
    colors=deletions=0
    for T,a in tab.items():
        B=I-T
        f=[L(I,T,i) for i in I]
        possible=True
        for i in T:
            for j in B:
                delta=f[j]-f[i]-2*d[i][j]
                assert a+delta == tab[T^{i,j}]
                possible=possible and delta>=0
        assert possible==(a==lowest)
        # An independent formula in pairwise distances.
        val=sum(h[i]+h[j]-2*d[i][j] for i,j in edges if (i in T)==(j in T))
        assert 2*a+val==(n//2)*sum(h)
        if not possible:
            continue
        colors+=1
        for i in T:
            best=min(f[j]-2*d[i][j] for j in B)
            for j in B:
                if f[j]-2*d[i][j]==best:
                    sub,opt=options(I-{i,j})
                    assert sub[T-{i}]==opt
                    deletions+=1
    for seq in combinations(I,n//2):
        U=frozenset(seq)
        assert min(tab[U-{i}] for i in U)<=cost(I,U)
    return len(tab),colors,deletions


def lengths():
    rng=Random(20261220)
    runs=[weighted(rng,n,p) for n,trials in ((4,90),(6,90),(8,130),(10,75),(12,20))
          for p in (2,3,5,11) for _ in range(trials)]
    print('weighted trees: %d samples, %d colourings, %d optimal, %d deletions'
          %((len(runs),)+tuple(map(sum,zip(*runs)))))


if __name__=='__main__':
    shapes()
    lengths()
