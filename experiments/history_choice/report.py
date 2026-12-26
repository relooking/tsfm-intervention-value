"""Rebuild the decision tables from paired fold summaries with the standard library."""
import argparse
import json
import math
from fractions import Fraction
from pathlib import Path

from .limits import ACTIONS, METHODS, STEPS, WINDOWS, close, infer, require

HERE = Path(__file__).parent
OUTPUT = HERE.parents[1] / "docs" / "decision-tables.md"
LABELS = dict(zip(METHODS, ("Primary", "Direct ridge", "Matched boosting", "Enriched boosting",
                           "Randomized trees", "Policy tree"), strict=True))
CHANGES = ("512 → 1,024", "1,024 → 2,048", "512 → 2,048")
TARGETS = (
    "Binary twin witness", "Binary first gain", "Three-action first gain", "Four-action first gain",
    "Binary first witness", "Three-action first witness", "Four-action first witness",
    "Add C3 at 1,024", "Add W at 1,024", "First gain with W minus without W",
    "Binary regret at 512", "Three-action upper witness", "Four-action upper witness",
    "Four-action twin witness", "Four-action second gain", "Four-action regret at 1,024",
    "Twin action exchange", "Direct lower witness", "Four-action direct gain",
    "Four-action regret at 512", "Best constant gap at 512", "Best constant gap at 1,024",
    "Best constant gap at 2,048",
)


def number(x):
    return f"{1000*x:.5f}".replace("-", "−")


def pct(x):
    return "undefined" if x is None else f"{100*x:.2f}%".replace("-", "−")


def band(limits, fmt=number):
    if limits is None:
        return "unresolved"
    return "[" + ", ".join(map(fmt, limits)) + "]"


def outward_pct(x, upper=False):
    """Round the exact binary endpoint outwards to a hundredth of a percent."""
    units = (math.ceil if upper else math.floor)(Fraction(x)*10000)
    whole, part = divmod(abs(units), 100)
    return f"{'−' if units < 0 else ''}{whole}.{part:02d}%"


def post_hoc_row(t, rule):
    extra = rule["post_hoc_full_capture"]
    if extra["intersection"] is None:
        return [t, pct(rule["fraction"]), extra["status"], extra["status"]]
    lo, hi = extra["intersection"]
    return [t, pct(rule["fraction"]), outward_pct(extra["paired_lower"]),
            f"[{outward_pct(lo)}, {outward_pct(hi, upper=True)}]"]


def table(headers, rows):
    yield "| " + " | ".join(headers) + " |"
    yield "| --- |" + " ---: |"*(len(headers)-1)
    for row in rows:
        require(len(row) == len(headers), "table width")
        yield "| " + " | ".join(map(str, row)) + " |"


def render(data):
    est = infer(data)
    n, folds = data["n"], data["folds"]
    rules, oracle = est["selectors"], est["oracle"]
    sections = ["# Paired decision tables",
                "[Interpretation](decision-results.md) · [Methods](decision-methods.md) · "
                "[Reproduce](decision-reproduction.md) · [Grouped inputs](../experiments/history_choice/moments.json)",
                "All loss quantities below are **thousandths of one expected single-pinball loss**. "
                "Divide by 1,000 for the original units. Positive gains favor the first named rule. "
                "The bounded reward clips each saving versus native at ±0.010 before averaging. "
                "Raw columns keep the same decisions and omit clipping. Only the stated bounded "
                "limits share the 95% simultaneous guarantee. Endpoints are rounded for display. "
                "Decisions use the unrounded values."]
    def add(headers, rows):
        sections.append("\n".join(table(headers, rows)))
    def mean(k, raw=False):
        cells = [f["scores"][k] for f in folds]
        return sum(c[4] if raw else c[1]*c[3] for c in cells)/n

    sections.extend(["## Always choosing one forecast",
                     "Risk is the absolute raw loss. The two savings columns use N as the baseline. "
                     "Oracle regret compares each constant with the best bounded action on each display."])
    add(["Action", "Risk", "Raw saving", "Bounded saving", "Oracle regret", "Regret interval"],
        ((a, number(v["risk"]), number(v["raw"]), number(v["mean"]),
          number(oracle["H"][a]["means"][0]), band(oracle["H"][a]["band"]))
         for a, v in est["fixed"].items()))
    sections.append(f"Best observed bounded choice **{', '.join(oracle['bounded_leaders'])}**. "
                    f"Best observed raw choice **{', '.join(oracle['raw_leaders'])}**. "
                    f"The bounded opportunity is **{number(oracle['omega'])}** {band(oracle['band'])}. "
                    f"The descriptive raw opportunity is {number(oracle['raw_omega'])}. "
                    f"Raw oracle risk is {number(oracle['risk'])}.")
    sections += ["## Learning to choose",
                 "Gain compares each rule with the best observed constant on the indicated scale. "
                 "The lower limit targets its advantage over the population-best constant. "
                 "Capture divides bounded gain by the common opportunity. A negative fraction means harm."]
    for window in WINDOWS:
        sections.append(f"### {int(window):,} observations")
        add(["Selector", "Risk", "Raw gain", "Gain", "Lower", "Regret", "Capture"],
            ((LABELS[m], number(v["risk"]), number(v["raw_gain"]), number(v["theta"]),
              number(v["lower"]), number(v["regret"]), pct(v["fraction"])) for m, v in rules[window].items()))
        b = est["benchmark"][window]
        sections.append("Primary minus each alternative in bounded reward, with paired two-sided limits. "
                        "A negative gap favors the alternative. The last row uses the minimum across five gaps.")
        rows = [(LABELS[m], number(v["mean"]), band(v["limit"]), number(v["raw"])) for m, v in b["paired"].items()]
        rows.append(("Best of five", number(b["best_gap"]), band(b["interval"]),
                     number(min(v["raw"] for v in b["paired"].values()))))
        add(["Alternative", "Gap", "Paired interval", "Raw gap"], rows)
        sections.append(f"Highest observed bounded reward among alternatives — {', '.join(LABELS[k] for k in b['leaders'])}. "
                        f"Enriched minus matched boosting is {number(b['feature_gain'])} {band(b['feature_band'])}, "
                        f"with raw difference {number(b['feature_raw'])}.")

    sections += ["## Opportunity at each visibility",
                 "The oracle can choose separately for every display. The first interval measures how much of "
                 "that full opportunity the primary rule captures. The last three columns instead use an ideal "
                 "chooser restricted to the same visible rows as the rule. A zero lower denominator leaves the "
                 "corresponding fraction unresolved."]
    add(["Rows", "Capture interval", "Regret interval", "Visible opportunity", "Remaining error", "Visible capture"],
        ((w, band(v["capture_band"], pct), band(v["group24"]["band"]), band(v["same_opportunity"]),
          band(v["same_error"]), band(v["same_fraction"], pct))
         for w in WINDOWS for v in [rules[w]["primary"]]))
    sections += ["## Post hoc bound on full-history capture",
                 "For paired ridge only, intersect the original capture interval above with the "
                 "lower limit implied by the paired gain over the best constant. Both hold on the "
                 "same simultaneous 95% event. The original table and point estimates round to nearest. In this panel "
                 "lower limits round down and upper limits round up to 0.01 percentage point. "
                 "The upper endpoint is unchanged before rounding. "
                 "[Derivation and scope](decision-methods.md#post-hoc-bound-on-full-history-capture)"]
    add(["Rows", "Captured", "Paired lower limit", "Combined interval"],
        (post_hoc_row(t, rules[t]["primary"]) for t in WINDOWS))
    sections += ["## Paired gains within each rule",
                 "Each cell reports the bounded gain, its simultaneous lower limit and the raw gain, in that order. "
                 "Positive values favor the longer history. The direct gain is the sum of the adjacent gains on "
                 "the same roots. Its bound uses the paired net change."]
    add(["Selector", *CHANGES],
        ((LABELS[m], *(" / ".join(number(h[s][k]) for k in ("mean", "limit", "raw")) for s in STEPS))
         for m, h in est["history"].items()))
    robust = est["robustness"]
    verdict = lambda flag: "supported" if flag else "unresolved"
    sections.append(f"Across all six rules the smallest adjacent lower limit is {number(robust['weakest'][0])} "
                    f"(uniform stepwise gain {verdict(robust['stepwise'])}). "
                    f"The smallest direct lower limit is {number(robust['min_net'])} "
                    f"(uniform net gain {verdict(robust['net'])}).")

    sections += ["## The 23 numbered statements",
                 "For witnesses, the mean and limit refer to the observable quantity, before converting to an "
                 "ideal bound. Statements 21–23 use the minimum over four paired comparisons. Their raw columns "
                 "take the minimum on the raw scale. See the [error allocation](decision-methods.md#which-uncertainty-statements-hold-together)."]
    add(["Statement", "Mean", "Raw", "Limit", "Direction"],
        ((f"{i}. {label}", number(v["mean"]), number(v["raw"]), number(v["limit"]),
          "upper" if i in (11, 12, 13, 16, 20) else "lower")
         for i, label in enumerate(TARGETS, 1) for v in [est["statements"][str(i)]]))
    sections.append("The refined binary residual lower limit is " + number(est["statements"]["1"]["residual"]) + ".")
    ideal = est["ideal"]
    add(["Menu", "More history", "Ideal gain interval"],
        ((label, CHANGES[j], band(ideal[key])) for label, j, key in (
            ("N, G", 0, "first2"), ("N, G, C3", 0, "first3"), ("All four", 0, "first4"),
            ("All four", 1, "second4"), ("All four", 2, "net4"))))
    sections.append("### What changes when the menu grows?")
    sections.append("Each row compares a fitted rule with its counterpart on a smaller menu. "
                    "The interaction is the second gain minus the first. Only the W interaction "
                    "has a dedicated simultaneous lower limit.")
    add(["Action added", "Gain at 512", "Gain at 1,024", "Interaction", "Raw interaction"],
        ((a, number(mean("B"+i+"R")), number(mean("B"+i+"F")), number(mean("I"+i)),
          number(mean("I"+i, True))) for a, i in [("C3","3"), ("W","4")]))
    sections += ["## Action use", "Each row gives shares in the order N, G, C3 and W. The two twins each carry "
                 "weight ¼ and the third display carries ½. The final column is agreement with the primary rule."]
    def shares():
        for w, width in enumerate(WINDOWS):
            for m, label in LABELS.items():
                u = [f["usage"][m][w] for f in folds]
                counts = [sum(x["mass"][i] for x in u) for i in range(4)]
                close(sum(counts), n)
                yield (label, width, *(pct(v/n) for v in counts), pct(sum(x["match"] for x in u)/n))
    add(["Rule", "Rows", *ACTIONS, "Agreement"], shares())
    sections += ["## Primary action transitions",
                 "Rows give the shorter-history action and columns the longer-history action. Each cell shows "
                 "**root equivalents / bounded contribution / raw contribution**. Contributions use the whole "
                 "sample as denominator, so the off-diagonal entries sum to the corresponding paired gain "
                 "before rounding. A return means the 2,048 choice equals the 512 choice after a change at 1,024."]
    for step, label in zip(STEPS, CHANGES, strict=True):
        sections.append(f"### {label}")
        cells = [f["transitions"]["primary"][step] for f in folds]
        rows = []
        totals = [0., 0., 0.]
        for i, a in enumerate(ACTIONS):
            row = [a]
            for j in range(4):
                values = [sum(c[k][i][j] for c in cells) for k in ("mass", "clipped", "raw")]
                totals = [x+y for x, y in zip(totals, values)]
                row.append(f"{values[0]:,.2f} / {number(values[1]/n)} / {number(values[2]/n)}")
            rows.append(row)
        add(["From ↓ / to →", *ACTIONS], rows)
        close(totals[0], n)
        for i, k in enumerate(("mean", "raw"), 1):
            close(totals[i]/n, est["history"]["primary"][step][k])
        for k in ("clipped", "raw"):
            sizes = [sum(c[k+"_switches"][i] for c in cells) for i in range(3)]
            require(sum(sizes) == sum(c["count"][i][j] for c in cells for i in range(4)
                                     for j in range(4) if i != j), "switch counts")
            sections.append(f"Changed displays by {k} reward, unweighted — {sizes[0]:,} worse, "
                            f"{sizes[1]:,} tied, {sizes[2]:,} better.")
    sections.append(f"Returns across all three windows — {sum(c['return_count'] for c in cells):,} displays.")
    return "\n\n".join(sections)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="replace docs/decision-tables.md")
    args = parser.parse_args()
    output = render(json.loads((HERE/"moments.json").read_bytes()))
    if args.write:
        OUTPUT.write_bytes(output.encode("utf-8"))
    else:
        import sys
        sys.stdout.buffer.write(output.encode("utf-8"))


if __name__ == "__main__":
    main()
