"""Nominal spectral audit of the frozen six-cell stage summaries."""
from fractions import Fraction as F
from pathlib import Path
import hashlib
import json
from recognition_spectral import Sample, prepare, QUARTER, compile_bank

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/E01_EXP3_CERTIFICATE.json"
PIN = "230a25d88d8b55ecfaf43be5c260fd40a3867537931fd7039a84c3e32bac9c55"
Q = F(9,10)
BUDGET = F(1,10000)


def check(ok,message):
    if not ok:
        raise RuntimeError(message)


def direct(v,u):
    # Independent exact quarter-cycle dense baseline.
    a,b = u
    cycle = ((1,0),(a,b),(a*a-b*b,2*a*b),(a,-b))
    return tuple(sum((x*Q**(i-2)**2*cycle[i%4][j] for i,x in enumerate(v)),F(0))
                 for j in range(2))


def run():
    data = SOURCE.read_bytes()
    check(hashlib.sha256(data).hexdigest()==PIN,"source pin mismatch")
    cells = json.loads(data,parse_float=F)["per_cell"]
    result = {}
    for name,cell in sorted(cells.items()):
        v = cell["transverse_by_stage"]
        check(len(v)==6,"six stage indices")
        relative = [x-v[0] for x in v]
        samples = [Sample(i,x,v[0]) for i,x in enumerate(v)]
        exact = prepare(samples,q=Q,center=2)
        sparse = prepare(samples,q=Q,center=2,budget=BUDGET)
        outputs = [direct(relative,u) for u in QUARTER]
        check([exact.at(u) for u in QUARTER]==outputs,"dense exact oracle")
        # Matched conventional sparse DC/quarter sums tie exact retained values.
        masked = [x if i in dict(sparse.retained) else F(0) for i,x in enumerate(relative)]
        check([sparse.at(u) for u in QUARTER]==[direct(masked,u) for u in QUARTER],
              "matched sparse")
        check(sparse.omitted_mass<=BUDGET,"budget")
        for u,truth in zip(QUARTER,outputs):
            check(sum((a-b)**2 for a,b in zip(truth,sparse.at(u)))<=sparse.error**2,
                  "discard enclosure")
        bank = compile_bank(range(6),QUARTER)
        weighted = tuple(x*Q**(i-2)**2 for i,x in enumerate(relative))
        check(bank.reconstruct(bank.recognize(weighted))==tuple(outputs),"exact bank")
        result[name] = {"exact_nonzero":len(exact.retained),"budget_nonzero":len(sparse.retained),
                        "discard_bound":str(sparse.error),"direct_terms":24,
                        "budget_terms":4*len(sparse.retained),"bank_rank":bank.rank}
    # Controls: zero DC does not imply zero observations; reordered samples matter.
    check(direct([1,-1],QUARTER[0]) != (0,0),"window can alter cancellation")
    v = [F(1),F(0),F(-1),F(0),F(0),F(0)]
    check(direct(v,QUARTER[1]) != direct(v[::-1],QUARTER[1]),"order control")
    check(prepare([Sample(0,F(1)),Sample(4,F(-1))]).at(QUARTER[1])==(0,0),"alias")
    return {"status":"PASS","source_sha256":PIN,"cells":result,
            "total":{"stage_values":sum(6 for _ in result),
                     "exact_nonzero":sum(x["exact_nonzero"] for x in result.values()),
                     "budget_nonzero":sum(x["budget_nonzero"] for x in result.values()),
                     "direct_terms":sum(x["direct_terms"] for x in result.values()),
                     "budget_terms":sum(x["budget_terms"] for x in result.values())},
            "limits":"Exact on serialized stage summaries only. No hard measurement bounds, Hz spectrum, battery fault classification or hardware energy result."}


if __name__ == "__main__":
    import sys
    out = json.dumps(run(),sort_keys=True,indent=2)+"\n"
    if "--verify" in sys.argv:
        check(out==(ROOT/"audits/CALCE_SPECTRAL_CERTIFICATE.json").read_text(),"receipt mismatch")
    print(out,end="")
