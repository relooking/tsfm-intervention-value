"""Matched, timing and response experiments. Resampling limits enter as data."""
from itertools import product
from math import sqrt

from .paired import holm
from .theory import oracle


def matched(d, add):
    normal_cost, full = oracle()
    savings = {}
    for law in "LO":
        row = d[law]
        base = "matched/"+law+"/"
        for name, column in (("N", "N"), ("G", "G"), ("C3", "C")):
            add(base+"risk/"+name, row[column], "single", "quoted")
        scores = {"G": row["N"]-row["G"], "C3": row["N"]-row["C"],
                  "W": row["key_saving"], "direct": row["C"]-row["G"]}
        scores["M"] = scores["C3"]-scores["W"]
        savings[law] = scores
        for arm, x in scores.items():
            add(base+arm, x, "single", "quoted" if arm == "W" else "summary",
                d["limits"][law].get(arm))
        add(base+"order", scores["W"]-scores["direct"], interval=row["order_limits"])
        add(base+"native_pct", 100*scores["G"]/row["N"], "%")
        add(base+"excess_pct", 100*scores["G"]/(row["N"]-full), "%")
        add(base+"irrelevant", row["irrelevant"][0]-row["irrelevant"][1])
        for length, x in row["by_length"].items():
            add(base+length, x, "single", "quoted")
        slopes = row["slopes"]
        for label, item in slopes.items():
            add(base+label, item["point"], "loading", "quoted", (item["lo"], item["hi"]))
        add(base+"slope_change", slopes["gain"]["point"]-slopes["native"]["point"], "loading")
        subset = row["subset"]
        for prefix, stage in [("", "issued"), ("R", "fitted")]:
            for a in "NC":
                add(f"subset/{law}/{stage}/{a}-G", subset[prefix+a]-subset[prefix+"G"])
    delta = {k: savings["O"][k]-savings["L"][k] for k in savings["O"]}
    for key, x in delta.items():
        add("matched/delta/"+key, x, interval=d["limits"]["change"].get(key))
    add("matched/generic_pct", 100*delta["C3"]/delta["G"], "%")
    tests = d["tests"]
    adjusted = holm(t["p"] for t in tests)
    estimates = [delta["G"]]*3+[delta["M"]]*3+[savings["O"]["G"], savings["O"]["M"]]
    for i, (x, t, p) in enumerate(zip(estimates, tests, adjusted, strict=True), 1):
        add(f"matched/test{i}", x, interval=t["limits"], null=t["null"], p=t["p"], holm=p)
    scaled = {}
    for cell, x in d["unit_variance"].items():
        add("unit_variance/"+cell, x, "single", "quoted")
        own = .64 if cell.startswith("O") else 1
        b = int(cell[1:])/100
        scaled[cell] = x / (normal_cost * (sqrt(own) - sqrt(own-2*b*b)))
    interaction = (scaled["O40"]-scaled["L40"]) - (scaled["O32"]-scaled["L32"])
    add("unit_variance/interaction", interaction, "headroom")


def timing(d, add):
    for delay, sample in d.items():
        base = f"timing/{delay}/"
        scores = {}
        for law, arm in product("LO", "NGT"):
            key = law+arm
            r = sample[key]
            risk = (r["original"]+r["crossed"])/2
            scores[key] = dict(r, both=risk, J=risk-r["averaged"])
            if scores[key]["J"] < -1e-12:
                raise ValueError("Midpoint risk violates convexity")

        def diff(law, a, b, field="both", index=None):
            x, y = scores[law+a][field], scores[law+b][field]
            return x-y if index is None else x[index]-y[index]

        def delta(field="both", b="T", index=None):
            return diff("O", "G", b, field, index)-diff("L", "G", b, field, index)

        for view in ("original", "crossed", "both"):
            for law, edit in product("LO", "GT"):
                add(base+view+"/"+law+edit, diff(law, "N", edit, view))
            add(base+view+"/narrowing", delta(view))
        a, gap, k = delta(), delta(b="N"), delta("J")
        for law in "LO":
            add(base+"change_"+law, diff(law, "G", "T"))
        add(base+"gap", gap)
        add(base+"closed_pct", 100*a/gap, "%")
        add(base+"damage_pct", -100*diff("L", "G", "T")/a, "%")
        add(base+"K", k)
        add(base+"midpoint", delta("averaged"))
        add(base+"K_pct", 100*k/a, "%")
        add(base+"native_reference", delta("J", "N"))
        for j, length in enumerate((512, 2048)):
            add(base+f"material_{length}", delta("J_length", index=j)-delta("risk_length", index=j)/4)
        margins = dict(L0=diff("L", "N", "G", "original"),
                       minus_O0=diff("O", "G", "N", "original"), A0=delta("original"),
                       L=diff("L", "N", "G"), minus_O=diff("O", "G", "N"),
                       A=a-.001364, material=k-a/4, common=delta("star"), response=delta("energy"))
        for name, value in {**margins, "reduction": a}.items():
            se = sample["se"]["A" if name == "reduction" else name]
            half = 3.020754*se
            add(base+name, value, "squared" if name == "response" else "single",
                interval=(value-half, value+half), uncertainty="paired SE", se=se)


def probes(d, add):
    for i, bank in enumerate(d["sensor"], 1):
        for name in ("genuine", "held", "reverse"):
            extras = {"se": bank["se"]*1e-6, "uncertainty": "quoted paired SE"} if name == "reverse" else {}
            add(f"sensor/{i}/{name}", bank[name]*1e-6, "scaled_twice", "quoted", **extras)
    p, s, lo, hi, strong, low, high = d["prefix"]
    add("prefix/change", s-p, "probe", "summary", (lo, hi))
    add("prefix/strong", strong, "probe", "quoted", (low, high))
    plus, minus, diff, total, shuffled = d["signed"]
    for name, x in (("plus", plus), ("minus", minus), ("permuted", shuffled)):
        add("sign/"+name, x[0], "projection", "quoted", x[1:])
    add("sign/half_difference", (plus[0]-minus[0])/2, "projection", interval=diff)
    add("sign/half_sum", (plus[0]+minus[0])/2, "projection", interval=total)
