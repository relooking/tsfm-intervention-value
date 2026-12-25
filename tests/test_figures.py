"""Check both the plotted quantities and the distinction between their intervals."""

import json
import math
import unittest
from pathlib import Path

from docs.figures.collect import collect, oracle, weights

ROOT = Path(__file__).resolve().parents[1]


class FigureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = collect()

    def test_equal_totals_and_odds(self):
        points = weights(0.6)
        for tag, pair in dict(
            N=(0.6, 0.4), W=(3 / 7, 4 / 7), C3=(0.84, 0.56), G=(0.6, 0.8)
        ).items():
            for value, expected in zip(points[tag], pair):
                self.assertAlmostEqual(value, expected)
        for alpha in (0.1, 0.6, 0.95):
            n, w, c, g = (weights(alpha)[k] for k in ("N", "W", "C3", "G"))
            self.assertAlmostEqual(sum(w), 1)
            self.assertAlmostEqual(sum(c), sum(g))
            self.assertAlmostEqual(g[1] / g[0], w[1] / w[0])
            self.assertAlmostEqual(g[1] / g[0], 2 * n[1] / n[0])
            for i in range(2):
                self.assertAlmostEqual(g[i] - c[i], (2 - alpha) * (w[i] - n[i]))

    def test_continuous_reference_and_probes(self):
        k, sigma = oracle()
        self.assertAlmostEqual(sigma**2, 0.68)
        self.assertAlmostEqual(k, 0.30865923116, places=10)
        self.assertAlmostEqual(k * sigma, 0.25452692248, places=10)
        self.assertEqual(self.data["loadings"], [0.044, 0.262])
        self.assertEqual(self.data["switches"], [998, 4096])

    def test_paired_samples(self):
        for sample, ratio in [("initial", 0.9550), ("repeat", 0.9172)]:
            group = self.data[sample]

            def gap(key):
                return group["O" + key][0] - group["L" + key][0]

            self.assertAlmostEqual(gap("C3") / gap("G"), ratio, places=4)
            self.assertAlmostEqual(gap("direct"), group["change"][0])
            for law in "LO":
                self.assertAlmostEqual(
                    group[law + "G"][0] - group[law + "C3"][0], group[law + "direct"][0]
                )
                self.assertLess(group[law + "W"][2], 0)
            for value, low, high in group.values():
                self.assertLess(low, value)
                self.assertGreater(high, value)
        self.assertGreater(self.data["initial"]["Odirect"][2], 0)
        self.assertLess(self.data["repeat"]["Odirect"][2], 0)
        self.assertEqual(self.data["percent"], dict(L=[2.75, 2.43], O=[-1.83, -1.77]))

    def test_context_limits_are_paired(self):
        context = self.data["context"]
        for name, expected in [
            ("B.J", [1.45604, 1.33812, 1.57710]),
            ("S.J", [-0.07553, -0.38554, 0.23679]),
            ("C.J", [-1.53157, -1.83621, -1.22439]),
        ]:
            self.assertEqual([round(x * 1000, 5) for x in context[name]], expected)
        self.assertLess(context["B.O.512"][2], 0)
        self.assertGreater(context["B.O.2048"][1], 0)

    def test_history_interactions_before_rounding(self):
        for row, expected in zip(self.data["history"], [15.439, 19.676, 15.848]):
            ll, ol, lo, oo, j = row
            self.assertAlmostEqual(j, (oo - lo) - (ol - ll))
            self.assertEqual(round(j, 3), expected)
            self.assertLess(ol, ll)
            self.assertGreater(oo, lo)

    def test_station_contrasts(self):
        panels = json.loads((ROOT / "data/germany.json").read_bytes())
        for pop in ["21", "19", "refit"]:
            panel = panels[pop]
            for fit in ["raw", "ols", "olsMean", "pin", "pinMean"]:
                for arm in "GC":
                    key = fit + "_" + arm
                    signs = [int(k == fit + "_N") - int(k == key) for k in panel["names"]]
                    self.assertEqual(sum(map(abs, signs)), 2)

                    def dot(row):
                        return sum(a * b for a, b in zip(row, signs))

                    estimate = dot(panel["mu"])
                    margin = 5 * math.sqrt(dot(map(dot, panel["V"])))
                    if pop != "refit":
                        for actual, bound in zip(
                            self.data["germany"][pop][key],
                            [estimate, estimate - margin, estimate + margin],
                        ):
                            self.assertAlmostEqual(actual, bound, places=12)
                    if fit == "pinMean":
                        self.assertGreater(estimate - margin, 0)
                    if key == "raw_G" and pop != "21":
                        self.assertLess(abs(estimate), margin)
        self.assertEqual([round(v, 2) for v in self.data["german_percent"]], [-2.74, 4.13])
