"""Standard-library reconstruction of the simultaneous bounds from root moments."""
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from statistics import fmean

B = .010
ACTIONS = ("N", "G", "C3", "W")
WINDOWS = ("512", "1024", "2048")
METHODS = ("primary", "ridge", "boost", "boost_extra", "extra_trees", "policy")
STEPS = ("first", "second", "net")
LAMBDAS = (.025, .05, .10, .20, .40, .60, .80)
SMALL = {8, 9, 11, 12, 13, 16, 17, 20}
SCALES = dict(T2=B, T3=2*B, T4=2*B, L2=B, L3=2*B, L4=2*B, B3F=2*B, B4F=2*B,
              I4=4*B, U2=-B, Y3=-2*B, Y4=-2*B, A4=2*B, C4=-2*B, S4=2*B,
              Direct4=2*B, U4=-2*B)
NUMBERS = dict(zip([*range(2, 14), 15, 16, 17, 19, 20], SCALES, strict=True))
UNITS = {a: B if a == "N" else 2*B for a in ACTIONS}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def close(x, y):
    require(math.isclose(x, y, rel_tol=2e-12, abs_tol=2e-14), f"identity: {x} vs {y}")


def allocation():
    close(.0125+11*.0025+8*.0005+3*.00125+20/16000+(60+30+30)/120000, .05)
    require(len(SMALL) == 8 and len(NUMBERS) == 17, "family")


def kl(x, n, threshold, upper=False):
    """Outward endpoint in normalized units. Protect both degenerate boundaries."""
    require(0 <= x <= 1 and n > 0 and threshold > 1, "KL inputs")
    d = math.log(threshold)/n
    if x == 0:
        q = -math.expm1(-d) if upper else 0.
    elif x == 1:
        q = 1. if upper else math.exp(-d)
    else:
        lo, hi = (x, 1.) if upper else (0., x)
        for _ in range(90):
            q = (lo+hi)*.5
            if q == lo or q == hi:
                break
            value = x*(math.log(x)-math.log(q))+(1-x)*(math.log1p(-x)-math.log1p(-q))
            if (value > d) == upper:
                hi = q
            else:
                lo = q
        q = hi if upper else lo
    return min(1., q+2e-13) if upper else max(0., q-2e-13)


def log_e(n, total, square, m):
    terms = [v*total+(math.log1p(-v)+v)*square-n*math.log1p(v*m) for v in LAMBDAS]
    peak = max(terms)
    return peak + math.log(math.fsum(math.exp(t-peak) for t in terms)/len(terms))


def lower(n, total, square, threshold):
    require(n > 0 and threshold > 1 and total**2/n-1e-9 <= square <= n+1e-9
            and square >= 0 and abs(total) <= n+1e-9, "score moments")
    lo, hi = -1., 1.
    for _ in range(64):
        mid = (lo+hi)*.5
        if log_e(n, total, square, mid) >= math.log(threshold):
            lo = mid
        else:
            hi = mid
    return max(-1., lo-2e-13)


def ratio(gain, opportunity):
    require(opportunity >= 0 and gain <= opportunity+2e-14, "oracle order")
    if opportunity == 0:
        return None
    return gain/opportunity


def interval(lo, hi):
    require(math.isfinite(lo) and math.isfinite(hi) and lo <= hi, f"incompatible {lo}, {hi}")
    return [lo, hi]


def capture(omega, regret, visibility):
    a, b = omega
    c, d = regret
    l, u = visibility
    same = interval(max(0., a-u), b-l)
    error = interval(max(0., c-u), d-l)
    band = interval(1-d/a, 1-c/b) if a > 0 else None
    local = None
    if same[0] > 0:
        corners = [x/y for x in (a-d, b-c) for y in same]
        local = band if l == u == 0 else interval(min(corners), min(1., max(corners)))
    return dict(capture_band=band, same_opportunity=same, same_error=error, same_fraction=local)


def post_hoc_capture(omega, regret, lower):
    """Intersect the prespecified full-history band with the paired gain bound."""
    a, b = interval(*omega)
    c, d = interval(*regret)
    require(b >= 0 and c >= 0 and math.isfinite(lower), "invalid capture inputs")
    result = dict(units="fraction", source="paired ridge, statements 21–23 and group 24",
                  status="unresolved", paired_lower=None, intersection=None)
    require(Fraction(lower) + Fraction(c) <= Fraction(b), "empty capture intersection")
    if a <= 0:
        if b == 0:
            result["status"] = "undefined"
        return result

    # Keep the lower endpoint conservative when converting the quotient to float.
    q = Fraction(lower) / Fraction(b if lower >= 0 else a)
    require(q >= -sys.float_info.max, "nonfinite capture bound")
    bound = float(q)
    if bound > q:
        bound = math.nextafter(bound, -math.inf)
    band = interval(max(1-d/a, bound), 1-c/b)
    result.update(status="resolved", paired_lower=bound, intersection=band)
    return result


def infer(data, n=18432):
    allocation()
    require(data["n"] == n and n%4 == 0, "root count")
    folds = data["folds"]
    require(len(folds) == 2 and all(f["side"] == [n//4]*2 for f in folds), "balance")
    def score(key, scale, threshold=None, both=False):
        vals = [f["scores"][key] for f in folds]
        bounds = []
        for count, s, q, unit, raw in vals:
            require(count == n//2 and scale == unit and math.isfinite(raw), "score scale or count")
            if threshold:
                bound = lower(count, s, q, threshold)*scale
                if both:
                    bound = interval(bound, -scale*lower(count, -s, q, threshold))
                bounds.append(bound)
        out = dict(mean=scale*math.fsum(t[1] for t in vals)/n, raw=math.fsum(t[4] for t in vals)/n)
        if bounds:
            out.update(folds=bounds, limit=list(map(fmean, zip(*bounds))) if both else fmean(bounds))
        return out

    statements = {str(i): dict(score(k, SCALES[k], 4000 if i in SMALL else 800), name=k)
                  for i, k in NUMBERS.items()}
    for i, key, scale, threshold in ((1, "K2", B/2, 80), (14, "K4", B, 400), (18, "KRD", B, 400)):
        info = score(key, scale)
        info.update(name=key, limit=scale*kl(info["mean"]/scale, n, threshold))
        statements[str(i)] = info
    def limit(i):
        return statements[str(i)]["limit"]
    require(limit(1) <= B/4, "incompatible binary certificate")
    lv = 2*limit(1)/(1+math.sqrt(1-4*limit(1)/B))
    statements["1"].update(residual=lv, positive=lv>0, previous_floor=lv>.00026260,
                           increment_reference=interval(0., B/2-lv))
    ideal = {"first2":interval(max(0., limit(5)), min(B/2, limit(11))-lv),
             "first3":interval(max(0., limit(6)), min(B, limit(12))),
             "first4":interval(max(0., limit(7)), min(B, limit(13))),
             "second4":interval(limit(14), min(B, limit(16))),
             "net4":interval(limit(18), min(B, limit(20)))}
    ideal["sum"] = [sum(pair) for pair in zip(ideal["first4"], ideal["second4"])]
    interval(max(ideal["net4"][0], ideal["sum"][0]), min(ideal["net4"][1], ideal["sum"][1]))

    def bounded(key, scale, split):
        cells = [f["scores"][key] for f in folds]
        require(all(c[3] == scale and c[0] == n//2 for c in cells), "nonnegative moment")
        values = [c[1]/c[0] for c in cells]
        if not split:
            values = [fmean(values)]
        count = n//len(values)
        bands = [[scale*kl(x, count, 16000, u) for u in (False, True)] for x in values]
        return dict(means=[scale*x for x in values], limits=bands, band=list(map(fmean, zip(*bands))))

    fixed = {a:score("fixed/"+a, B) for a in ACTIONS}
    native = data["native_sum"]/n
    for v in fixed.values():
        v["risk"] = native-v["raw"]
    def leaders(table, key):
        value = max(d[key] for d in table.values())
        return value, [k for k, d in table.items() if d[key] == value]
    best, names = leaders(fixed, "mean")
    best_raw, raw_names = leaders(fixed, "raw")
    h = {a:bounded("H/"+a, UNITS[a], False) for a in ACTIONS}
    omega = min(item["means"][0] for item in h.values())
    om_band = list(map(min, zip(*(v["band"] for v in h.values()))))
    oracle = score("O4", B)
    close(omega, oracle["mean"]-best)
    raw_omega = min(score("H/"+a, UNITS[a])["raw"] for a in ACTIONS)
    close(raw_omega, oracle["raw"]-best_raw)
    oracle.update(omega=omega, band=om_band, H=h, raw_omega=raw_omega,
                  risk=native-oracle["raw"], bounded_leaders=names, raw_leaders=raw_names,
                  status="zero" if omega == 0 else "unstable" if om_band[0] <= 0 else "resolved")
    results = {}
    bench = {}
    for j, t in enumerate(WINDOWS):
        row = {}
        paired = {}
        for method in METHODS:
            prefix = method+"/"+t
            main = method == "primary"
            pay = score(prefix, B)
            comp = {a:score(prefix+"/"+a, UNITS[a], 1600 if main else 120000) for a in ACTIONS}
            theta = min(v["mean"] for v in comp.values())
            raw = min(v["raw"] for v in comp.values())
            bound = min(v["limit"] for v in comp.values())
            close(theta, pay["mean"]-best)
            close(raw, pay["raw"]-best_raw)
            m = score("M/"+prefix, 2*B)
            close(m["mean"]+theta, omega)
            close(m["raw"]+raw, raw_omega)
            record = dict(pay, risk=native-pay["raw"], theta=theta, lower=bound, fixed=comp,
                          raw_gain=raw, regret=m["mean"], raw_regret=m["raw"],
                          fraction=ratio(theta, omega), raw_fraction=ratio(raw, raw_omega),
                          positive=bound>0, sign_conflict=theta*raw<0)
            if main:
                statements[str(21+j)] = dict(name="fixed/"+t, mean=theta, raw=raw, limit=bound, components=comp)
                limits = bounded("M/"+prefix, 2*B, True)
                record["group24"] = limits
                record.update(capture(om_band, limits["band"], (ideal["net4"], ideal["second4"], [0., 0.])[j]))
                record["post_hoc_full_capture"] = post_hoc_capture(om_band, limits["band"], bound)
            else:
                pair = score("gap/"+prefix, 2*B, 120000, True)
                for k in ("mean", "raw"):
                    close(pair[k], row["primary"][k]-pay[k])
                paired[method] = pair
            row[method] = record
        results[t] = row
        lo, hi = map(min, zip(*(p["limit"] for p in paired.values())))
        lead = min(p["mean"] for p in paired.values())
        v, w = paired["boost"], paired["boost_extra"]
        bench[t] = dict(paired=paired, best_gap=lead, interval=interval(lo, hi),
                        leaders=[k for k, p in paired.items() if p["mean"] == lead],
                        feature_gain=v["mean"]-w["mean"], feature_raw=v["raw"]-w["raw"],
                        feature_band=interval(v["limit"][0]-w["limit"][1], v["limit"][1]-w["limit"][0]))

    history = {}
    for method in METHODS:
        cells = {}
        for step, i, start, end in zip(STEPS, (4, 15, 19), (0, 1, 0), (1, 2, 2)):
            value = statements[str(i)] if method == "primary" else score(method+"/"+step, 2*B, 120000)
            a, b = [results[WINDOWS[t]][method] for t in (start, end)]
            close(value["mean"], b["theta"]-a["theta"])
            close(value["raw"], b["raw_gain"]-a["raw_gain"])
            if omega > 0:
                close(value["mean"], (b["fraction"]-a["fraction"])*omega)
            cells[step] = value
        for f in folds:
            keys = ("T4", "A4", "Direct4") if method == "primary" else [method+"/"+s for s in STEPS]
            x, y, total = [f["scores"][k] for k in keys]
            for k in (1, 4):
                close((x[k]+y[k])/n, total[k]/n)
            close((x[2]+y[2]+2*f["products"][method])/n, total[2]/n)
        history[method] = cells
    weakest = min((history[m][s]["limit"], m, s) for m in METHODS for s in STEPS[:2])
    net = min(h["net"]["limit"] for h in history.values())
    robustness = dict(weakest=weakest, stepwise=weakest[0]>0, net=net>0, min_net=net,
                      average={s:fmean(d[s]["mean"] for d in history.values()) for s in STEPS})
    return dict(statements=statements, ideal=ideal, fixed=fixed, oracle=oracle, selectors=results,
                benchmark=bench, history=history, robustness=robustness)


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("moments.json")
    print(json.dumps(infer(json.loads(path.read_bytes())), indent=2, allow_nan=False))
