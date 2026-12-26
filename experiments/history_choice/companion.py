"""Additional decision tables for the Technical Supplement (standard library)."""
import csv
import json
import math
import sys

from .limits import ACTIONS, STEPS, WINDOWS, close, infer, require
from .report import HERE, pct, table

MENUS = ("binary", "three", "primary")


def validate_transitions(fold):
    usage = fold["usage"]["primary"]
    for step, (start, end) in zip(STEPS, ((0, 1), (1, 2), (0, 2)), strict=True):
        change = fold["transitions"]["primary"][step]
        for field in ("count", "mass", "clipped", "raw"):
            cells = change[field]
            require(len(cells) == 4 and all(len(row) == 4 for row in cells), "four actions")
            if field in ("count", "mass"):
                require(list(map(sum, cells)) == usage[start][field], "earlier actions in rows")
                require(list(map(sum, zip(*cells))) == usage[end][field], "later actions in columns")
            else:
                require(all(cells[i][i] == 0 for i in range(4)), "unchanged action")
                score = fold["scores"][("T4", "A4", "Direct4")[STEPS.index(step)]]
                total = score[4] if field == "raw" else score[1]*score[3]
                close(math.fsum(map(sum, cells)), total)


def millionths(x):
    return f"{x*1e6:.2f}".replace("-", "−")


def render(data, assignments):
    est = infer(data)
    n, folds = data["n"], data["folds"]
    for fold in folds:
        validate_transitions(fold)
    parts = ["# Paired ridge by menu, assignment and evaluation fold",
             "[Technical supplement](technical-supplement.pdf) · [Methods](decision-methods.md) · "
             "[Main tables](decision-tables.md) · [Rebuild](decision-reproduction.md)",
             "These tables complement Sections S6–S9. Savings, changes and limits here are in **millionths** "
             "of expected single-pinball loss. Multiply the thousandths in the main tables by 1,000 to compare. "
             "Risks here are in original units. Raw summaries are descriptive. The bounded criterion clips each "
             "saving against N at ±0.010 before averaging."]

    def add(headers, rows):
        parts.append("\n".join(table(headers, rows)))

    parts += ["## Menu and history", "Savings are relative to native. Each of the 18,432 roots allocates "
              "¼, ¼ and ½ to the three displays. A zero share can reflect an unavailable action. "
              "Use [grouped scores](../experiments/history_choice/moments.json) for the unrounded totals."]
    rows, by_law = [], []
    for m, menu in enumerate(MENUS, 2):
        label = "".join(ACTIONS[:m])
        for i, width in enumerate(WINDOWS):
            key = ("Q", "P", "Dpay")[i] + str(m)
            cells = [f["scores"][key] for f in folds]
            raw = math.fsum(c[4] for c in cells)/n
            bounded = math.fsum(c[1]*c[3] for c in cells)/n
            mass = [sum(f["usage"][menu][i]["mass"][j] for f in folds) for j in range(4)]
            require(sum(mass) == n and not any(mass[m:]), "menu weights")
            rows.append([label, width, f"{data['native_sum']/n-raw:.8f}", millionths(raw),
                         millionths(bounded), *(pct(v/n) for v in mass)])
            combined = [0]*4
            for law in ("L", "O"):
                counts = assignments[law, label, width]
                require(len(counts) == 4 and min(counts) >= 0 and sum(counts) == 2*n, "quarter weights")
                combined = [x+y for x, y in zip(combined, counts)]
                by_law.append([label, width, law, *(pct(v/(2*n)) for v in counts)])
            require(combined == [4*x for x in mass], "assignment totals")
    add(["Menu", "Rows", "Risk", "Raw", "Bounded", *ACTIONS], rows)
    parts += ["## Action shares by twin law",
              "The law refers to the twins. Each row includes the third display too. "
              "The [reported counts](../experiments/history_choice/assignment.csv) use 36,864 quarter units "
              "per assignment (9,216 roots). The grouped data check both assignments combined. "
              "Recounting within each assignment requires stored decisions."]
    add(["Menu", "Rows", "Twin law", *ACTIONS], by_law)
    parts += ["## Conditional twin diagnostics",
              "A switch means the raw saving versus N changed sign strictly. SE is the marginal standard error "
              "of its proportion, with equal fixed stratum weights for the mixture. Near counts use absolute "
              "raw savings below 0.001 on each twin. Changes are second minus first and their absolute values. "
              "K is half the smaller absolute bounded saving on switches and zero otherwise."]
    rows = []
    for action in ACTIONS[1:]:
        def series(k):
            return data["diagnostics"][action+"/"+k]
        left, right, mix = series("switch")
        close(mix["se"], math.hypot(left["se"], right["se"])/2)
        for i, law in enumerate(("L", "O", "Both")):
            v = series("switch")[i]
            require(v["n"] == (n if i == 2 else n//2), "stratum")
            close(v["mean"], v["sum"]/v["n"])
            rows.append([action, law, f"{v['sum']:.0f}/{v['n']}", pct(v["mean"]), pct(v["se"]),
                         *(int(series(k)[i]["sum"]) for k in ("near1", "near2")),
                         *(millionths(series(k)[i]["mean"]) for k in ("signed", "absolute", "K"))])
    add(["Edit", "Law", "Switches", "Rate", "SE", "Near 1", "Near 2", "Change", "Absolute", "K"], rows)
    parts += ["## Gains over fixed actions", "Bounded and raw savings compare the primary rule with the "
              "indicated constant. Average the two held-out fold limits before rounding. The minimum across "
              "constants supplies the simultaneous lower limit against the best constant. Individual rows do "
              "not have joint coverage. These displays round to nearest. The supplement rounds limits outward."]
    rows = []
    for width in WINDOWS:
        for action in ACTIONS:
            v = est["selectors"][width]["primary"]["fixed"][action]
            close(v["limit"], sum(v["folds"])/2)
            rows.append([width, action, *(millionths(x) for x in
                         (v["raw"], v["mean"], *v["folds"], v["limit"]))])
    add(["Rows", "Fixed", "Raw", "Bounded", "Lower 1", "Lower 2", "Average lower"], rows)
    parts += ["## Reading the transition tables",
              "In the [three matrices](decision-tables.md#primary-action-transitions) read from rows to columns. "
              "For 512 → 2,048, N → W accounts for 5,104.50 / 18,432 = 27.7% of the weight. Its bounded "
              "contribution of 0.13626 thousandths equals 136.26 millionths. The denominator includes unchanged "
              "decisions. Gains include all offsets. The 2,716 returns among 55,296 displays carry 3,629 of "
              "73,728 quarter units (4.92%). The weighted return count was reported separately from the grouped "
              "scores and requires linked decisions to recount.",
              "Clipping introduced ties on 2,145 displays. At 512, 1,024 and 2,048 rows the rule picked W on "
              "0, 601 and 597 of those displays. A narrower reported count requires W itself to move from "
              "strictly below the raw maximum to sharing the bounded maximum. This happened on 126 displays, "
              "with W selected on 0, 88 and 88 respectively. This count also requires paired records."]
    return "\n\n".join(parts)+"\n"


def main():
    with (HERE/"assignment.csv").open(encoding="utf-8", newline="") as src:
        entries = list(csv.reader(src))
    require(entries[0] == ["twin_law", "menu", "rows", *ACTIONS] and len(entries) == 19, "assignment grid")
    counts = {tuple(r[:3]): list(map(int, r[3:])) for r in entries[1:]}
    require(len(counts) == 18, "duplicate assignment")
    sys.stdout.buffer.write(render(json.loads((HERE/"moments.json").read_bytes()), counts).encode())


if __name__ == "__main__":
    main()
