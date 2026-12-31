"""Exact two-grid audit of frozen CALCE nominal stage summaries."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import json
from recognition_spectral.grid import compile_pair, energy

ROOT=Path(__file__).resolve().parents[1]
PIN="230a25d88d8b55ecfaf43be5c260fd40a3867537931fd7039a84c3e32bac9c55"


def require(ok,msg):
    if not ok:
        raise ValueError(msg)


def build():
    raw=(ROOT/"results/E01_EXP3_CERTIFICATE.json").read_bytes()
    require(sha256(raw).hexdigest()==PIN,"source changed")
    cells=json.loads(raw,parse_float=F)["per_cell"]
    p=compile_pair(range(6),3,4)
    results={}
    for name,cell in sorted(cells.items()):
        v=tuple((x-cell["transverse_by_stage"][0])*F(9,10)**(i-2)**2
                for i,x in enumerate(cell["transverse_by_stage"]))
        b=p.observe(v)
        direct={(side,r):sum((a for i,a in enumerate(v) if i%mod==r),F(0))
                for side,mod in enumerate((3,4)) for r in range(mod)}
        require(b==direct,"matched conventional sums")
        c=p.certify(b)
        require(p.recover(p.decode(p.encode(b)))==v,"exact inverse")
        require(sum(x*x for x in v)<=c["coefficient_energy_upper"],"absolute energy bound")
        require(c["status"]=="NONZERO","expected stage variation")
        results[name]={"rank":p.rank,"minimum_channels":p.rank,"occupied_bins":len(p.vertices),
                       "coefficient_energy":str(sum(x*x for x in v)),
                       "coefficient_energy_upper":str(c["coefficient_energy_upper"])}
    blind=compile_pair(range(6),2,3)
    require(blind.certify(blind.observe((-1,-1,0,1,1,0)))["status"]=="BLIND_ZERO_POSSIBLE","blind negative")
    return {"status":"PASS","source_sha256":PIN,"cells":results,"source_stage_values":6*len(cells),
            "raw_grid_bins":len(p.vertices)*len(cells),"minimum_grid_channels":p.rank*len(cells),
            "matched_direct_pointwise_values":6*len(cells),"inverse_energy_factor":p.inverse_energy_factor,
            "limits":"Nominal serialized stage summaries, not physical Hz, real uncertainty, battery decisions or joules."}


if __name__=="__main__":
    import sys
    out=json.dumps(build(),indent=2,sort_keys=True)+"\n"
    if "--verify" in sys.argv:
        require(out==(ROOT/"audits/CALCE_MODULAR_GRID_CERTIFICATE.json").read_text(),"receipt mismatch")
    print(out,end="")
