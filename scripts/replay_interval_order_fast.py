"""Frozen CALCE replay, exact conventional oracle and synthetic controls."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from replay_calce_recognition_order import SOURCE, PIN, closure
from replay_affine_ree import decode, order
from interval_order_fast import covers

def need(v,msg):
    if not v:raise ValueError(msg)

def compare(xs):
    ref,old=order([((l+u)/2,(u-l)/2) for l,u in xs])
    new=covers(xs)
    need(new==old,"cover mismatch")
    need(closure(new,len(xs))==ref,"closure mismatch")
    return len(ref),len(new)

def build():
    raw=SOURCE.read_bytes()
    need(sha256(raw).hexdigest()==PIN,"source changed")
    data=json.loads(raw,parse_float=F)["per_cell"]
    radius=min(abs(a-b)/2 for row in data.values() for i,a in enumerate(row["transverse_by_stage"]) for b in row["transverse_by_stage"][i+1:])
    levels=[]
    for e in (F(0),radius/2,radius,F(1,4)):
        totals=[0,0]
        for row in data.values():
            xs=[]
            for i,v in enumerate(row["transverse_by_stage"]):
                s=F((-1)**i*(i+1)); b=F(i,7)
                x,r=decode(s*v+b,s,b,abs(s)*e)
                xs.append((x-r,x+r))
            a,c=compare(xs)
            totals[0]+=a;totals[1]+=c
        levels.append({"radius":str(e),"strict_pairs":totals[0],"cover_pairs":totals[1]})
    need([levels[0]["strict_pairs"],levels[0]["cover_pairs"]]==[90,30],"frozen counts")
    vals=[(F(i),F(j)) for i in range(5) for j in range(i,5)]
    cases=0
    for xs in product(vals,repeat=3):
        compare(xs);cases+=1
    need(covers([(0,1),(1,2)])==set(),"touching alias")
    need(covers([(0,0),(1,1),(2,2)])=={(0,1),(1,2)},"transitive edge")
    try:covers([(1,0)])
    except ValueError:pass
    else:raise ValueError("reversed interval accepted")
    # A matched, sorted conventional interval-order cover is the same criterion.
    # Work counts below are input sizes / output edges, not elapsed-time estimates.
    scaling=[]
    for n in (32,128,512,2048):
        for family,xs,want in (("chain",[(i,i) for i in range(n)],n-1),
                               ("antichain",[(0,1)]*n,0),
                               ("two_layers",[(0,0)]*(n//2)+[(1,1)]*(n-n//2),(n//2)*(n-n//2))):
            # Avoid allocating a million edges for a synthetic certificate; cap dense test.
            if family=="two_layers" and n>128:continue
            actual=len(covers(xs))
            need(actual==want,"scaling family")
            scaling.append({"family":family,"intervals":n,"output_edges":actual})
    return {"schema":"calce-fast-cover/1","source_sha256":PIN,"levels":levels,
            "synthetic_matched_cases":cases,"negative_controls":3,
            "scaling":scaling,"complexity":"O(n log n + K) exact-comparison model",
            "source_code_sha256":sha256(Path(__file__).with_name("interval_order_fast.py").read_bytes()).hexdigest(),
            "physical_joules_measured":False}
if __name__=="__main__":
    print(json.dumps(build(),sort_keys=True,indent=2))
