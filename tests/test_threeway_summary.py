"""Arithmetic checks using only the reported aggregates and standard Python."""
import json
import math
from pathlib import Path
import unittest

from threeway import COMPONENTS, KEYS


class ReportedSummary(unittest.TestCase):
    def test_paired_summary(self):
        report = json.loads((Path(__file__).resolve().parents[1] / "docs/threeway.json").read_bytes())
        stats = report["stats"]
        n = report["n"]
        self.assertEqual(n, 18432)
        self.assertEqual(set(stats), set(KEYS))
        self.assertEqual(report["cov_order"], COMPONENTS)
        point = {k: row["mean"] for k, row in stats.items()}
        for k, row in stats.items():
            self.assertAlmostEqual(row["se"], row["sd"] / math.sqrt(n), delta=1e-15)
            for stream in ("ci10000", "ci100000"):
                lo, hi = row[stream]
                self.assertTrue(math.isfinite(lo) and lo <= point[k] <= hi and math.isfinite(hi))
        for x in "BSC":
            for law in "LO":
                diff = point[f"{x}.{law}.2048"] - point[f"{x}.{law}.512"]
                self.assertAlmostEqual(point[f"{x}.D{law}"], diff, delta=1e-14)
            self.assertAlmostEqual(point[x+".J"], point[x+".DO"] - point[x+".DL"], delta=1e-14)
        for t in (512, 2048):
            self.assertAlmostEqual(point[f"B.OL.{t}"], point[f"B.O.{t}"] - point[f"B.L.{t}"], delta=1e-14)
        short, long = point["B.OL.512"], point["B.OL.2048"]
        self.assertAlmostEqual((long + short)/2, report["length_averaged_B_gap"]["mean"], delta=1e-14)
        for value in (long - short, point["S.J"] - point["C.J"], 0.00145603692222729):
            self.assertAlmostEqual(point["B.J"], value, delta=1e-14)
        cov = report["cov_root"]
        for i, key in enumerate(COMPONENTS):
            self.assertAlmostEqual(cov[i][i], stats[key]["sd"]**2, delta=1e-16)
            for j in range(9):
                self.assertAlmostEqual(cov[i][j], cov[j][i], delta=1e-16)
                self.assertAlmostEqual(cov[i][j]/n, report["cov_mean"][i][j], delta=1e-16)
        self.assertAlmostEqual(cov[2][2], cov[5][5] + cov[8][8] - 2*cov[5][8], delta=1e-16)
