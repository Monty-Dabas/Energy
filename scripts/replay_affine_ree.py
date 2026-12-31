"""Exact calibration-transport audit, not a physical energy measurement."""
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
from replay_calce_recognition_order import SOURCE, PIN, closure, recognition
from hashlib import sha256

def require(ok, message):
    if not ok:
        raise ValueError(message)

def decode(y,s,b,eta):
    require(s != 0 and eta >= 0, "unidentifiable or invalid chart")
    return (y-b)/s, eta/abs(s)

def order(boxes):
    n=len(boxes)
    rel={(i,j) for i,(x,e) in enumerate(boxes) for j,(z,f) in enumerate(boxes) if z-f>x+e}
    covers={(i,j) for i,j in rel if not any((i,k) in rel and (k,j) in rel for k in range(n))}
    require(closure(covers,n)==rel,"closure")
    return rel,covers

def build():
    raw=SOURCE.read_bytes()
    require(sha256(raw).hexdigest()==PIN,"source changed")
    cells=json.loads(raw,parse_float=F)["per_cell"]
    radius=min(abs(a-b)/2 for row in cells.values() for i,a in enumerate(row["transverse_by_stage"]) for b in row["transverse_by_stage"][i+1:])
    levels=[]
    for e in (F(0),radius/2,radius):
        total=cover=0
        for row in cells.values():
            x=row["transverse_by_stage"]
            charts=[(F((-1)**i*(i+1)), F(i,7)) for i in range(len(x))]
            boxes=[decode(s*v+b,s,b,abs(s)*e) for v,(s,b) in zip(x,charts)]
            a,c=order(boxes)
            require((a,c)==recognition(x,e),"chart transport differs")
            total+=len(a);cover+=len(c)
        levels.append({"radius":str(e),"strict_pairs":total,"cover_pairs":cover})
    checks=0
    for x in product((F(0),F(1,2),F(1)),repeat=3):
        for e in product((F(0),F(1,4)),repeat=3):
            boxes=list(zip(x,e))
            a,c=order(boxes)
            worlds=[tuple(v+sign*r for (v,r),sign in zip(boxes,signs)) for signs in product((-1,1),repeat=3)]
            oracle={(i,j) for i in range(3) for j in range(3) if all(w[j]>w[i] for w in worlds)}
            require(a==oracle,"heterogeneous reference")
            checks+=1
    require(order([(F(0),F(1,4)),(F(1,2),F(1,4))])[0]==set(),"touching intervals")
    require(order([(F(0),F(0)),(F(-1),F(0))])[0]!={(0,1)},"uncorrected sign")
    try: decode(F(0),F(0),F(0),F(0))
    except ValueError: pass
    else: raise ValueError("singular chart accepted")
    return {"schema":"calce-affine-ree/1","source_sha256":PIN,"levels":levels,
            "heterogeneous_vertex_reference_cases":checks,"negative_controls":3,
            "ree":{"all_pair_comparisons_below_margin":90,"cover_comparisons":30,
                   "matched_conventional_cover_comparisons":30,
                   "break_even_extra_overhead_in_equal_comparison_cost_units":60,
                   "physical_joules_measured":False}}

if __name__=="__main__":
    import sys
    p=Path(__file__).resolve().parents[1]/"audits/CALCE_AFFINE_REE.json"
    out=json.dumps(build(),sort_keys=True,indent=2)+"\n"
    if "--write" in sys.argv: p.write_text(out)
    else: require(p.read_text()==out,"certificate differs"); print(out)
