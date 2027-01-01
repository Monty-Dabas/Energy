"""Check only the new purpose interface against the existing archive and repair."""
from itertools import combinations
import os
from pathlib import Path
import unittest

from calce_purpose_query import archive,query
from sensor_repair import repair


@unittest.skipUnless(os.environ.get("ENERGY_RKF_ROOT"),"explicit pinned RKF checkout required")
class PurposeTests(unittest.TestCase):
    def setUp(self):
        self.rkf=Path(os.environ["ENERGY_RKF_ROOT"]).resolve()

    def test_archive_and_exact_catalogue(self):
        I=tuple(tuple(int(i==j) for j in range(6)) for i in range(6))
        D=tuple(tuple(b-a for a,b in zip(I[i],I[i+1])) for i in range(5))
        cat=[(I[i],1) for i in range(1,5)]+[(r,2) for r in D]
        data=archive()
        # Every nonempty adjacent-difference subset, closed under record reversal.
        for n in range(1,6):
            for indices in combinations(range(1,6),n):
                rows=[D[i-1] for i in set(indices)|{6-i for i in indices}]
                optimum=repair([I[0],I[-1]],rows,cat,6)["cost"]
                for name,x in data.items():
                    got=query(name,indices,4,rkf_checkout=self.rkf)
                    self.assertEqual(got["status"],"PASS")
                    self.assertEqual(got["catalogue_cost"],optimum)
                    self.assertEqual(got["retained_rank"],len(rows))
                    expect=[tuple(y[i]-y[i-1] for i in indices)
                            for y in (x,x[::-1],x,x[::-1])]
                    self.assertEqual(got["outputs"],expect)
        self.assertEqual(len(data),6)

    def test_bounds_and_blindness(self):
        got=query("CS2_33",(1,),2,rkf_checkout=self.rkf)
        self.assertEqual(got["acquired"],["stage_2","stage_5"])
        self.assertEqual(got["catalogue_cost"],2)
        self.assertEqual(query("CS2_33",(1,2,3,4,5),2,rkf_checkout=self.rkf)["catalogue_cost"],4)
        blind=query("CS2_33",(1,2,3,4,5),2,rkf_checkout=self.rkf,available=())
        self.assertEqual(blind["status"],"FAIL")
        self.assertEqual(blind["outputs"],[])
        for cell,indices,steps in (("missing",(1,),1),("CS2_33",(),1),("CS2_33",(6,),1),
                                   ("CS2_33",(1,1),1),("CS2_33",(1,),101)):
            with self.assertRaises(ValueError):query(cell,indices,steps,rkf_checkout=self.rkf)


if __name__=="__main__":
    unittest.main()
