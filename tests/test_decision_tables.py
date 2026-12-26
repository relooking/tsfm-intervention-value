"""Audit the two-fold summaries and the rendered tables offline."""
import json
import unittest
from copy import deepcopy
from math import fsum

from experiments.history_choice import limits as l, report


class DecisionTables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((report.HERE/"moments.json").read_bytes())
        cls.result = l.infer(cls.data)

    def test_tables(self):
        self.assertEqual(report.OUTPUT.read_bytes(), report.render(self.data).encode("utf-8"))
        self.assertEqual(set(self.result["statements"]), set(map(str, range(1, 24))))
        self.assertEqual(len(report.TARGETS), 23)

    def test_paired_summary(self):
        for f in self.data["folds"]:
            self.assertEqual(f["side"], [4608, 4608])
            for name, (n, s, q, scale, raw) in f["scores"].items():
                self.assertEqual(n, 9216)
                self.assertLessEqual(s*s/n, q+1e-9)
                self.assertLessEqual(q, n+1e-9)
                for i, total in enumerate((scale*s, raw)):
                    self.assertAlmostEqual(total, fsum(f["by_side"][u][name][i] for u in ("0", "1")), places=10)
            for m in l.METHODS:
                for j, t in enumerate(l.WINDOWS):
                    u = f["usage"][m][j]
                    self.assertEqual(sum(u["count"]), 3*9216)
                    self.assertEqual(sum(u["mass"]), 9216)
                    v = f["scores"][m+"/"+t]
                    for a in l.ACTIONS:
                        k = f["scores"]["fixed/"+a]
                        gap = f["scores"][m+"/"+t+"/"+a]
                        self.assertAlmostEqual(gap[1]*gap[3], v[1]*v[3]-k[1]*k[3], places=11)
                        self.assertAlmostEqual(gap[4], v[4]-k[4], places=11)

    def test_capture_and_coverage(self):
        e = self.result
        opportunity = e["oracle"]["omega"]
        self.assertEqual(len(e["oracle"]["H"]), 4)
        counts = [0, 0, 0]
        for j, t in enumerate(l.WINDOWS):
            primary = e["selectors"][t]["primary"]
            self.assertEqual(primary["lower"], e["statements"][str(21+j)]["limit"])
            self.assertEqual(len(primary["group24"]["limits"]), 2)
            for m, record in e["selectors"][t].items():
                self.assertAlmostEqual(opportunity, record["theta"]+record["regret"], places=13)
                self.assertAlmostEqual(record["theta"], record["fraction"]*opportunity, places=13)
                self.assertEqual(record["lower"], min(x["limit"] for x in record["fixed"].values()))
                if m != "primary":
                    pair = e["benchmark"][t]["paired"][m]
                    self.assertAlmostEqual(pair["mean"], primary["theta"]-record["theta"], places=13)
                    counts[0] += sum(map(len, pair["folds"]))
                    counts[1] += 2
                    self.assertEqual(sum(len(x["folds"]) for x in record["fixed"].values()), 8)
        for m, h in e["history"].items():
            for scale in ("mean", "raw"):
                self.assertAlmostEqual(h["first"][scale]+h["second"][scale], h["net"][scale], places=13)
            for step, i in zip(l.STEPS, ("4", "15", "19")):
                if m == "primary":
                    self.assertEqual(h[step], e["statements"][i])
                else:
                    counts[2] += len(h[step]["folds"])
        self.assertEqual(counts, [60, 30, 30])

    def test_reject_broken_pairing(self):
        for fault in ("count", "product", "transition"):
            d = deepcopy(self.data)
            f = d["folds"][0]
            if fault == "count":
                f["scores"]["Direct4"][0] -= 1
            if fault == "product":
                f["products"]["boost"] += 1
            if fault == "transition":
                f["transitions"]["primary"]["net"]["raw"][1][0] += 1
            with self.subTest(fault=fault), self.assertRaises(ValueError):
                report.render(d)
