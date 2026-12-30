"""Exact robust-order recognition from frozen CALCE stage summaries."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from hashlib import sha256
import json
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "results/E01_EXP3_CERTIFICATE.json"
PIN = "230a25d88d8b55ecfaf43be5c260fd40a3867537931fd7039a84c3e32bac9c55"


def closure(edges, n):
    reach = set(edges)
    for k in range(n):
        reach |= {(i,j) for i in range(n) for j in range(n)
                  if (i,k) in reach and (k,j) in reach}
    return reach


def recognition(values, epsilon):
    if epsilon < 0 or not values or any(not 0 <= v <= 1 for v in values):
        raise ValueError("invalid normalized summary or radius")
    n = len(values)
    # Strict direction guaranteed under independent closed additive boxes.
    # Do not intersect them with [0,1]; this preserves the prior audit model.
    robust = {(i,j) for i in range(n) for j in range(n)
              if values[j] - values[i] > 2*epsilon}
    covers = {(i,j) for i,j in robust if not any(
        (i,k) in robust and (k,j) in robust for k in range(n))}
    if closure(covers,n) != robust:
        raise ValueError("unexpected order reconstruction failure")
    return robust, covers


def run():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("frozen source hash mismatch")
    data = json.loads(raw, parse_float=F)
    values = {k:v["transverse_by_stage"] for k,v in data["per_cell"].items()}
    rank_radius = min(abs(a-b)/2 for x in values.values() for a,b in combinations(x,2))
    endpoint_radius = min((x[-1]-x[0])/2 for x in values.values())
    levels = sorted({F(0), rank_radius/2, rank_radius, endpoint_radius, F(1,4)})
    out = []
    for e in levels:
        rows = {}
        for name, x in sorted(values.items()):
            robust, covers = recognition(x,e)
            rows[name] = {"known_pairs":len(robust), "cover_pairs":len(covers),
                          "unknown_pairs":15-len(robust),
                          "covers":[[i+1,j+1] for i,j in sorted(covers)],
                          "endpoint_positive":(0,5) in robust}
        out.append({"epsilon":str(e),"cells":rows,
                    "known_pairs":sum(r["known_pairs"] for r in rows.values()),
                    "cover_pairs":sum(r["cover_pairs"] for r in rows.values())})
    return {"schema":"calce-adaptive-order/1","source_sha256":PIN,
            "rank_radius":str(rank_radius),"endpoint_radius":str(endpoint_radius),
            "levels":out}


class Controls(unittest.TestCase):
    def test_actual(self):
        r=run()
        self.assertEqual((r["levels"][0]["known_pairs"],r["levels"][0]["cover_pairs"]),(90,30))
        self.assertEqual((r["levels"][1]["known_pairs"],r["levels"][1]["cover_pairs"]),(90,30))
        self.assertLess(r["levels"][2]["known_pairs"],90)
        self.assertFalse(all(v["endpoint_positive"] for v in r["levels"][3]["cells"].values()))

    def test_box_and_minimality(self):
        # Every 3-stage vector from a four-value lattice, all three radii.
        for x in product((F(0),F(1,4),F(1,2),F(1)),repeat=3):
            for e in (F(0),F(1,8),F(1,4)):
                robust, covers=recognition(x,e)
                # independent enumeration at all box vertices is exact for a
                # linear pair difference.
                worlds=[tuple(v+d for v,d in zip(x,ds))
                        for ds in product((-e,e),repeat=3)]
                reference={(i,j) for i in range(3) for j in range(3)
                           if all(w[j]>w[i] for w in worlds)}
                self.assertEqual(robust,reference)
                valid=[]
                for k in range(len(robust)+1):
                    valid.extend(sub for sub in combinations(robust,k)
                                 if closure(sub,3)==robust)
                self.assertEqual(len(covers),min(map(len,valid)))
                self.assertEqual([set(v) for v in valid if len(v)==len(covers)],[covers])

    def test_same_endpoint_negative(self):
        a=[F(0),F(1,4),F(1,2),F(1)]
        b=[F(0),F(1,2),F(1,4),F(1)]
        self.assertNotEqual(recognition(a,F(0))[0],recognition(b,F(0))[0])
        self.assertEqual(recognition([F(0),F(1,2)],F(1,4))[0],set())


if __name__ == "__main__":
    import sys
    if "--self-test" in sys.argv:
        unittest.main(argv=[sys.argv[0]])
    else:
        print(json.dumps(run(),indent=2,sort_keys=True))
