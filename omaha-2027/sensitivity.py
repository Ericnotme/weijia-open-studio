"""Display-only counterfactual. Do not use it to change the portfolio."""
from engine import GROUPS,load,race,verify
def thresholds():
    limits={}
    for g in GROUPS:
        f=load()
        w=race(g,f)['pick']
        if not w:
            continue
        base=round(f[w]['price']*100)
        def holds(cents):
            f[w]['price']=cents/100
            return race(g,f)['pick']==w
        # With positive cash flows and fixed peers, increasing the winner's
        # price can only worsen its yield rank relative to each rival.
        a,b=base,100*base
        if holds(b):
            continue
        while b-a>1:
            mid=(a+b)//2
            if holds(mid):
                a=mid
            else:
                b=mid
        if not holds(b-1) or holds(b):
            raise ArithmeticError('invalid threshold')
        limits[w]=b/100
    return limits
if __name__=='__main__':
    verify()
    for t,v in thresholds().items():
        p=load()[t]['price']
        print(t,format(p,'.2f'),format(v,'.2f'),format(v/p-1,'+.3%'))
