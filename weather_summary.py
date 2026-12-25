"""Display the published field comparisons from the local aggregate build."""
import csv
from pathlib import Path
from math import isfinite

def index(path):
    with path.open(encoding="utf-8", newline="") as src:
        items = list(csv.DictReader(src))
    out = {r["id"]:r for r in items}
    if len(out) != len(items):
        raise ValueError(f"Duplicated output keys in {path.name}")
    return out

def comparison(rows, key, field, lower, upper):
    r = rows[key]
    p, lo, hi = (float(r[f]) for f in (field, lower, upper))
    if not all(map(isfinite,(p,lo,hi))) or not lo <= p <= hi:
        raise ValueError(key)
    return p,lo,hi

def later_saving(studies, rule):
    n, g = (float(studies[f"later/{rule}/risk/{arm}"]["estimate"]) for arm in "NG")
    if not all(map(isfinite,(n,g))) or n <= 0 or g < 0:
        raise ValueError("Invalid US risks")
    return 100 * (1 - g/n)

def display(name, triple, key):
    p, lo, hi = triple
    print(f"{name:41} {p:+7.2f}%  [{lo:+.2f}, {hi:+.2f}]   {key}")

def report(path):
    us, de = (index(path/f"{name}.csv") for name in ("studies","german"))
    print("US seasonal study, companion alignment, Table 20 (archive Table 15). Percent of the indicated reference, paired limits at 3 SE.")
    for label,key in [
        ("Saving vs target alone","seasonal/alone_pct"),
        ("Saving vs shifted native","seasonal/shift_pct"),
        ("Cost of G vs native","seasonal/cost_pct"),
        ("Extra cost of restoration vs G / native","seasonal/restore_G_pct")]:
        display(label,comparison(us,key,"estimate","low","high"),key)
    print("\nUS exploratory study, later fits, Table 21 (archive Table 16). G savings vs matched native, descriptive only.")
    for rule in ("raw","ols","olsMean","pin","pinMean"):
        print(f"{rule:41} {later_saving(us,rule):+7.2f}%   later/{rule}/risk/N and G")
    print("\nGermany, station sensitivity, Table 11 and Appendix F (archive Section 6 and Appendix H). G savings vs matched native.")
    print("Paired ratio limits conditional on the fitted rules. Original 4 SE, reduced panels 5 SE.")
    for panel in ("original","19","refit"):
        for rule in ("raw","olsMean","pinMean"):
            key = f"{panel}/S/{rule}/G"
            display(f"{panel} / {rule}",comparison(de,key,"pct","pct_low","pct_high"),key)
    key = "original/S/US/G"
    display("US fits applied in Germany (retrospective)",comparison(de,key,"pct","pct_low","pct_high"),key)
    print("\nSwitching from issued native to smooth G with the mean on 21 stations, 5 SE.")
    key = "21/issuedN/pinMean_G"
    display("Saving vs issued native",comparison(de,key,"pct","pct_low","pct_high"),key)

if __name__ == "__main__":
    folder = Path(__file__).resolve().parent / "build"
    if not all((folder/n).is_file() for n in ("german.csv","studies.csv")):
        raise SystemExit("Run python reproduce.py --all first.")
    report(folder)
