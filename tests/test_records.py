import unittest
from dataclasses import replace
from datetime import timedelta
from statistics import fmean

from intervention.adjust import apply_map, features, fit_width
from intervention.fit import fit_lead
from intervention.records import baselines, paired_panel, pinball, score, select_deciles
from intervention.theory import TAUS
from tests.fixture import panel, point, synthetic


class Scoring(unittest.TestCase):
    def test_scale_and_single_vs_twice(self):
        y = (3,)*8
        self.assertAlmostEqual(score(y, point(1), twice=False), 1)
        self.assertAlmostEqual(score(y, point(1), twice=True), 2)
        self.assertAlmostEqual(score(y, point(1), twice=True, scale=4), .5)
        self.assertAlmostEqual(pinball(1, 3, .1), 1.8)

    def test_equal_leads_and_deciles(self):
        q = point(0)
        q[7][0] = 4
        self.assertAlmostEqual(score([0]*8, q, twice=False), .4/72)
        self.assertAlmostEqual(score([0]*7+[4], point(0), twice=True), .5)

    def test_select_then_sort(self):
        q = [[-i for i in range(21)] for _ in range(32)]
        q[8][2] = 100
        self.assertEqual(select_deciles(q), [list(range(-18, -1, 2))]*8)
        with self.assertRaises(ValueError):
            select_deciles(q[:8])

    def test_bad_values_and_shapes(self):
        for bad in ([0]*7, [0]*7+[float("nan")]):
            with self.assertRaises(ValueError):
                score(bad, point(1), twice=True)
        for q in ([[]]*8, [[0]*10]*8, [[float("inf")]*9]*8):
            with self.assertRaises(ValueError):
                score([1]*8, q, twice=True)
        with self.assertRaises(ValueError):
            score([1]*8, point(0), twice=True, scale=0)

    def test_measured_last_and_earlier_residuals(self):
        fit, test = synthetic()
        b = baselines(fit, test)
        self.assertEqual(b["last"], point(5))
        self.assertAlmostEqual(b["climate"][0][0], 6.2)
        self.assertAlmostEqual(b["cal"][0][0], 8.1)
        self.assertAlmostEqual(b["cal"][7][4], 20.5)
        self.assertEqual(baselines(fit, replace(test, labels=(999,)*8)), b)

    def test_invalid_fitting_bank(self):
        fit, test = synthetic()
        for case in [fit[0], replace(fit[0], time=test.time-timedelta(hours=8)),
                     replace(fit[0], time=test.time), replace(fit[0], site="B")]:
            with self.assertRaises(ValueError):
                baselines(fit[:-1]+[case], test)
        with self.assertRaises(ValueError):
            baselines(fit[1:], test)

    def test_invalid_time(self):
        _, test = synthetic()
        for date in (test.time.replace(tzinfo=None), test.time.replace(hour=1)):
            with self.assertRaises(ValueError):
                replace(test, time=date)


class Panels(unittest.TestCase):
    def test_equal_cells_and_census(self):
        origins, forecasts, arms, frame = panel()
        r = paired_panel(origins, forecasts[::-1], arms, frame)
        self.assertEqual(r["mu"], [2, 1])
        self.assertAlmostEqual(r["V"][0][0], .25*(1/2-1/4)*.5)
        self.assertAlmostEqual(r["V"][0][1], r["V"][0][0]/2)
        self.assertAlmostEqual(r["V"][1][1], r["V"][0][0]/4)

    def test_scoring_alternatives(self):
        self.assertAlmostEqual(paired_panel(*panel(), scaling="degree")["mu"][0], 4)
        self.assertAlmostEqual(paired_panel(*panel(), weighting="selected")["mu"][0], 11/5)
        self.assertAlmostEqual(paired_panel(*panel(), weighting="eligible")["mu"][0], 13/7)
        origins, forecasts, arms, frame = panel()
        origins = [replace(o, scale=.2) for o in origins]
        r = paired_panel(origins, forecasts, arms, frame, scaling="floor")
        self.assertAlmostEqual(r["mu"][0], 4)

    def test_reject_incomplete_duplicate_or_foreign_pair(self):
        origins, forecasts, arms, frame = panel()
        for bad in [forecasts[1:], forecasts+[forecasts[-1]], forecasts[:-2],
                    forecasts+[("B", *forecasts[0][1:])]]:
            with self.assertRaises(ValueError):
                paired_panel(origins, bad, arms, frame)
        with self.assertRaises(ValueError):
            paired_panel(origins+origins[:1], forecasts, arms, frame)

    def test_wrong_roster_or_population(self):
        origins, forecasts, arms, frame = panel()
        for bad in ({}, dict.fromkeys(frame, 1)):
            with self.assertRaises(ValueError):
                paired_panel(origins, forecasts, arms, bad)


class Fitting(unittest.TestCase):
    def test_width_at_boundary_and_kink(self):
        offsets = [list(range(-4, 5))]
        self.assertEqual(fit_width([0], offsets), 0)
        def loss(width):
            return sum(pinball(2, width*w, t) for w, t in zip(offsets[0], TAUS))
        # A piecewise linear minimum occurs at zero or a residual/offset breakpoint.
        best = min((0, .5, 2/3, 1, 2), key=loss)
        self.assertAlmostEqual(fit_width([2], offsets), best)
        with self.assertRaises(ValueError):
            fit_width([2], [[1]*9])

    def test_four_locations_and_held_width(self):
        training = []
        for i in range(32):
            m = i/3
            last = m-(i % 5)
            mean = m+(i % 7)
            y = m+1+.3*(m-last)-.7*(mean-m)+.01*(i % 3)
            training.append(([m+j/2 for j in range(-4, 5)], last, mean, 2, y))
        fits, width = fit_lead(training)
        self.assertGreater(width, 0)
        self.assertEqual(set(fits), {"ols", "pin", "olsMean", "pinMean"})
        for name, beta in fits.items():
            q = apply_map(*training[0][:4], beta, width)
            self.assertAlmostEqual(q[8]-q[0], 4*width)
            if name.endswith("Mean"):
                self.assertAlmostEqual(beta[2], -.7, delta=.01)
            errors = []
            for q, x, mean, s, y in training:
                pred = apply_map(q, x, mean, s, beta, width)
                if name.startswith("ols"):
                    errors.append(pred[4]-y)
                else:
                    for tau, value in zip(TAUS, pred):
                        e = (value-y)/s
                        errors.append(e/(e*e+1e-6)**.5 + 1-2*tau)
            self.assertAlmostEqual(fmean(errors), 0, delta=1e-6)

    def test_known_affine_reader_and_rank_check(self):
        q = list(range(9))
        self.assertEqual(apply_map(q, 1, 10, 2, (0, 0, 1), 0), [10]*9)
        self.assertEqual(features(q[::-1], 1, 10, 2)[1], (1, 1.5, 3))
        with self.assertRaises(ValueError):
            fit_lead([(q, 1, 10, 2, 4)]*5)
