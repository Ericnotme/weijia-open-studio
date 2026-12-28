"""The example in the film. No random samples or truncated precision."""
from coordinates import tree, actual, rows, allpairs
from lattice import standard, smith, Model
from spectrum import spectrum, thresholds
from trees import eight

p, x, y = 7, 7, 8
a = [1,2,3,4,5,6]


def demo():
    print('Fixed entries and (zero-based ordinary set, threshold, initial exponent)')
    print(spectrum(0,x,y,a,paths=True))
    print('h  sum  pivots for divisor products                       positive pivots for lower products')
    vals = []
    for h in range(8):
        v = [standard(i,p**i) for i in a]+[standard(0,p**x)]
        v += [standard(p**h,p**y) if h else ((0,1),(p**y,0))]
        r,d = tree(p,v)
        assert r == a+[x,y] and d[6][7] == h
        e = actual(p,v)
        assert len(allpairs(tuple(range(8)))) == 105
        assert e == spectrum(h,x,y,a) and sum(e) == eight(r,d)
        smaller = list(Model(p,v).lower())
        assert len(smaller) == 280
        other = list(smith(smaller,p)[0])
        assert other == [0]*13+[int(h<7)]
        print(h,' ',sum(e),'',e,'   ',[t for t in other if t])
        vals.append(sum(e))
    assert vals == [57,57,57,55,51,46,41,36]
    print('At 4 -> 5 the index drops by',p**(vals[4]-vals[5]))


if __name__ == '__main__':
    demo()

