"""Output-sensitive exact interval-order covers on the admitted CALCE charts."""
from bisect import bisect_right
from fractions import Fraction as F

def covers(intervals):
    """Return labeled cover edges. Inputs are exact closed intervals."""
    xs=list(intervals)
    for l,u in xs:
        if not all(isinstance(v,(int,F)) and not isinstance(v,bool) for v in (l,u)) or l>u:
            raise ValueError("invalid exact interval")
    ordered=sorted(range(len(xs)),key=lambda i:(xs[i][0],i))
    lower=[xs[i][0] for i in ordered]
    n=len(xs)
    suffix=[None]*(n+1)
    for k in range(n-1,-1,-1):
        u=xs[ordered[k]][1]
        suffix[k]=u if suffix[k+1] is None else min(u,suffix[k+1])
    out=set()
    for i,(_,u) in enumerate(xs):
        a=bisect_right(lower,u)
        if a==n:continue
        b=bisect_right(lower,suffix[a],a)
        for k in range(a,b):
            out.add((i,ordered[k]))
    return out
