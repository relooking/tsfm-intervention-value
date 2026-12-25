"""Finite-panel calculations conditional on the fitted weather procedures."""
import csv
import json
from math import isclose

from .paired import Risks

RULES = {"raw": "Issued", "ols": "LS", "olsMean": "LS + mean",
         "pin": "Smooth", "pinMean": "Smooth + mean"}
PANELS = ("21", "19", "refit")


def german(moments, spec):
    forms = {"original": {}, "all": {}, "refit": {}}
    with spec.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            family = forms[row["family"]]
            if row["metric"] in family:
                raise ValueError("Repeated contrast")
            family[row["metric"]] = json.loads(row["weights"]), row["denominator"]
    expected = {p+s for p in ("19", "21") for s in
                ("", "_degree", "_floor", "_selected", "_eligible")} | {"refit"}
    if set(moments) != expected:
        raise ValueError("Unexpected panel set")
    # Deleted cells were censuses. This check is valid only for unchanged procedures.
    for a, b in zip(moments["21"]["V"], moments["19"]["V"], strict=True):
        if any(abs(x*(21/19)**2-y) > 1e-15 for x, y in zip(a, b, strict=True)):
            raise ValueError("Fixed-map covariance mismatch")
    rows = {}
    for panel in ["original", *moments]:
        old = panel == "original"
        source = moments["21" if old else panel]
        risk = Risks(source["names"], source["mu"], source["V"])
        definitions = forms[panel if old or panel == "refit" else "all"]
        if not old and definitions.keys() != source["shares"].keys():
            raise ValueError("Panel and concentration keys disagree")
        for metric, (w, ref) in definitions.items():
            z = (3 if metric.startswith("H/") else 4) if old else 5
            values = risk.contrast(w, z, ref)
            share = None if old else source["shares"][metric]
            direction = ("positive" if values["low"] > 0 else
                         "negative" if values["high"] < 0 else "open")
            if share is not None:
                if not 0 <= share <= 1:
                    raise ValueError("Invalid concentration")
                if share > .5:
                    direction = "withhold"
            key = panel + "/" + metric
            rows[key] = dict(id=key, panel=panel, metric=metric, multiplier=z,
                             unit="degC" if panel.endswith("_degree") else "scaled_twice",
                             point_class="quoted" if metric.startswith("R/") or metric == "rawN" else "summary",
                             **values, max_share=share, direction=direction)
    for k in ("raw_N", "raw_G", "raw_C", "last", "climate", "cal"):
        if not isclose(rows["19/R/"+k]["estimate"], rows["refit/R/"+k]["estimate"],
                       rel_tol=0, abs_tol=1e-12):
            raise ValueError("Refitting changed an issued forecast or baseline")
    return rows


def central(rows):
    for p in PANELS:
        for rule, label in RULES.items():
            result = dict(panel=p, fit_sites=19 if p == "refit" else 21,
                          eval_sites=21 if p == "21" else 19, rule=label)
            for name in ("last", "climate", "cal"):
                result[name] = rows[f"{p}/R/{name}"]["estimate"]
            for arm, display in zip("NGC", ("N", "G", "C3")):
                risk = rows[f"{p}/R/{rule}_{arm}"]["estimate"]
                result[display] = risk
                if arm != "N":
                    s = rows[f"{p}/S/{rule}/{arm}"]
                    for col in ("estimate", "low", "high", "pct", "pct_low", "pct_high"):
                        result[f"{display}_{col}"] = s[col]
            yield result


def verdict(*legs):
    """Each leg is (paired interval, required sign). Endpoints at zero stay open."""
    signs = [r["direction"] for r, sign in legs]
    if any(d in ("negative", "positive") and d != sign for d, (_, sign) in zip(signs, legs)):
        return "contradicted"
    if all(r["direction"] == sign for r, sign in legs):
        return "supported"
    return "open"


def decisions(rows):
    for p in ("original", *PANELS):
        for fit in ("ols", "pin"):
            for arm in "GC":
                def get(key):
                    return rows[f"{p}/{key}/{arm}"]
                raw, final = get("S/raw"), get("S/"+fit+"Mean")
                harm, win = get("raw2"), get("S2/"+fit)
                yield dict(panel=p, fit=fit, edit="C3" if arm == "C" else arm,
                           issued=raw["direction"], short=get("S/"+fit)["direction"],
                           adjusted=final["direction"], H=get("H/"+fit)["direction"],
                           point_reversal=raw["estimate"] < 0 < final["estimate"],
                           reversal=verdict((raw, "negative"), (final, "positive")),
                           point_material=min(harm["estimate"], win["estimate"]) > 0,
                           material=verdict((harm, "positive"), (win, "positive")))


def changes(rows, add):
    for fit in ("ols", "pin"):
        def h(p):
            return rows[f"{p}/H/{fit}/G"]["estimate"]
        base = f"change/{fit}/"
        add(base+"share_pct", 100*(1-19*h("19")/(21*h("21"))), "%")
        add(base+"drop_pct", 100*(1-h("19")/h("21")), "%")
        # All deleted strata are censuses. Only the retained sampling errors rescale.
        se = (21/19-1)*rows[f"21/H/{fit}/G"]["se"]
        effect = h("19")-h("21")
        add(base+"composition", effect, "scaled_twice", interval=(effect-5*se, effect+5*se),
            uncertainty="census deletion", se=se)
        add(base+"refitting", h("refit")-h("19"), "scaled_twice")
        for p in PANELS:
            def value(k):
                return rows[p+"/"+k]["estimate"]
            s = value(f"S/{fit}Mean/G")
            add(base+p+"/from_issued", s-value("S/raw/G"), "scaled_twice")
            if abs(s-value(f"S/{fit}/G")-h(p)) > 1e-12:
                raise ValueError("Inconsistent change in standing")
            direct = value(f"direct/{fit}Mean") - value(f"direct/{fit}")
            if abs(direct-value("specific/"+fit)) > 1e-12:
                raise ValueError("Inconsistent relative recovery")
    damage = rows["21/R/ols_G"]["estimate"]-rows["21/R/raw_G"]["estimate"]
    add("change/ols/offset_pct", 100*damage/rows["21/B/ols/G"]["estimate"], "%")
