from sensor_repair import minimum,repair,decoder,dot
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
from hashlib import sha256
import json,sys
ROOT=Path(__file__).resolve().parents[1]
def check(p):
    if not p: raise RuntimeError("sensor control failed")
def ref_rank(A,n):
    # Independent column-oriented elimination.
    cols=[[F(r[j]) for r in A] for j in range(n)];k=0
    for i in range(len(A)):
        j=next((j for j in range(k,n) if cols[j][i]),None)
        if j is None:continue
        cols[k],cols[j]=cols[j],cols[k]
        for j in range(k+1,n):
            z=cols[j][i]/cols[k][i];cols[j]=[a-z*b for a,b in zip(cols[j],cols[k],strict=True)]
        k+=1
    return k
def run():
    source=ROOT/"results/E01_EXP3_CERTIFICATE.json"; raw=source.read_bytes()
    digest=sha256(raw).hexdigest()
    check(digest=="230a25d88d8b55ecfaf43be5c260fd40a3867537931fd7039a84c3e32bac9c55")
    data=json.loads(raw,parse_float=F)
    n=6; I=[tuple(F(i==j) for i in range(n)) for j in range(n)]
    S=[I[0],I[5]]
    T=[tuple(b-a for a,b in zip(I[j],I[j+1])) for j in range(n-1)]
    cat=[(I[i],1) for i in range(1,5)]+[(T[i],2) for i in range(5)]
    got=repair(S,T,cat,n)
    # Reference all subsets, independent column rank; identical catalogue, costs and targets.
    feasible=[]
    for k in range(len(cat)+1):
        for ids in combinations(range(len(cat)),k):
            B=S+[cat[i][0] for i in ids]
            if ref_rank(B+T,n)==ref_rank(B,n):feasible.append((sum(cat[i][1] for i in ids),k,ids))
    best=min(feasible);check((got["cost"],len(got["chosen"]),got["chosen"])==best)
    B=S+[cat[i][0] for i in got["chosen"]];D=decoder(B,T,n)
    check(got["unrestricted_min"]==4 and len(B)==6)
    for name,rec in data["per_cell"].items():
        x=tuple(map(F,rec["transverse_by_stage"]))
        y=[dot(r,x) for r in B];check([dot(r,y) for r in D]==[dot(r,x) for r in T])
    # Endpoint collision: observed values same but hidden stage changes.
    v=I[2];check(not any(dot(r,v) for r in S) and any(dot(r,v) for r in T))
    try:decoder(S,T,n)
    except ValueError:pass
    else:raise RuntimeError("blind decoder accepted")
    restricted=repair([],[(1,0)],[((1,1),1),((0,1),1)],2)
    check(restricted["unrestricted_min"]==1 and len(restricted["chosen"])==2)
    check(repair([],[(1,0)],[((0,1),1)],2)["chosen"] is None)
    count=0
    for vals in product((-1,0,1),repeat=6):
        s=[vals[:2]];t=[vals[2:4],vals[4:]]
        check(minimum(s,t,2)==ref_rank(s+t,2)-ref_rank(s,2));count+=1
    return {"schema":"calce-sensor-repair/1","source_sha256":digest,"cells":len(data["per_cell"]),
       "target":"all five adjacent stage differences","present_coordinates":2,"extra_unrestricted":got["unrestricted_min"],
       "chosen_catalogue_indices":got["chosen"],"cost_units":str(got["cost"]),"matched_baseline_cost_units":str(best[0]),
       "rank_controls":count,"catalogue_subsets":2**len(cat),"negative_controls":4,
       "physical_sensors_validated":False,"physical_joules_measured":False,
       "implementation_sha256":sha256(Path(__file__).with_name("sensor_repair.py").read_bytes()).hexdigest()}
if __name__=="__main__":
    if sys.version_info[:2]!=(3,12):raise RuntimeError("Python 3.12 required")
    s=json.dumps(run(),indent=2,sort_keys=True)+"\n"
    if "--verify" in sys.argv:check(s==(ROOT/"audits/CALCE_SENSOR_REPAIR_CERTIFICATE.json").read_text())
    print(s,end="")
