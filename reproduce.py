"""Build or verify the paper's offline aggregate calculations."""
import argparse
import csv
import hashlib
import io
import json
import math
import warnings
from pathlib import Path

from intervention.germany import central, changes, decisions, german
from intervention.history import history
from intervention.plot import forest
from intervention.synthetic import matched, probes, timing
from intervention.theory import theory
from intervention.us import weather

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
BUILD = ROOT / "build"
REFERENCE = ROOT / "reference" / "checks.csv"


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def check_inputs(folder):
    inventory = read_csv(folder / "inputs.csv")
    expected = {"germany.json", "contrasts.csv", "matched.json", "timing.json",
                "probes.json", "us.json", "history.json"}
    if {r["file"] for r in inventory} != expected or len(inventory) != len(expected):
        raise ValueError("Incomplete or duplicated input inventory")
    for row in inventory:
        content = (folder / row["file"]).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(content).hexdigest() != row["sha256"]:
            raise ValueError("Changed input: "+row["file"])


def studies(load, rows):
    results = {}

    def add(key, estimate, unit="single", kind="summary", interval=None, uncertainty="", **extras):
        if key in results or not math.isfinite(estimate):
            raise ValueError(f"Duplicate or invalid estimate: {key}")
        lo, hi = interval if interval is not None else ("", "")
        if interval is not None and not lo <= estimate <= hi:
            raise ValueError(f"Estimate outside reported limits: {key}")
        results[key] = dict(id=key, estimate=estimate, unit=unit, point_class=kind,
                            low=lo, high=hi, uncertainty=uncertainty or ("quoted" if interval else ""),
                            **extras)

    theory(add)
    matched(load("matched"), add)
    timing(load("timing"), add)
    warnings.warn("Rounded inputs for prefix, sign, sensor, rescoring, path, "
                  "decision bounds and US substitutions. See docs/evidence.md.", UserWarning)
    probes(load("probes"), add)
    history(load("history"), add)
    weather(load("us"), add)
    changes(rows, add)
    return results


def table(rows, columns=None):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=columns or list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def outputs():
    check_inputs(DATA)

    def load(name):
        return json.loads((DATA / (name+".json")).read_text(encoding="utf-8"))

    rows = german(load("germany"), DATA / "contrasts.csv")
    items = studies(load, rows)
    files = {
        "german.csv": table(list(rows.values()), (
            "id panel metric multiplier unit point_class estimate se low high reference den "
            "pct pct_low pct_high max_share direction").split()),
        "central.csv": table(list(central(rows))),
        "decisions.csv": table(list(decisions(rows))),
        "studies.csv": table(list(items.values()), (
            "id estimate unit point_class low high uncertainty se null p holm low90 high90 reference").split()),
        "german.svg": forest(rows),
    }
    return files, items, rows


def compare(tables, reference):
    checks = read_csv(reference)
    if not checks:
        raise ValueError("Missing comparisons")
    for test in checks:
        key, field = test["id"], test["column"]
        value = tables[test["table"]][key][field]
        if not math.isclose(float(value), float(test["expected"]), rel_tol=0, abs_tol=float(test["atol"])):
            raise ValueError(f"{key} {field}: got {value}, expected {test['expected']}")
    return len(checks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--all", action="store_true", help="generate tables and plot in build/")
    mode.add_argument("--verify", action="store_true", help="compare existing files and reference estimates")
    args = parser.parse_args()
    files, items, rows = outputs()
    if BUILD.is_symlink() or BUILD.resolve() != BUILD:
        raise ValueError("Use a regular build directory")
    if args.verify:
        for name, content in files.items():
            if (BUILD/name).read_bytes() != content.encode("utf-8"):
                raise ValueError("Generated file differs: "+name)
        count = compare({"german": rows, "studies": items}, REFERENCE)
        print(f"Verified {len(files)} generated files and {count} reference comparisons.")
        return
    BUILD.mkdir(exist_ok=True)
    for name, content in files.items():
        path = BUILD/name
        if path.is_symlink() or (path.exists() and path.stat().st_nlink != 1):
            raise ValueError("Refusing to overwrite linked output")
        path.write_text(content, encoding="utf-8", newline="\n")

    print(f"Oracle gain in either law     {items['oracle/gain']['estimate']:.8f} single pinball")
    for law in "LO":
        print(f"Matched {law}   G vs N           {items['matched/'+law+'/native_pct']['estimate']:+.3f}%")
    print(f"C3 / G contrast              {items['matched/generic_pct']['estimate']:.3f}%")
    print("\nGermany: savings vs matched N, scaled twice pinball")
    print("Fit / evaluation        Issued G     LS + mean G   Smooth + mean G")
    for p, label in [("21", "21 / 21"), ("19", "21 / 19"), ("refit", "19 / 19")]:
        values = [rows[f"{p}/S/{rule}/G"]["pct"] for rule in ("raw", "olsMean", "pinMean")]
        print(f"{label:19} {values[0]:+11.3f}% {values[1]:+13.3f}% {values[2]:+16.3f}%")
    print("Issued comparison inconclusive on 19 sites. No model or bootstrap rerun.")
    print(f"Wrote {len(rows)} German rows and {len(items)} study rows to build/.")


if __name__ == "__main__":
    main()
