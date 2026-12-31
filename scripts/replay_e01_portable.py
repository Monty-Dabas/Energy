"""Verify frozen E01 bytes, then replay separately with four explicit binary64 envelopes.
All other fields remain exact. Never regenerate or overwrite committed evidence.
"""
import copy,hashlib,json,math,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FROZEN="c1c38ebe9975b319c24f1641fb6af0d838ba9bd4393d5c7ef1f7f34afa519930"
E="E01E_CUT_SQUARE_LOCALIZATION"
# Scoped to four observed floating reductions on independent runner architectures.
ABS={(E,"clean_transverse_share"):1e-28,(E,"identity_max_rel_residual"):1e-28}
ULPS={(E,"aged_cell","transverse_share"):128,(E,"voltage_sensor_fault","transverse_share"):128}
def ensure(b,msg):
    if not b:raise RuntimeError(msg)
def pin(d):
    return hashlib.sha256(json.dumps({k:v for k,v in d.items() if k!="_pin"},sort_keys=True).encode()).hexdigest()
def compare(a,b,path=()):
    if isinstance(a,dict):
        ensure(type(b) is dict and a.keys()==b.keys(),f"keys changed: {path}")
        for k in a:
            if path or k!="_pin":compare(a[k],b[k],path+(k,))
    elif path in ABS or path in ULPS:
        ensure(type(a) in (int,float) and type(b) in (int,float) and math.isfinite(a) and math.isfinite(b),f"nonfinite {path}")
        limit=ABS[path] if path in ABS else ULPS[path]*math.ulp(a)
        ensure(abs(a-b)<=limit,f"rounding envelope exceeded {path}: {a} != {b}")
    else:
        ensure(type(a) is type(b) and a==b,f"exact field changed {path}")
def validate(a,b):
    ensure(a["_pin"]==pin(a) and b["_pin"]==pin(b),"invalid certificate pin")
    compare(a,b)
    q=b[E]
    ensure(q["status"]=="PASS_CONTROL" and 0<=q["clean_transverse_share"]<1e-12
           and 0<=q["identity_max_rel_residual"]<1e-12
           and q["aged_cell"]["transverse_share"]>1e-6
           and q["voltage_sensor_fault"]["transverse_share"]>1e-6
           and q["voltage_sensor_fault"]["channel1_pair_share"]>0.999
           and q["aged_cell"]["channel1_pair_share"]<0.9,"E01E semantic control failed")
def negative_tests(frozen):
    for path,value in [((E,"clean_transverse_share"),1e-20),((E,"status"),"FAIL_CONTROL"),((E,"identity_max_rel_residual"),float("nan"))]:
        bad=copy.deepcopy(frozen);bad[path[0]][path[1]]=value;bad["_pin"]=pin(bad)
        try:validate(frozen,bad)
        except RuntimeError:pass
        else:raise RuntimeError("negative control accepted")
    bad=copy.deepcopy(frozen);bad["_pin"]="0"*64
    try:validate(frozen,bad)
    except RuntimeError:pass
    else:raise RuntimeError("forged pin accepted")
def main():
    src=ROOT/"results/E01_CERTIFICATE.json";raw=src.read_bytes()
    ensure(hashlib.sha256(raw).hexdigest()==FROZEN,"frozen bytes changed")
    frozen=json.loads(raw);negative_tests(frozen)
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td);campaign=tmp/"campaigns/E01_CELL_CHART_AUDIT";campaign.mkdir(parents=True)
        for f in ("run_e01.py","e01_core.py"):shutil.copy2(ROOT/"campaigns/E01_CELL_CHART_AUDIT"/f,campaign/f)
        subprocess.run([sys.executable,str(campaign/"run_e01.py")],check=True)
        replay=json.loads((tmp/"results/E01_CERTIFICATE.json").read_bytes())
        validate(frozen,replay)
        print("E01 frozen bytes verified; replay",replay["_pin"],"strict 4-leaf binary64 envelope; all other fields exact")
    ensure(src.read_bytes()==raw,"frozen evidence modified")
if __name__=="__main__":main()
