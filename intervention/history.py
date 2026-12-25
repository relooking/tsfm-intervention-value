"""Fixed-forecast rescoring, planning comparisons and bounded decision regret."""
from math import log


def kl_limit(x, scale, lower):
    t = x/scale
    if not 0 < t < 1:
        raise ValueError("Moment outside the open bounded range")
    lo, hi = (0, t) if lower else (t, 1)
    for _ in range(60):
        q = (lo+hi)/2
        divergence = t*log(t/q)+(1-t)*log((1-t)/(1-q))
        if (4096*divergence > log(80)) == lower:
            lo = q
        else:
            hi = q
    return q*scale


def history(d, add):
    for length, rows in d["rescored"].items():
        changes = [(b-a)/1000 for a, b in rows]
        for label, x, pair in zip(("L", "O", "weighted_O"), changes, rows, strict=True):
            for p, score in zip(("0.0", "0.6"), pair, strict=True):
                add(f"rescore/{length}/{label}/{p}", score/1000, "single", "quoted")
            add(f"rescore/{length}/{label}", x)
        add(f"rescore/{length}/interaction", changes[1]-changes[0])
        add(f"rescore/{length}/weighted_interaction", changes[2]-changes[0])
    risks = d["risks"]

    def saving(key, j=1):
        return risks[key][0]-risks[key][j]

    for p in ("0.6", "0.0"):
        for j, edit in enumerate(("G", "C3"), 1):
            base = f"planning/{p}/{edit}/"
            limits = d["planning_limits"] if p == "0.6" and j == 1 else [None]*3
            ll, ol, lo, oo = [saving(f"I/{p}/{cell}", j) for cell in ("LL", "OL", "LO", "OO")]
            for k, x, bounds in [("LL", ll, None), ("OL", ol, None), ("LO", lo, limits[0]),
                                 ("OO", oo, limits[1]), ("recent_L", ol-ll, None),
                                 ("recent_O", oo-lo, limits[2]), ("interaction", oo-lo-ol+ll, None)]:
                add(base+k, x, interval=bounds)
    for name, a, b in (("suffix", "LO*", "OO*"), ("LO_donor", "LO", "OO@L"),
                       ("OO_donor", "LO@O", "OO")):
        add("planning/"+name, saving("I/0.6/"+b)-saving("I/0.6/"+a))
    for j, arm in enumerate(("N", "G", "C3")):
        add("planning/risk_change/"+arm, risks["I/0.6/OO"][j]-risks["I/0.6/LO"][j])
    for rule in ("short", "free"):
        add("planning/"+rule, saving(rule+"/0.6/OO")-saving(rule+"/0.6/LO"))
    a, b, c, e = d["paths"]
    add("planning/baseline_first", a+b)
    add("planning/displacement_first", c+e)
    a, b, c, e, strong = d["counts"]
    add("memory/switches", a+b, "pairs")
    add("memory/forced", c+e, "pairs")
    add("memory/forced_clear", strong, "pairs", "quoted")
    bounds = []
    for i, x in enumerate(d["slot_means"]):
        bound = kl_limit(x, .010 if i % 2 else .005, i % 2 == 0)
        bounds.append(bound)
        add(f"memory/slot{i+1}", bound)
    # Smaller root on the increasing part of v*(1-v/b), b=.010.
    lower = .005*(1-(1-4*bounds[2]/.010)**.5)
    add("memory/lower", lower)
    add("memory/increment_lower", max(0, bounds[0]-bounds[3]))
    add("memory/increment_upper", .005-lower)
