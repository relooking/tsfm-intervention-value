"""Small offline examples. No array library, downloads or model required."""
from decimal import Decimal
import itertools
import json
from pathlib import Path
import unittest

from experiments.history_choice import evidence, paired, planning, limits
from intervention.adjust import fit_width


class Evidence(unittest.TestCase):
    def test_signed_projection(self):
        self.assertEqual(evidence.project(("-2", "-1"), ("-4", "1")), (-3, 3))
        self.assertRaises(ValueError, evidence.project, (0, -1), (-4, -2))
        a = evidence.check()
        self.assertEqual(a["initial_projection"], ["5.37","11.76"])
        self.assertEqual(a["10000"]["recurrent_nearest"], ["-5.545","-5.115"])
        for n in ("10000", "100000"):
            self.assertEqual(a[n]["outward"], ["7.56","8.63"])
        self.assertLess(a["10000"]["holm_at_common_floor"],Decimal(".0016"))
        for k, expected in (("initial", 95.50), ("matched", 91.72)):
            self.assertAlmostEqual(float(a[k]["percent"]), expected, places=2)
            self.assertLess(max(a[k]["W_savings"]), 0)

    def test_local_identity(self):
        for alpha in (0., .6, 1.-1e-14, 1.):
            for v,c in ((1.,.4), (-3.,0.), (0.,1.)):
                native = alpha*v+c
                g, c3 = native+c, native*(2-alpha)
                w = (alpha*v+2*c)/(alpha+2*(1-alpha))
                self.assertAlmostEqual(g-c3, (2-alpha)*(w-native))
                if alpha == .6:
                    self.assertAlmostEqual(alpha/(2-alpha), 3/7)

    def test_extended_precision(self):
        result = evidence.check()["planning"]
        self.assertEqual(result["changed"], 4096)
        self.assertEqual(result["switches"], {"G":998, "C3":831})
        self.assertEqual((result["forced"], result["threshold"]), (1445, 1122))
        self.assertAlmostEqual(result["se"], .00013683922295)
        self.assertAlmostEqual(result["limits"][2], .00025570150973, places=13)
        self.assertAlmostEqual(result["residual"][0], .00026259724082, places=13)
        self.assertAlmostEqual(planning.tail(.00030822, .005, 4096, .0125, True), .00025570404434, places=13)
        self.assertEqual(planning.refine(0),0)
        self.assertEqual(result["increment"][0],0)

    def test_costs_and_forced_dependence(self):
        self.assertEqual(paired.slots(.02,-.05,-.03,0,1,-1,1)[2], .005)
        self.assertEqual(paired.slots(.001,0,-.02,0,1,1,-1)[2], .0005)
        for x,y in ((0.,0.), (0.,.1), (-1.,-2.), (.2,.1)):
            self.assertEqual(paired.k(x,y),0.)
        b=.01
        mean=sum(paired.k(x,y) for x,y in itertools.product((-b,b),repeat=2))/4
        self.assertAlmostEqual(mean,b/4)
        self.assertGreater(paired.k(b,-b),mean)
        self.assertRaises(ValueError,paired.slots,float("nan"),0,0,0,1,1,1)

    def test_paired_reader(self):
        r=dict(ordinal="0",side_O="0",X=".1",Y="-.02",native_changed="1",
               hL="1",hO="-1",hA="1",G_L=".002",G_O="0",G_far="-.1",
               C3_L="0",C3_O="0",C3_far="0")
        s=dict(r,ordinal="1",side_O="1")
        groups=paired.grouped([r,s],2)
        self.assertEqual(groups["L"]["G"]["switches"],1)
        self.assertEqual(groups["O"]["G"]["ties"],[1,0])
        for rows in ([r,r],[s,r],[r],[r,dict(s,hA="0")]):
            self.assertRaises(ValueError,paired.grouped,rows,2)

    def test_calendar_and_width(self):
        counts=evidence.grid()
        self.assertEqual(counts["utc"],(0,8,16))
        self.assertEqual(list(counts.values())[1:],[15372,672,3353,2687,608])
        offsets=list(range(-4,5))
        self.assertEqual(fit_width([0],[offsets]),0)
        def criterion(scale):
            return sum(max(t*(r-scale*w),(t-1)*(r-scale*w))
                       for r in [-2,1,3] for t,w in zip((i/10 for i in range(1,10)),offsets))
        fit=fit_width([-2,1,3],[offsets]*3)
        self.assertGreaterEqual(fit,0)
        self.assertLessEqual(criterion(fit),min(criterion(i/20) for i in range(100))+1e-12)


class Simultaneous(unittest.TestCase):
    def test_extreme_tails(self):
        limits.allocation()
        self.assertEqual(limits.kl(0.,18432,80),0.)
        self.assertEqual(limits.kl(1.,18432,16000,True),1.)
        self.assertLess(limits.lower(9216,0.,0.,800),0.)
        self.assertGreater(limits.lower(9216,9216.,9216.,120000),0.)
        self.assertRaises(ValueError,limits.lower,10,5.,1.,800)

    def test_capture(self):
        for gain, share in ((-.5,-1.),(0.,0.),(.25,.5),(.5,1.)):
            self.assertEqual(limits.ratio(gain,.5),share)
        self.assertIsNone(limits.ratio(0.,0.))
        info=limits.capture([0.,.3],[.2,.3],[0.,.1])
        self.assertIsNone(info["capture_band"])
        self.assertIsNone(info["same_fraction"])
        self.assertEqual(limits.capture([.25,.25],[.5,.5],[0.,0.])["capture_band"],[-1.,-1.])

    def test_vector_identity(self):
        for alpha in (0., .6, 1.):
            v = [-1., 2., .7]
            c = [x*(1-alpha) for x in (4., 1., -2.)]
            z = [alpha*a+b for a,b in zip(v,c)]
            g = [a+b for a,b in zip(z,c)]
            c3 = [(2-alpha)*a for a in z]
            w = [(alpha*a+2*b)/(alpha+2*(1-alpha)) for a,b in zip(v,c)]
            for a,b,x,y in zip(g,c3,w,z):
                self.assertAlmostEqual(a-b, (2-alpha)*(x-y))
            if alpha == .6:
                self.assertNotEqual(sum(x*x for x in g), sum(x*x for x in c3))
