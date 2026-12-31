"""CALCE retrospective record-query service; not a physical dynamic model."""
import json,sys,time,tracemalloc
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from applications.recognition_unified import engine as u
from sensor_repair import repair,decoder,dot
ROOT=Path(__file__).resolve().parents[1]
def check(x):
    if not x:raise RuntimeError("CALCE URE comparison failed")
def measure(fn):
    t=time.perf_counter_ns()
    for _ in range(200):fn()
    ns=time.perf_counter_ns()-t
    tracemalloc.start();fn();peak=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
    return {"200_replays_ns":ns,"one_replay_peak_python_bytes":peak}
def run(bench=False):
    raw=(ROOT/"results/E01_EXP3_CERTIFICATE.json").read_bytes()
    source=sha256(raw).hexdigest()
    check(source=="230a25d88d8b55ecfaf43be5c260fd40a3867537931fd7039a84c3e32bac9c55")
    data=json.loads(raw,parse_float=F)
    I=[tuple(F(i==j) for j in range(6)) for i in range(6)]
    S=[I[0],I[-1]]
    T=[tuple(b-a for a,b in zip(I[i],I[i+1],strict=True)) for i in range(5)]
    C=[(I[i],1) for i in range(1,5)]+[(r,2) for r in T]
    # Reversing the record order is an explicitly declared query transformation.
    A={"reverse":I[::-1]}
    start=time.perf_counter_ns();m=u.compile_contract(6,S,T,A,C,{"reverse":1});compile_ns=time.perf_counter_ns()-start
    ref=repair(S,T,C,6)
    check(m["status"]=="PASS" and m["memory_rank"]==5 and m["cost"]==ref["cost"]==4 and m["chosen"]==ref["chosen"])
    X=[tuple(map(F,r["transverse_by_stage"])) for r in data["per_cell"].values()]
    def full():
        return [tuple(u.mv(T,x if k%2==0 else x[::-1]) for k in range(4)) for x in X]
    # Matched conventional difference-state baseline: reverse negates and reverses differences.
    def reduced():
        out=[]
        for x in X:
            z=u.mv(T,x); a=[]
            for _ in range(4):a.append(z);z=tuple(-v for v in z[::-1])
            out.append(tuple(a))
        return out
    def unified():
        out=[]
        for x in X:
            z=u.acquire(m,u.mv(m["acquisition"],x));a=[]
            for _ in range(4):a.append(u.read(m,z));z=u.advance(m,z,"reverse")
            out.append(tuple(a))
        return out
    oracle=full();check(oracle==unified()==reduced())
    blind=u.compile_contract(6,S,T,A,[],{"reverse":1})
    check(blind["status"]=="FAIL" and blind["unrestricted_extra"]==4)
    if bench:print(json.dumps({"compile_ns":compile_ns,"full":measure(full),"conventional_reduced":measure(reduced),"unified":measure(unified)},indent=2),file=sys.stderr)
    return {"schema":"calce-ure/1","source_sha256":source,"ure_engine_sha256":sha256(Path(u.__file__).read_bytes()).hexdigest(),
            "cells":len(X),"matched_vectors":len(X)*4,"matched_scalar_outputs":len(X)*4*5,
            "full_coordinates":6,"retained_coordinates":5,"matched_reduced_coordinates":5,
            "additional_channels":4,"catalogue_subsets":m["catalogue_subsets"],"matched_cost":str(ref["cost"]),
            "blind_control":True,"physical_joules_measured":False,"physical_sensors_validated":False}
if __name__=="__main__":
    raw=json.dumps(run("--benchmark" in sys.argv),sort_keys=True,indent=2)+"\n"
    if "--verify" in sys.argv:check(raw==(ROOT/"audits/CALCE_UNIFIED_CERTIFICATE.json").read_text())
    print(raw,end="")
