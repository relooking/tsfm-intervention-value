import json
import math
import shutil
import tempfile
import unittest
import warnings
from fractions import Fraction
from itertools import product
from pathlib import Path
from statistics import NormalDist
from xml.etree import ElementTree

import reproduce
from intervention.germany import decisions, german
from intervention.history import kl_limit
from intervention.paired import Risks, holm
from intervention.synthetic import matched
from intervention.theory import (expected_pinball, head_reads, linear_reader, oracle,
                                 restore_past, six_states)


class Theory(unittest.TestCase):
    def test_gaussian_reference_and_optimum(self):
        own, full = oracle()
        self.assertAlmostEqual(own-full, .05413230868177582, places=14)
        self.assertAlmostEqual(full/own, math.sqrt(.68))
        n = NormalDist(0, math.sqrt(.68))
        for t in (.1, .5, .9):
            q = n.inv_cdf(t)
            self.assertLess(expected_pinball(q, t, 0, n.stdev),
                            expected_pinball(q+.01, t, 0, n.stdev))

    def test_displacement_quadrature(self):
        n = NormalDist(.7, .8)
        q, step, tau = .2, -.6, .1
        exact = expected_pinball(q+step, tau, n.mean, n.stdev)-expected_pinball(q, tau, n.mean, n.stdev)
        grid = ((i+.5)/4096 for i in range(4096))
        integral = sum((1-u)*n.pdf(q+u*step) for u in grid)/4096
        self.assertAlmostEqual(exact, step*(n.cdf(q)-tau)+step**2*integral, delta=2e-8)

    def test_doubling_sign_depends_on_reader(self):
        self.assertLess(linear_reader(1), linear_reader(.5))
        self.assertGreater(linear_reader(2), linear_reader(1))
        self.assertAlmostEqual(linear_reader(1), oracle()[1])

    def test_exact_reversal(self):
        n, g = six_states("N"), six_states("G")
        self.assertEqual((n["issued"], g["issued"]), (Fraction(1, 6), Fraction(1, 2)))
        self.assertEqual((n["adjusted"], g["adjusted"]), (Fraction(16, 147), 0))

    def test_read_controls(self):
        for a in (0, .45, 1):
            c = (1-a)*5
            v = head_reads(a, 3, c)
            self.assertAlmostEqual(v["G"]-v["C3"], a*(c-(1-a)*3))
            self.assertAlmostEqual(v["W"]*(2-a), v["G"])
        self.assertAlmostEqual(head_reads(.5, 1, .5)["C3"], 1.5)

    def test_past_mass_and_donor(self):
        self.assertEqual(restore_past([0, .5], [.1, .1]), [.25, .25])
        with self.assertRaises(ValueError):
            restore_past([1], [0])

    def test_iid_regret_envelope(self):
        for counts in product(range(5), repeat=5):
            if sum(counts) != 4:
                continue
            atoms = [(i/2-1, n/4) for i, n in enumerate(counts) if n]
            v = min(sum(p*max(s*x, 0) for x, p in atoms) for s in (1, -1))
            k = sum(p*q*(abs(x)+abs(y)-abs(x+y))/4 for x, p in atoms for y, q in atoms)
            self.assertLessEqual(k, v*(1-v))
            self.assertEqual(k > 0, v > 0)
        self.assertGreater(.5, .5*(1-.5))  # Forced opposite signs break the iid bound.

    def test_kl_inversion(self):
        p = .00030822/.005
        q = kl_limit(.00030822, .005, True)/.005
        self.assertLess(q, p)
        self.assertAlmostEqual(4096*(p*math.log(p/q)+(1-p)*math.log((1-p)/(1-q))), math.log(80))


class Paired(unittest.TestCase):
    def test_fieller_endpoints(self):
        r = Risks(["N", "G"], [2, 1], [[.01, .008], [.008, .01]])
        x = r.contrast({"N": 1, "G": -1}, 3, "N")
        self.assertAlmostEqual(x["se"]**2, .004)
        self.assertEqual(x["pct"], 50)
        for t in (x["pct_low"]/100, x["pct_high"]/100):
            self.assertAlmostEqual((1-2*t)**2, 9*(.004-2*t*.002+t*t*.01))

    def test_unstable_denominator_and_missing_covariance(self):
        with self.assertRaises(ValueError):
            Risks(["N", "G"], [1, 2], [[.01], [.01]])
        with self.assertRaises(ValueError):
            Risks(["N"], [1], [[.25]]).contrast({"N": 1}, 3, "N")
        with self.assertRaises(ValueError):
            Risks(["N", "G"], [1, 2], [[1, 2], [2, 1]])

    def test_holm_keeps_order_and_ties(self):
        self.assertEqual(holm([.5, .01, .01, .04]), [.5, .04, .04, .08])


class Results(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            cls.files, cls.items, cls.rows = reproduce.outputs()
            cls.messages = [str(x.message) for x in caught]

    def test_precision_warning(self):
        self.assertTrue(any("Rounded inputs" in msg for msg in self.messages))

    def test_reference_set(self):
        tables = {"german": self.rows, "studies": self.items}
        self.assertEqual(reproduce.compare(tables, reproduce.REFERENCE), 514)

    def test_wrong_reference_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            f = Path(folder)/"wrong.csv"
            f.write_text("table,id,column,expected,atol\nstudies,oracle/gain,estimate,1,1e-8\n")
            with self.assertRaisesRegex(ValueError, "oracle/gain"):
                reproduce.compare({"studies": self.items}, f)

    def test_perturb_risk(self):
        d = json.loads((reproduce.DATA/"matched.json").read_text())
        d["L"]["G"] += .001
        out = {}
        matched(d, lambda key, x, *args, **kwargs: out.update({key: x}))
        self.assertAlmostEqual(out["matched/delta/G"]-self.items["matched/delta/G"]["estimate"], .001)

    def test_swapped_panels(self):
        d = json.loads((reproduce.DATA/"germany.json").read_text())
        d["19"], d["21"] = d["21"], d["19"]
        with self.assertRaisesRegex(ValueError, "covariance"):
            german(d, reproduce.DATA/"contrasts.csv")

    def test_tampered_input(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"data"
            shutil.copytree(reproduce.DATA, path)
            (path/"timing.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "Changed input"):
                reproduce.check_inputs(path)

    def test_decisions_and_references(self):
        d = {(r["panel"], r["fit"], r["edit"]): r for r in decisions(self.rows)}
        for fit in ("ols", "pin"):
            self.assertEqual(d["original", fit, "G"]["material"], "open")
            self.assertEqual(d["original", fit, "C3"]["material"], "supported")
            for arm in ("G", "C3"):
                self.assertEqual(d["original", fit, arm]["reversal"], "supported")
                for p in ("19", "refit"):
                    self.assertEqual(d[p, fit, arm]["reversal"], "open")
                    self.assertEqual(d[p, fit, arm]["adjusted"], "positive")
        for key, name in {"original/B/pin/G": "raw_N", "21/B/pin/G": "pin_G",
                          "19/direct/pinMean": "pinMean_C", "19/S/pinMean/G": "pinMean_N",
                          "refit/cal/raw_N": "cal", "21/issuedN/pinMean_G": "raw_N"}.items():
            self.assertEqual(self.rows[key]["reference"], name)
        self.assertAlmostEqual(self.rows["19/S/pinMean/G"]["pct"], 5.701245676868005)

    def test_panel_coverage(self):
        self.assertEqual(len(self.rows), 2397)
        self.assertEqual(sum("pct" in r for r in self.rows.values()), 1811)
        self.assertEqual(self.rows["21_degree/S/raw/G"]["unit"], "degC")
        self.assertEqual(self.rows["21_degree/S/raw/G"]["direction"], "open")
        for p in ("21", "19", "refit"):
            for b in ("last", "climate", "cal"):
                for r in ("raw", "ols", "olsMean", "pin", "pinMean"):
                    for a in "NGC":
                        self.assertGreater(self.rows[f"{p}/{b}/{r}_{a}"]["pct_low"], 0)

    def test_timing_and_scope(self):
        def x(k):
            return self.items[k]["estimate"]
        for delay in ("16", "24"):
            k = f"timing/{delay}/"
            self.assertLess(x(k+"change_L"), 0)
            self.assertGreater(x(k+"change_O"), 0)
            self.assertAlmostEqual(x(k+"K")+x(k+"midpoint"), x(k+"reduction"))
            self.assertLess(x(k+"native_reference"), 0)
        self.assertFalse({"gate", "native", "selector", "checkpoint"} &
                         {key.split("/")[0] for key in self.items})
        self.assertAlmostEqual(x("unit_variance/interaction"), .01270783883906, places=12)

    def test_chart_and_metadata(self):
        root = ElementTree.fromstring(self.files["german.svg"])
        self.assertEqual(len(root.findall(".//{*}circle")), 10)
        index = reproduce.read_csv(reproduce.ROOT/"claims.csv")
        self.assertEqual({r["prefix"] for r in index if r["table"] == "studies"},
                         {k.split("/")[0] for k in self.items})
