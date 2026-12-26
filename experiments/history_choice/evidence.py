"""Recheck the signed projections, historical redraw and grouped weather counts."""
import calendar
import json
from decimal import Decimal as D, ROUND_CEILING, ROUND_FLOOR
from pathlib import Path
from .planning import recover

ROOT = Path(__file__).resolve().parents[2]


def project(recurrent, change):
    """Simultaneously covered intervals for S_O and S_O - S_L. Return S_L."""
    a, b = map(D, recurrent)
    c, d = map(D, change)
    if a > b or c > d:
        raise ValueError("endpoints out of order")
    return a-d, b-c


def thousandths(bounds, precision=".01"):
    return [str((1000*x).quantize(D(precision), rounding=mode))
            for x, mode in zip(bounds, (ROUND_FLOOR, ROUND_CEILING), strict=True)]


def contrasts(values):
    def saving(law, edit):
        return values[law]["N"]-values[law][edit]
    s = saving("O","G")-saving("L","G")
    c = saving("O","C3")-saving("L","C3")
    return dict(S_change=s, C3_change=c, percent=100*c/s,
                W_savings=[saving(law, "W") for law in "LO"])


def grid():
    # Three issue times on each calendar day in the two four-month periods.
    months = (3, 4, 5, 6, 8, 9, 10, 11)
    times = (0, 8, 16)
    n = 21*len(times)*sum(calendar.monthrange(2026, m)[1] for m in months)
    issues = sum((793, 851, 870, 839))
    return dict(utc=times, possible=n, fitting=21*4*8, evaluation=issues,
                remaining=issues-666, refit=19*4*8)


def check():
    initial = json.loads((ROOT/"data/matched.json").read_bytes(), parse_float=D)
    prior = {law:dict(N=x["N"], G=x["G"], C3=x["C"], W=x["N"]-x["key_saving"])
             for law in "LO" for x in [initial[law]]}
    tests = initial["tests"]
    matched = json.loads(Path(__file__).with_name("matched_limits.json").read_bytes())
    arms = {k:{name:D(v) for name,v in vals.items()} for k,vals in matched["arms"].items()}
    report = {"initial": contrasts(prior), "matched": contrasts(arms),
              "initial_projection": thousandths(project(tests[6]["limits"], tests[0]["limits"]))}
    for size, (delta, recurrent) in matched["protected"].items():
        values = [(item["lower"],item["upper"]) for item in (recurrent, delta)]
        if abs(report["matched"]["S_change"]-D(delta["value"])) > D("1e-14"):
            raise ValueError("contrast differs from protected result")
        report[size] = dict(bounds=project(*values), outward=thousandths(project(*values)),
                            recurrent_nearest=[str((1000*D(x)).quantize(D(".001"))) for x in values[0]],
                            holm_at_common_floor=D(16)/(D(size)+1))
    report["planning"] = recover(json.loads(Path(__file__).with_name("planning.json").read_bytes()))
    report["germany"] = grid()
    return report


if __name__ == "__main__":
    print(json.dumps(check(), default=str, indent=2))
