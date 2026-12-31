"""Same frozen CALCE queries; sparse kernels for both URE and conventional baseline."""
from applications.recognition_unified import engine as u
from applications.recognition_unified.fast import Session,Kernel,Vector
from pathlib import Path
from fractions import Fraction as F
from hashlib import sha256
from time import perf_counter_ns
from statistics import median
import json,sys
ROOT=Path(__file__).resolve().parents[1]
def check(b):
    if not b:raise RuntimeError("CALCE fast replay mismatch")
def run(bench=False):
    I=[tuple(F(i==j) for j in range(6)) for i in range(6)]
    S=[I[0],I[-1]];T=[tuple(b-a for a,b in zip(I[i],I[i+1])) for i in range(5)]
    A={"reverse":I[::-1]};C=[(I[i],1) for i in range(1,5)]+[(r,2) for r in T];args=(6,S,T,A,C,{"reverse":1})
    old=u.compile_contract(*args);fast=Session(*args);check(fast.status=="PASS" and fast.rank==5)
    raw=(ROOT/"results/E01_EXP3_CERTIFICATE.json").read_bytes();sha=sha256(raw).hexdigest()
    check(sha=="230a25d88d8b55ecfaf43be5c260fd40a3867537931fd7039a84c3e32bac9c55")
    X=[tuple(map(F,r["transverse_by_stage"])) for r in json.loads(raw,parse_float=F)["per_cell"].values()]
    Y=[(x,u.mv(old["acquisition"],x)) for x in X]
    full_step=Kernel.compile(A["reverse"],6);full_read=Kernel.compile(T,6)
    # Optimized conventional reduced baseline: exact signed reversal of differences.
    def replay(kind,n):
        out=[]
        for x,y in Y:
            if kind=="v1":
                z=u.acquire(old,y)
                for _ in range(n):out.append(u.read(old,z));z=u.advance(old,z,"reverse")
            elif kind=="v11":
                z=fast.acquire(y)
                for _ in range(n):out.append(fast.read(z));z=fast.advance(z,"reverse")
            elif kind=="full":
                z=Vector.from_values(x)
                for _ in range(n):out.append(full_read.apply(z).fractions());z=full_step.apply(z)
            else:
                z=full_read.apply(Vector.from_values(x))
                for _ in range(n):out.append(z.fractions());z=Vector(tuple(-v for v in z.numerators[::-1]),z.denominator)
        return out
    kinds=("v1","v11","full","reduced")
    for n in (4,100):
        ref=replay("full",n)
        for k in kinds:check(replay(k,n)==ref)
        if bench:
            times={k:[] for k in kinds}
            for _ in range(3):
                for k in kinds:
                    t=perf_counter_ns()
                    for j in range(15):replay(k,n)
                    times[k].append(perf_counter_ns()-t)
            print(json.dumps({"steps":n,"15_replays_median_ns":{k:median(v) for k,v in times.items()}},sort_keys=True),file=sys.stderr)
    return {"schema":"calce-ure-v11/1","source_sha256":sha,"short_vector_outputs":24,"long_vector_outputs":600,"long_steps":100,"memory_rank":fast.rank,"matched_reduced_rank":5,"physical_joules_measured":False}
if __name__=="__main__":
    raw=json.dumps(run("--benchmark" in sys.argv),sort_keys=True,indent=2)+"\n"
    if "--verify" in sys.argv:check(raw==(ROOT/"audits/CALCE_FAST_UNIFIED_CERTIFICATE.json").read_text())
    print(raw,end="")
