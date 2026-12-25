import json
from pathlib import Path
import tempfile
import unittest

import threeway as tw


class PairedContrasts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            import numpy as np
        except ImportError:
            raise unittest.SkipTest("optional paired analysis requires NumPy")
        cls.np = np

    def setUp(self):
        self.x = self.np.zeros((2, 2, 2, 4), dtype="f8")

    def get(self):
        return tw.contrasts(self.x.reshape(-1, 16), tw.LABELS)

    def test_only_recurrent_long_c3(self):
        self.x[:, 1, 1, 2] = [1., 3.]
        z = self.get()
        self.assertEqual(set(z), set(tw.KEYS))
        self.np.testing.assert_array_equal(z["B.J"], [1., 3.])
        self.np.testing.assert_array_equal(z["C.J"], [-1., -3.])
        self.np.testing.assert_array_equal(z["S.J"], 0.)

    def test_common_edit_shift_and_unused_w(self):
        self.x[..., 2:] = 7.
        self.x[..., 1] = self.np.arange(8).reshape(2, 2, 2)
        z = self.get()
        self.np.testing.assert_array_equal(z["B.J"], 0.)
        self.np.testing.assert_array_equal(z["B.O.2048"], 0.)
        self.np.testing.assert_array_equal(z["S.O.2048"], -7.)

    def test_additive_law_and_length(self):
        self.x[..., 2] = [[2., 5.], [6., 9.]]
        z = self.get()
        self.np.testing.assert_array_equal(z["B.J"], 0.)
        self.np.testing.assert_array_equal(z["B.DL"], 3.)
        self.np.testing.assert_array_equal(z["B.OL.2048"], 4.)

    def test_native_cancels(self):
        self.x[:, 1, 1, 0] = 9.
        self.x[:, 1, 1, 3] = 2.
        z = self.get()
        self.np.testing.assert_array_equal(z["S.J"], 7.)
        self.np.testing.assert_array_equal(z["C.J"], 9.)
        self.np.testing.assert_array_equal(z["B.J"], -2.)

    def test_reverse_length(self):
        self.x[:, 1, 0, 3] = 4.
        original = self.get()
        self.x = self.x[:, :, ::-1, :]
        for name in tw.COMPONENTS:
            self.np.testing.assert_array_equal(self.get()[name], -original[name])

    def test_invalid_cells(self):
        with self.assertRaises(ValueError):
            tw.contrasts(self.x.reshape(-1, 16), tw.LABELS[::-1])
        self.x[:, 0, 0, 1] = self.np.nan
        with self.assertRaises(ValueError):
            self.get()

    def test_bank_rejects_reordered_roots_even_with_updated_chunk_hash(self):
        from experiments.chronos2_matched import bank, protocol as p
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            plan = p.encode(bank.plan(bank.FIXTURE, 1, {}))
            p.atomic(folder / "plan.json", plan)
            rows = [bank.pack(p.digest(plan), i, p.digest(p.encode(i)), [1.] * 16)
                    for i in range(p.CHUNK)]
            bank.save_chunk(folder, 0, rows)
            self.assertEqual(len(list(bank.scan(folder, 0, bank.FIXTURE, partial=True))), p.CHUNK)
            f = bank.directories(folder, 0)
            changed = p.encode(list(reversed(json.loads(f.read_bytes()))))
            f.write_bytes(changed)
            f.with_suffix(".sha256").write_text(p.digest(changed))
            with self.assertRaisesRegex(ValueError, "root order"):
                list(bank.scan(folder, 0, bank.FIXTURE, partial=True))
