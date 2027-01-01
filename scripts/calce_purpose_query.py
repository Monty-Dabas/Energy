"""Purpose-limited record queries on the existing six-cell CALCE archive."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

from rkf_representation import load_representation

ROOT=Path(__file__).resolve().parents[1]
SOURCE_SHA="230a25d88d8b55ecfaf43be5c260fd40a3867537931fd7039a84c3e32bac9c55"


def archive():
    raw=(ROOT/"results/E01_EXP3_CERTIFICATE.json").read_bytes()
    if sha256(raw).hexdigest()!=SOURCE_SHA:
        raise ValueError("CALCE frozen source changed")
    return {k:tuple(map(F,v["transverse_by_stage"]))
            for k,v in json.loads(raw,parse_float=F)["per_cell"].items()}


def query(cell, targets, steps, *, rkf_checkout, available=None):
    """Read selected adjacent changes under the declared record reversal."""
    if (not targets or len(set(targets))!=len(targets)
            or any(type(i) is not int or not 1<=i<=5 for i in targets)
            or type(steps) is not int or not 1<=steps<=100):
        raise ValueError("distinct pair indices 1..5 and 1..100 reads required")
    data=archive()
    if cell not in data or len(data[cell])!=6:
        raise ValueError("unknown or invalid frozen cell")
    x=data[cell]
    revision,rep=load_representation(rkf_checkout)
    from applications.recognition_unified import purpose_network as pn
    from applications.recognition_unified.fast import Vector
    unit="transverse_coordinate"
    axes=tuple(rep.Axis(f"stage_{i}",unit) for i in range(1,7))
    carrier=rep.Schema("calce-six-stage-record",axes)
    I=tuple(tuple(int(i==j) for j in range(6)) for i in range(6))
    D=tuple(tuple(b-a for a,b in zip(I[i],I[i+1])) for i in range(5))
    facts={f"stage_{i+1}":rep.make_view(carrier,f"stage_{i+1}",(axes[i],),(I[i],))
           for i in range(6)}
    facts.update({f"delta_{i+1}":rep.make_view(carrier,f"delta_{i+1}",
                  (rep.Axis(f"delta_{i+1}",unit),),(D[i],)) for i in range(5)})
    target=rep.make_view(carrier,"requested-deltas",
                        tuple(rep.Axis(f"delta_{i}",unit) for i in targets),
                        tuple(D[i-1] for i in targets))
    purpose=pn.compile_purpose(target,{"reverse":rep.View(carrier,carrier,I[::-1])})
    menu={f"stage_{i}":1 for i in range(2,6)} | {f"delta_{i}":2 for i in range(1,6)}
    if available is not None:
        if not set(available)<=menu.keys():raise ValueError("unknown available recipe")
        menu={k:v for k,v in menu.items() if k in available}
    network=pn.Network(facts,tuple(pn.Recipe(k,(),(k,),v,"read") for k,v in menu.items()))
    key=SOURCE_SHA+"/"+cell
    def observation(name):
        i=int(name.split("_")[1])-1
        value=x[i] if name.startswith("stage_") else x[i+1]-x[i]
        return rep.Encoded(facts[name],key,Vector.from_values((value,)))
    initial={k:observation(k) for k in ("stage_1","stage_6")}
    def acquire(name,gives,record):
        if gives!=(name,) or record!=key:raise ValueError("unexpected archive read")
        return {name:observation(name)}
    status,records,order,unavailable,cost,_=network.resolve(purpose,initial,key,acquire)
    out={"engine_revision":revision,"source_sha256":SOURCE_SHA,"cell":cell,
         "status":status,"purpose_delta_indices":list(targets),"retained_rank":purpose.rank,
         "acquired":list(order),"catalogue_cost":cost,"outputs":[],
         "evidence_class":"FROZEN_ARCHIVE_RECORD_QUERY"}
    if status!="PASS":return out
    if unavailable:raise RuntimeError("archive read unexpectedly unavailable")
    retained=network.recognize_purpose(purpose,records,key)
    for _ in range(steps):
        out["outputs"].append(purpose.read.apply(retained).fractions())
        retained=purpose.world["reverse"].apply(retained)
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rkf-checkout",required=True)
    p.add_argument("--cell",required=True)
    p.add_argument("--deltas",type=int,nargs="+",required=True)
    p.add_argument("--steps",type=int,default=4)
    a=p.parse_args()
    print(json.dumps(query(a.cell,tuple(a.deltas),a.steps,rkf_checkout=a.rkf_checkout),
                     default=str,sort_keys=True,indent=2))


if __name__=="__main__":
    main()
