"""Deterministic rank-stability margins on frozen CALCE stage summaries."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from hashlib import sha256
import json
SOURCE=Path(__file__).resolve().parents[1]/"results/E01_EXP3_CERTIFICATE.json"

def margins(stages):
    if len(stages)!=6 or any(x<0 or x>1 for x in stages): raise ValueError("six normalized shares required")
    pairs=[(j+1,i+1,stages[j]-stages[i]) for i,j in combinations(range(6),2)]
    # All pair signs are preserved for |delta_i|< min |difference|/2.
    # At equality, opposite perturbations can tie the closest pair.
    radius=min(abs(d) for _,_,d in pairs)/2
    return {"rank_pattern":[{"from":i,"to":j,"difference":d} for j,i,d in pairs],
            "inversions":sum(d<0 for _,_,d in pairs),"ties":sum(d==0 for _,_,d in pairs),
            "rank_open_radius":radius,"endpoint_increase":stages[-1]-stages[0],
            "endpoint_open_radius":max(F(0),(stages[-1]-stages[0])/2)}

def run():
    raw=SOURCE.read_bytes()
    data=json.loads(raw,parse_float=F)
    rows={name:margins(d["transverse_by_stage"]) for name,d in data["per_cell"].items()}
    return {"schema":"calce-retained-rank-margin/1","source_byte_sha256":sha256(raw).hexdigest(),
            "per_cell":rows,"all_cells_rank_open_radius":min(x["rank_open_radius"] for x in rows.values()),
            "all_cells_endpoint_open_radius":min(x["endpoint_open_radius"] for x in rows.values())}

def self_test():
    x=run()
    assert len(x["per_cell"])==6
    assert x["per_cell"]["CS2_34"]["inversions"]==1
    assert sum(v["inversions"] for v in x["per_cell"].values())==1
    assert x["all_cells_rank_open_radius"]>0
    assert x["all_cells_endpoint_open_radius"]>x["all_cells_rank_open_radius"]
    # Same endpoints, different histories and rank pattern.
    a=margins(list(map(F,["0","1/5","2/5","3/5","4/5","1"])))
    b=margins(list(map(F,["0","2/5","1/5","3/5","4/5","1"])))
    assert a["endpoint_increase"]==b["endpoint_increase"] and a["inversions"]!=b["inversions"]
    assert margins([F(0)]*6)["rank_open_radius"]==0

if __name__=="__main__":
    import sys
    if "--self-test" in sys.argv:
        self_test()
        print("PASS: rank and endpoint margins and same-endpoint negative control")
    else:
        print(json.dumps(run(),default=str,indent=2,sort_keys=True))
