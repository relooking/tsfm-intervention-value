"""Read authorized, ordinal-aligned historical gaps. Never simulate missing pairs."""
import argparse
import csv
import json
import math
from pathlib import Path
from .planning import recover


def clip(t):
    return min(.01, max(-.01, t))


def cost(t, sign):
    return (abs(t)-t*sign)/2


def opposite(a, b):
    return a < 0 < b or b < 0 < a


def k(a, b):
    return min(abs(a), abs(b))/2 if opposite(a, b) else 0.


def slots(left, right, redraw, side, h_l, h_o, h_a):
    """Two common-donor originals and one independent same-side redraw."""
    if not all(math.isfinite(x) for x in (left, right, redraw)):
        raise ValueError("nonfinite saving")
    if side not in (0, 1) or not all(v in (-1, 1) for v in (h_l, h_o, h_a)):
        raise ValueError("side or proxy")
    original = (left, right)[side]
    x, y, d, f = map(clip, (left, right, original, redraw))
    upper = (abs(d)+abs(f))/2
    if h_a == 1-2*side:
        upper = (cost(d, (f>0)-(f<0))+cost(f, (d>0)-(d<0)))/2
    return (k(x, y), (cost(x, h_l)+cost(y, h_o))/2, k(d, f), upper, redraw-original)


def grouped(rows, n=4096):
    groups = [[], []]
    for i, row in enumerate(rows):
        if int(row["ordinal"]) != i or i >= n:
            raise ValueError("missing, unordered or duplicate ordinal")
        side = int(row["side_O"])
        if side not in (0,1):
            raise ValueError("invalid stratum")
        groups[side].append(row)
    result = {}
    for s, group in enumerate(groups):
        if len(group)*2 != n:
            raise ValueError("unbalanced assignment")
        forced = [(float(r["X"]), float(r["Y"])) for r in group]
        if not all(math.isfinite(a+b) for a,b in forced):
            raise ValueError("natural gaps")
        changes = [int(r["native_changed"]) for r in group]
        if not set(changes) <= {0, 1}:
            raise ValueError("native change flag")
        summary = dict(n=len(group), forced=sum(opposite(*x) for x in forced),
                       event=sum(opposite(a,b) and min(abs(a), abs(b)) >= .001 for a,b in forced),
                       native_changed=sum(changes))
        for edit in ("G", "C3"):
            values = []
            switches = ties1 = ties2 = 0
            for row in group:
                gaps = [float(row[edit+"_"+suffix]) for suffix in ("L", "O", "far")]
                proxy = [int(row[t]) for t in ("hL", "hO", "hA")]
                values.append(slots(*gaps, s, *proxy))
                switches += opposite(gaps[s], gaps[2])
                ties1 += gaps[s] == 0
                ties2 += gaps[2] == 0
            summary[edit] = dict(sums=list(map(math.fsum, zip(*values))),
                                 change_sq=math.fsum(t[-1]**2 for t in values),
                                 switches=switches, ties=[ties1, ties2])
        result["LO"[s]] = summary
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pairs", type=Path)
    args = cli.parse_args()
    with args.pairs.open(encoding="utf-8", newline="") as stream:
        groups = grouped(csv.DictReader(stream))
    print(json.dumps(dict(sides=groups, pooled=recover(groups)), indent=2))
