"""Score pre-aligned, user-supplied origins. No historical cases are included."""
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from math import floor, fsum, isfinite
from statistics import fmean

from .theory import TAUS


def vector(values, size):
    if len(values) != size or any(type(x) not in (float, int) or not isfinite(x) for x in values):
        raise ValueError(f"Expected {size} finite numbers")
    return tuple(values)


def select_deciles(output):
    """First eight leads of 32. Select the nine deciles before sorting."""
    if len(output) != 32:
        raise ValueError("Expected 32 forecast leads")
    levels = [vector(row, 21) for row in output]
    return [sorted(row[2:19:2]) for row in levels[:8]]


def pinball(y, q, tau):
    if not 0 < tau < 1:
        raise ValueError("Quantile outside (0,1)")
    return (y-q)*(tau-(y < q))


def score(labels, forecasts, *, twice, scale=1):
    """Unsmoothed mean over eight leads and nine deciles, scaled once."""
    if type(twice) is not bool or not isfinite(scale) or scale <= 0 or len(forecasts) != 8:
        raise ValueError("Check score convention, scale and lead count")
    losses = (pinball(y, q, t)
              for y, row in zip(vector(labels, 8), forecasts)
              for q, t in zip(sorted(vector(row, 9)), TAUS))
    return (2 if twice else 1)*fsum(losses)/(72*scale)


@dataclass(frozen=True)
class Origin:
    site: str
    time: datetime
    last: float
    labels: tuple
    scale: float

    def __post_init__(self):
        if not self.site or not isinstance(self.site, str) or not isinstance(self.time, datetime):
            raise ValueError("Expected site and issue datetime")
        if (self.time.utcoffset() != timedelta(0) or self.time.hour % 8 or
                self.time.minute or self.time.second or self.time.microsecond):
            raise ValueError("Expected a 00, 08 or 16 UTC issue")
        vector((self.last, self.scale), 2)
        if self.scale <= 0:
            raise ValueError("Scale must be positive")
        object.__setattr__(self, "labels", vector(self.labels, 8))

    @property
    def cell(self):
        return self.site, self.time.year, self.time.month


def baselines(earlier, issue):
    """Earlier records for one station. No evaluation labels enter the fit."""
    if len(earlier) != 32 or len({o.time for o in earlier}) != 32:
        raise ValueError("Expected 32 distinct fitting issues")
    if any(o.site != issue.site or o.scale != issue.scale or
           o.time+timedelta(hours=8) >= issue.time for o in earlier):
        raise ValueError("Check station, scale and maturity of training labels")

    def deciles(values):
        x = sorted(values)
        result = []
        for tau in TAUS:
            h = 31*tau
            j = floor(h)
            result.append(x[j]+(h-j)*(x[j+1]-x[j]))
        return result

    climate, cal = [], []
    for h in range(8):
        climate.append(deciles(o.labels[h] for o in earlier))
        offsets = deciles(o.labels[h]-o.last for o in earlier)
        cal.append([issue.last+x for x in offsets])
    return {"last": [[issue.last]*9 for _ in range(8)], "climate": climate, "cal": cal}


def paired_panel(origins, predictions, arms, eligible, *, weighting="equal", scaling="winter"):
    """Estimate joint risks from long-form forecasts and an explicit cell frame."""
    arms = tuple(arms)
    if not arms or len(set(arms)) != len(arms) or any(not isinstance(a, str) or not a for a in arms):
        raise ValueError("Specify distinct procedure names")
    if weighting not in ("equal", "selected", "eligible") or scaling not in ("winter", "floor", "degree"):
        raise ValueError("Unknown weighting or scaling")
    issues, scales = {}, {}
    for o in origins:
        k = o.site, o.time
        if k in issues or scales.setdefault(o.site, o.scale) != o.scale:
            raise ValueError("Duplicate origin or inconsistent station scale")
        issues[k] = o
    if not issues or {o.cell for o in issues.values()} != set(eligible):
        raise ValueError("Observation cells do not match the panel")
    losses = defaultdict(dict)
    for site, time, arm, prediction in predictions:
        key = site, time
        if key not in issues or arm not in arms or arm in losses[key]:
            raise ValueError("Unmatched, unexpected or duplicated prediction")
        o = issues[key]
        s = {"winter": o.scale, "floor": max(1, o.scale), "degree": 1}[scaling]
        losses[key][arm] = score(o.labels, prediction, twice=True, scale=s)
    groups = defaultdict(list)
    for key, o in sorted(issues.items()):
        if losses[key].keys() != set(arms):
            raise ValueError("Incomplete pairing")
        groups[o.cell].append([losses[key][a] for a in arms])
    weights = {}
    for cell, sample in groups.items():
        n, pop = len(sample), eligible[cell]
        if type(pop) is not int or n > pop or n == 1 < pop:
            raise ValueError("Invalid cell size or unidentified sampling variance")
        weights[cell] = {"equal": 1, "selected": n, "eligible": pop}[weighting]
    total = sum(weights.values())
    risk = [0.0]*len(arms)
    V = [[0.0]*len(arms) for _ in arms]
    for cell, sample in groups.items():
        n, pop = len(sample), eligible[cell]
        w = weights[cell]/total
        means = list(map(fmean, zip(*sample)))
        for i, x in enumerate(means):
            risk[i] += w*x
            if n == pop:
                continue
            for j, y in enumerate(means):
                cross = fsum((v[i]-x)*(v[j]-y) for v in sample)
                V[i][j] += w*w*(1/n-1/pop)*cross/(n-1)
    return dict(names=arms, mu=risk, V=V)
