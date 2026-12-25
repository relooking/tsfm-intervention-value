import unittest
import warnings
import reproduce
from weather_summary import comparison, later_saving

class FieldEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            _, cls.us, cls.de = reproduce.outputs()

    def test_paired_block_count(self):
        rows = reproduce.read_csv(reproduce.ROOT/"reference"/"reported.csv")
        found = [r for r in rows if r["id"]=="native/longer_drop"]
        self.assertEqual(len(found),1)
        self.assertIn("32 independent blocks with two queries each", found[0]["population_or_contrast"])

    def test_seasonal_harm_is_unresolved(self):
        x,l,h = comparison(self.us,"seasonal/cost_pct","estimate","low","high")
        self.assertAlmostEqual(x,1.832648393,places=8)
        self.assertLess(l,0)
        self.assertGreater(h,1)

    def test_exploratory_us_comparison(self):
        for rule,expected in [("raw",-7.77631932),("pin",.41217388),("pinMean",4.35384183)]:
            self.assertAlmostEqual(later_saving(self.us,rule),expected,places=7)

    def test_distinguish_references(self):
        for key,pct,ref in [("original/S/US/G",4.05618531,"US_N"),
                            ("original/S/pinMean/G",4.13447618,"pinMean_N"),
                            ("21/issuedN/pinMean_G",4.04868121,"raw_N")]:
            self.assertAlmostEqual(self.de[key]["pct"],pct,places=7)
            self.assertEqual(self.de[key]["reference"],ref)
