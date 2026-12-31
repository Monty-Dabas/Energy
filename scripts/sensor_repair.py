"""Exact target-relative sensor repair on a declared finite rational carrier."""
from fractions import Fraction as F
from itertools import combinations
def exact(x):
    if isinstance(x,bool) or not isinstance(x,(int,str,F)):
        raise ValueError("exact rational input required")
    return F(x)
def rows(A,n):
    A=[tuple(map(exact,r)) for r in A]
    if any(len(r)!=n for r in A): raise ValueError("incorrect width")
    return A
def rank(A,n):
    bank={}
    for r in rows(A,n):
        r=list(r)
        for p,b in sorted(bank.items()):
            if r[p]: r=[x-r[p]*y for x,y in zip(r,b,strict=True)]
        p=next((i for i,x in enumerate(r) if x),None)
        if p is not None: bank[p]=[x/r[p] for x in r]
    return len(bank)
def minimum(S,T,n):
    S,T=rows(S,n),rows(T,n)
    return rank(S+T,n)-rank(S,n)
def repair(S,T,catalogue,n):
    """Exact weighted catalogue optimum, exponential enumeration, not scalable by claim."""
    if type(n) is not int or n<1: raise ValueError("positive dimension")
    S,T=rows(S,n),rows(T,n)
    cat=[(tuple(map(exact,r)),exact(c)) for r,c in catalogue]
    if any(len(r)!=n or c<=0 for r,c in cat) or len(cat)>16:
        raise ValueError("positive costs, compatible rows, at most 16 candidates")
    deficit=minimum(S,T,n)
    best=None
    for k in range(len(cat)+1):
        for ids in combinations(range(len(cat)),k):
            cost=sum((cat[i][1] for i in ids),F(0))
            key=(cost,k,ids)
            if (best is None or key<best) and minimum(S+[cat[i][0] for i in ids],T,n)==0: best=key
    return {"unrestricted_min":deficit,"chosen":None if best is None else best[2],"cost":None if best is None else best[0]}
def decoder(S,T,n):
    """Return coefficients of each target in original observation rows, or refuse."""
    S,T=rows(S,n),rows(T,n); m=len(S);bank={}
    for i,row in enumerate(S):
        r=list(row); c=[F(j==i) for j in range(m)]
        for p,(b,h) in sorted(bank.items()):
            z=r[p];r=[x-z*y for x,y in zip(r,b,strict=True)];c=[x-z*y for x,y in zip(c,h,strict=True)]
        p=next((j for j,x in enumerate(r) if x),None)
        if p is not None:
            z=r[p];bank[p]=([x/z for x in r],[x/z for x in c])
    D=[]
    for row in T:
        r=list(row); c=[F(0)]*m
        for p,(b,h) in sorted(bank.items()):
            z=r[p];r=[x-z*y for x,y in zip(r,b,strict=True)];c=[x+z*y for x,y in zip(c,h,strict=True)]
        if any(r): raise ValueError("target blind")
        D.append(tuple(c))
    return D
def dot(x,y):return sum((a*b for a,b in zip(x,y,strict=True)),F(0))
