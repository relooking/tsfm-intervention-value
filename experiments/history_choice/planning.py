"""Reproduce the exploratory four bounds from balanced historical summaries."""
import json
import math
from pathlib import Path


def tail(mean, scale, n, alpha, lower):
    p = mean/scale
    if not (0 <= p <= 1 and n > 0 and 0 < alpha < 1):
        raise ValueError("invalid bounded score or allocation")
    if min(p, 1-p) == 0:
        q = (0 if p == 0 else alpha**(1/n)) if lower else (1 if p == 1 else 1-alpha**(1/n))
        return scale*q
    lo, hi = (0., p) if lower else (p, 1.)
    for _ in range(90):
        q = (lo+hi)/2
        if q in (lo, hi):
            break
        value = p*math.log(p/q)+(1-p)*math.log((1-p)/(1-q))
        if (n*value > -math.log(alpha)) == lower:
            lo = q
        else:
            hi = q
    return max(0., scale*lo-1e-15) if lower else min(scale, scale*hi+1e-15)


def refine(bound):
    return 2*bound/(1+math.sqrt(max(0., 1-400*bound)))


def recover(sides):
    if set(sides) != {"L", "O"} or any(a["n"] != 2048 for a in sides.values()):
        raise ValueError("expected balanced planning sample")
    rows = list(sides.values())
    n = sum(a["n"] for a in rows)
    means = [math.fsum(t)/n for t in zip(*(a["G"]["sums"] for a in rows), strict=True)]
    limits = [tail(mean, scale, n, .0125, j%2 == 0)
              for j, (mean, scale) in enumerate(zip(means[:4], (.005, .01, .005, .01), strict=True))]
    variance = sum((a["G"]["change_sq"]-a["G"]["sums"][4]**2/a["n"])/
                   ((a["n"]-1)*a["n"]) for a in rows)/4
    lo = refine(limits[2])
    return dict(means=means[:4], limits=limits, change=means[4], se=math.sqrt(variance),
                residual=[lo, limits[3]], increment=[0., .005-lo],
                switches={k: sum(a[k]["switches"] for a in rows) for k in ("G", "C3")},
                forced=sum(a["forced"] for a in rows), threshold=sum(a["event"] for a in rows),
                changed=sum(a["native_changed"] for a in rows))


if __name__ == "__main__":
    path = Path(__file__).with_name("planning.json")
    print(json.dumps(recover(json.loads(path.read_bytes())), indent=2))
