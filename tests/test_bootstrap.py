"""Artificial independent units. No empirical inputs."""
import tempfile
import unittest
from pathlib import Path

try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest("Optional paired bootstrap requires NumPy")

import bootstrap as b


def fixture(x):
    keys, z, null = b.design(b.MATCHED, x)
    mean, draws, _ = b.expand(z, 99, 123)
    return b.infer(keys, mean, draws, null)


class Bootstrap(unittest.TestCase):
    def test_constant_difference_and_mispair(self):
        v = np.arange(512)/1024
        x = np.c_[v, v-.25, v, v, v*0-.125]
        out = fixture(x)
        self.assertEqual(out["tests"]["P1"]["protected_lo"], -.25)
        self.assertEqual(out["ratio"]["marginal"], [.5, .5])
        self.assertEqual(fixture(-x)["tests"]["P1"]["estimate"], .25)
        x[:, 0] = v[::-1]
        bad = fixture(x)["tests"]["P1"]
        self.assertEqual(bad["estimate"], -.25)
        self.assertLess(bad["protected_lo"], -.25)

    def test_inclusive_tails_and_ties(self):
        out = fixture(np.zeros((512, 5)))
        self.assertIsInstance(out["ratio"], str)
        self.assertEqual(out["tests"]["P1"]["p"], 1)
        for key in ["P2", "P3", "P5", "P6"]:
            self.assertEqual(out["tests"][key]["holm"], .16)
        self.assertNotIn("ratio", fixture(np.zeros((512, 4))))

    def test_other_families(self):
        for header, n, m in [(b.CELLS, 512, 5), (b.PANEL, 256, 23)]:
            keys, z, null = b.design(header, np.ones((n, len(header))))
            self.assertEqual(z.shape, (n, m))
            self.assertEqual(len(keys), m)
            np.testing.assert_array_equal(null, np.zeros(m))
            if m == 5:
                self.assertAlmostEqual(z[0, 4], (1/.07232335659 - 1/.05413230868)
                                       - (1/.04330584695 - 1/.03341548776), places=7)

    def test_schema(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)/"example.csv"
            good = "S_L,S_O,M_L,M_O\n" + "".join(f"{i},1,2,3\n" for i in range(511))
            for last in ("", "0,1,2,3", "511,1,2", "511,1,nan,3", "511,inf,2,3"):
                p.write_text(good+last)
                with self.assertRaises(ValueError):
                    b.read(p)
            p.write_text(good+"511,1,2,3")
            self.assertEqual(b.read(p)[1].shape, (512, 8))
