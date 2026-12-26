"""Numerical and reader-facing checks for the matched comparisons."""
import json
import math
import unittest

import comparisons as cp


class ComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((cp.DOCS / "threeway.json").read_bytes())

    def test_scale_and_domain(self):
        own, full = cp.oracle()
        self.assertAlmostEqual(own, .30865923, places=8)
        self.assertAlmostEqual(own-full, .05413231, places=8)
        self.assertEqual(cp.eta(own, own, full), 0)
        self.assertEqual(cp.eta(full, own, full), 1)
        self.assertLess(cp.eta(.32, own, full), 0)
        self.assertGreater(cp.eta(.24, own, full), 1)
        with self.assertRaises(ValueError):
            cp.eta(.29, own, own)

    def test_levels_and_changes(self):
        rows = list(cp.comparison(self.report))
        self.assertEqual([k for k, *_ in rows], ["L", "O"])
        self.assertEqual([[round(x, 2) for x in v] for _, *v in rows],
                         [[25.59, 40.55, 14.95, 2.75], [31.68, 21.84, -9.84, -1.83]])
        for _, n, g, pp, _ in rows:
            self.assertAlmostEqual(g - n, pp, delta=100e-7 / .05413230)
        _, n, g, pp, _ = rows[0]
        self.assertNotEqual(round(round(g, 2) - round(n, 2), 2), round(pp, 2))

    def test_paired_change_and_se(self):
        effects, se = cp.context(self.report)
        for k, x in zip("SCB", [-.00007553, -.00153157, .00145604]):
            self.assertAlmostEqual(effects[k], x, places=8)
        self.assertAlmostEqual(se, .00006116, places=8)
        self.assertAlmostEqual(se, self.report["stats"]["B.J"]["se"], places=15)
        order = self.report["cov_order"]
        cov = self.report["cov_mean"]
        reverse = dict(self.report, cov_order=order[::-1], cov_mean=[r[::-1] for r in cov[::-1]])
        self.assertEqual(cp.context(reverse), (effects, se))
        with self.assertRaises(ValueError):
            cp.context(dict(self.report, cov_mean=self.report["cov_root"]))
        with self.assertRaises(ValueError):
            cp.context(dict(self.report, stats={**self.report["stats"], "B.O.512": {"mean": 0}}))

    def test_context_endpoints(self):
        a, b = (self.report["stats"][f"B.O.{t}"]["mean"] for t in (512, 2048))
        self.assertLess(a, 0)
        self.assertGreater(b, 0)
        self.assertEqual(cp.mixture(a, b, 0), a)
        self.assertEqual(cp.mixture(a, b, 1), b)
        self.assertAlmostEqual(cp.mixture(a, b, .5), -.00017954, places=8)
        w = cp.break_even(a, b)
        self.assertAlmostEqual(w, .55897, places=5)
        self.assertAlmostEqual(cp.mixture(a, b, w), 0, places=15)
        for bad in [(1, 1), (0, 0), (1, 2), (-2, -1), (math.nan, 1)]:
            with self.assertRaises(ValueError):
                cp.break_even(*bad)
        for w in (-.01, 1.01):
            with self.assertRaises(ValueError):
                cp.mixture(a, b, w)

    def test_project_byline(self):
        root = cp.DOCS.parent
        header = ("# From Predictive Information to Intervention Value in Time Series Foundation Models\n\n"
                  "**Lilian Xu and Bertrand Hassani**<br>\n"
                  "Quant AI Lab, Paris, France · Provisional manuscript\n\n")
        readme = (root / "README.md").read_text(encoding="utf-8")
        self.assertTrue(readme.startswith(header))
        self.assertEqual(readme.count("Lilian Xu"), 1)
        self.assertEqual(readme.count("Bertrand Hassani"), 1)
        self.assertNotIn("mailto:", readme)
        citation = (root / "CITATION.cff").read_text(encoding="utf-8")
        for value in ("Lilian", "Xu", "Bertrand", "Hassani", "Paris", "Madrid",
                      "University College London", "Sorbonne", "Institut Louis Bachelier"):
            self.assertIn(value, citation)
