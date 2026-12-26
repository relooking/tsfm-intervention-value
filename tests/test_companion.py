"""Offline checks for the paper map, supplement and two shared illustrations."""
import csv
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

from docs.figures.collect import decision_data
from experiments.history_choice.companion import HERE, millionths, render, validate_transitions

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


class CompanionTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / "moments.json").read_bytes())

    def test_exact_tables(self):
        result = subprocess.check_output(
            [sys.executable, "-B", "-S", "-m", "experiments.history_choice.companion"], cwd=ROOT)
        self.assertEqual(result, (DOCS / "decision-detail.md").read_bytes())
        self.assertEqual(sum(r.startswith("| ") and not r.startswith("| ---")
                             for r in result.decode().splitlines()), 9 + 18 + 9 + 12 + 4)

    def test_transition_axes_and_dimensions(self):
        fold = self.data["folds"][0]
        cells = fold["transitions"]["primary"]["net"]
        mass = cells["mass"]
        cells["mass"] = list(map(list, zip(*mass)))
        with self.assertRaisesRegex(ValueError, "earlier actions"):
            validate_transitions(fold)
        cells["mass"] = mass[:-1]
        with self.assertRaisesRegex(ValueError, "four actions"):
            validate_transitions(fold)

    def test_millionths_and_denominator(self):
        net = [f["transitions"]["primary"]["net"] for f in self.data["folds"]]
        self.assertEqual(sum(c["mass"][0][3] for c in net), 5104.5)
        self.assertEqual(millionths(sum(c["clipped"][0][3] for c in net)/18432), "136.26")
        self.assertEqual(sum(c["return_count"] for c in net), 2716)
        self.assertEqual((self.data["new_ties"], self.data["w_tied"]), (2145, [0, 601, 597]))

    def test_misallocated_actions(self):
        with (HERE / "assignment.csv").open(encoding="utf-8", newline="") as src:
            rows = {tuple(r[:3]): list(map(int, r[3:])) for r in list(csv.reader(src))[1:]}
        row = rows["L", "NG", "512"]
        row[0], row[1] = row[1], row[0]
        with self.assertRaisesRegex(ValueError, "assignment totals"):
            render(self.data, rows)

    def test_shared_marks(self):
        data = decision_data()
        self.assertEqual((data["n"], data["switches"]), (18432, 4635))
        self.assertEqual(round(data["scale_ratio"]*100, 2), 91.72)
        rates = data["matched_rates"]
        self.assertEqual([round(x, 2) for law in "LO" for x in rates[law]], [2.75, 2.43, -1.83, -1.77])
        for r, gain, lower in zip(data["windows"], (146.14, -7.49, 138.65), (57.33, -61.91, 51.30), strict=True):
            self.assertEqual(round(r["gain"], 2), gain)
            self.assertLessEqual(lower, r["lower"])
            self.assertLess(r["lower"], lower + .01)
            self.assertLess(r["original"][0], 0)
            self.assertEqual(r["refined"][0] > 0, r["rows"] > 512)
            self.assertEqual(r["refined"][1], r["original"][1])
        self.assertGreater(data["ideal_second"][0], 0)

    def test_article_separation(self):
        pdf = DOCS / "technical-supplement.pdf"
        self.assertTrue(pdf.read_bytes().startswith(b"%PDF-"))
        self.assertTrue((pdf.with_suffix("") / "main.tex").is_file())
        self.assertFalse((DOCS / "manuscript.pdf").exists())
        self.assertFalse((ROOT / "arxiv-source.zip").exists())
        self.assertFalse((DOCS / "technical-supplement-source.zip").exists())

    def test_navigation(self):
        page = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(page.splitlines()[5], "[Technical supplement (PDF)](docs/technical-supplement.pdf) "
                         "· [Reproduce results](#run-offline) · [Citation](#citation)")
        for heading in ("Run offline", "Citation"):
            self.assertIn("\n## " + heading + "\n", page)
        for file in [ROOT / "README.md", *DOCS.glob("*.md")]:
            for href in re.findall(r'\]\(([^) ]+)\)|(?:src|srcset)="([^"]+)"', file.read_text(encoding="utf-8")):
                path = "".join(href).split("#")[0]
                if path and "://" not in path:
                    self.assertTrue((file.parent / path).exists(), (file, path))
