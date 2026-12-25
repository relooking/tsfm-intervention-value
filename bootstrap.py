"""Optional expanded paired bootstrap. No study records are bundled."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import NormalDist

try:
    import numpy as np
except ImportError:
    raise SystemExit("Bootstrap unavailable without NumPy. Run python reproduce.py --all for aggregates.")

MATCHED = ["S_L", "S_O", "M_L", "M_O"]
CELLS = ["L40", "O32", "L32", "O40"]
PANEL = [f"T/{m}/{c}" for m in ("chronos2", "timestral-209M", "toto2", "timesfm3")
         for c in ["OL", *CELLS]] + ["P1", "P2", "P3"]
STREAMS = {"historical": (10000, 2026112709), "independent": (100000, 2026113640)}


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.reader(source, strict=True)
        header = next(rows, [])
        if header not in (MATCHED, MATCHED + ["dC"], CELLS, PANEL):
            raise ValueError("Unknown schema or column order")
        n = 256 if header == PANEL else 512
        x = np.array([list(map(float, r)) for r in rows])
    if x.shape != (n, len(header)) or not np.isfinite(x).all():
        raise ValueError(f"Expected {n} complete, finite paired rows")
    if len(np.unique(x, axis=0)) != n:
        raise ValueError("Repeated complete row. Verify independent units before proceeding.")
    return design(header, x)


def design(header, x):
    if header == PANEL:
        return PANEL, x, np.zeros(23)
    if header == CELLS:
        normal = NormalDist()
        k = sum(normal.pdf(normal.inv_cdf(i / 10)) for i in range(1, 10)) / 9
        # Fixed oracle gains, in the order of the four primary hypotheses.
        h = [k * (math.sqrt(1-a*a) - math.sqrt(1-a*a-2*b*b))
             for a, b in [(0, .4), (.6, .32), (0, .32), (.6, .4)]]
        l40, o32, l32, o40 = (x / h).T
        return ["Q1", "Q2", "Q3", "Q4", "Q5"], np.c_[x, (o40-l40)-(o32-l32)], np.zeros(5)
    sl, so, ml, mo = x[:, :4].T
    ds, dm = so-sl, mo-ml
    z = np.c_[ds, ds, ds, dm, dm, dm, so, mo, x[:, 4:]]
    return [f"P{i}" for i in range(1, 9)], z, np.array(
        [0, -.003785, .003785, 0, -.0049635, .0049635, 0, 0])


def expand(z, draws, seed, chunk=256):
    n = len(z)
    rng = np.random.Generator(np.random.PCG64(seed))
    digest = hashlib.sha256(np.full(n, 1/n, dtype="<f8").tobytes())
    means = np.empty((draws, z.shape[1]))
    for start in range(0, draws, chunk):
        count = min(draws-start, chunk)
        index = rng.integers(n, size=(count, n), dtype=np.int64)
        weights = np.array([np.bincount(row, minlength=n) for row in index], dtype="<f8") / n
        digest.update(weights.astype("<f8", copy=False).tobytes())
        means[start:start+count] = weights @ z
    v = n-1
    t = NormalDist().inv_cdf(.975)**2
    factor = math.sqrt(n/v) * (1 + (t+1)/(4*v) + (5*t*t+16*t+3)/(96*v*v)
                               + (3*t**3+19*t*t+17*t-15)/(384*v**3))
    point = z.mean(0)
    return point, point + factor*(means-point), digest.hexdigest()


def infer(names, point, sample, null):
    m = len(names)
    if not np.isfinite(point).all() or not np.isfinite(sample).all():
        raise ValueError("Nonfinite bootstrap result")
    a = sample[:, :m]
    lo = (a <= null).sum(0)
    hi = (a >= null).sum(0)
    p = np.minimum(1, 2*(np.minimum(lo, hi)+1)/(len(a)+1))
    order = np.argsort(p)
    holm = np.empty_like(p)
    holm[order] = np.minimum(1, np.maximum.accumulate(p[order]*np.arange(m, 0, -1)))
    tail = .025/m
    limits = np.quantile(a, [tail, .025, .975, 1-tail], axis=0, method="linear")
    results = {}
    for i, key in enumerate(names):
        direction = "unresolved"
        if holm[i] < .05:
            direction = "above" if point[i] > null[i] else "below"
        results[key] = dict(null=null[i], estimate=point[i], protected_lo=limits[0,i],
                            marginal_lo=limits[1,i], marginal_hi=limits[2,i],
                            protected_hi=limits[3,i], p=p[i], holm=holm[i], decision=direction)
    out = {"tests": results}
    if sample.shape[1] > m:
        den = a[:, 0]
        if abs(point[0]) <= 1e-12 or np.any(den*np.sign(point[0]) <= 1e-12):
            out["ratio"] = "Unstable denominator. No descriptive interval."
        else:
            ratio = sample[:, m]/den
            out["ratio"] = dict(estimate=point[m]/point[0], min_abs_den=np.min(abs(den)),
                                marginal=np.quantile(ratio, [.025, .975]).tolist())
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--stream", choices=STREAMS, default="historical")
    args = parser.parse_args()
    names, z, null = read(args.file)
    draws, seed = STREAMS[args.stream]
    point, sample, digest = expand(z, draws, seed)
    if len(z) == 512 and draws == 10000 and digest != (
            "e2d91e3a54cf8aa8f9291497c7c08adbe88e5f7653b27bc61844c0fa43859517"):
        raise ValueError("Historical count weights differ")
    print(json.dumps(dict(n=len(z), draws=draws, seed=seed, weights_sha256=digest,
                          **infer(names, point, sample, null)), allow_nan=False, indent=2))
