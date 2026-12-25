"""Keep the two US populations and their distinct lags separate."""
from .germany import RULES
from .paired import Risks


def weather(d, add):
    seasonal = Risks(d["names"], d["mu"], d["V"])
    for arm, x in seasonal.risk.items():
        add("seasonal/risk/"+arm, x, "scaled_twice", "quoted")
    for key, a, b, ref, threshold in [
            ("alone", "U", "N", "U", .02), ("shift", "Ns", "N", "Ns", .02),
            ("cost", "G", "N", "N", .01), ("restore_G", "P", "G", "N", 0),
            ("restore_N", "P", "N", "N", 0), ("restore_C3", "PC", "C3", "N", 0)]:
        row = seasonal.contrast({a: 1, b: -1}, 3, ref)
        add(f"seasonal/{key}_pct", row["pct"], "%", interval=(row["pct_low"], row["pct_high"]),
            uncertainty="paired Fieller", reference=ref)
        if threshold:
            w = {a: 1, b: -1}
            w[ref] -= threshold
            margin = seasonal.contrast(w, 3)
            add(f"seasonal/{key}_margin", margin["estimate"], "scaled_twice",
                interval=(margin["low"], margin["high"]), uncertainty="3 design SE", se=margin["se"])
    later = d["later"]
    for rule in RULES:
        for arm in "NGC":
            add(f"later/{rule}/risk/{arm}", later[rule+arm], "scaled_twice", "quoted")
        for arm in "GC":
            add(f"later/{rule}/{arm}", later[rule+"N"]-later[rule+arm], "scaled_twice")
    for j, rule in enumerate(("ols", "pin")):
        own = later[rule+"G"]-later[rule+"MeanG"]
        native = later[rule+"N"]-later[rule+"MeanN"]
        add(f"later/{rule}/H", own-native, "scaled_twice")
        for key, pair in zip(("G_center", "G_offsets", "imitation"), d["center"], strict=True):
            add(f"center/{rule}/{key}", pair[j]*1e-6, "scaled_twice", "quoted")
        for key, pair in d["shifted"].items():
            add(f"shifted/{rule}/{key}", pair[j]*1e-6, "scaled_twice", "quoted")
