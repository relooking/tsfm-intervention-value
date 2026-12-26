"""Descriptive risk comparisons on 18,432 pairs. No resampling or model calls."""
import json
import math
from pathlib import Path

from intervention.theory import oracle

DOCS = Path(__file__).resolve().parent / "docs"


def eta(risk, target_only, full):
    """Position on the continuous oracle scale, expressed as a fraction."""
    if not (math.isfinite(risk) and 0 <= full < target_only < math.inf):
        raise ValueError("Expected finite risk and a positive oracle gain")
    return (target_only - risk) / (target_only - full)


def mixture(short, long, w):
    if not (0 <= w <= 1 and math.isfinite(short) and math.isfinite(long)):
        raise ValueError("Expected finite contrasts and a long-context share in [0, 1]")
    return (1 - w) * short + w * long


def break_even(short, long):
    if short == long:
        raise ValueError("No unique crossing")
    w = -short / (long - short)
    mixture(short, long, w)  # Reject extrapolation beyond the two endpoints.
    return w


def context(report):
    """Long minus short within each task, then recurrence minus no recurrence."""
    stats = report["stats"]
    effects = {}
    def change(key, law):
        return stats[f"{key}.{law}.2048"]["mean"] - stats[f"{key}.{law}.512"]["mean"]

    for key in "SCB":
        effects[key] = change(key, "O") - change(key, "L")

    order, cov = report["cov_order"], report["cov_mean"]
    s, c, b = (order.index(k + ".J") for k in "SCB")
    variance = cov[s][s] + cov[c][c] - 2 * cov[s][c]
    if not (math.isclose(effects["S"] - effects["C"], effects["B"], abs_tol=1e-14)
            and math.isclose(variance, cov[b][b], abs_tol=1e-18) and variance >= 0
            and math.isclose(math.sqrt(variance), stats['B.J']['se'], abs_tol=1e-14)):
        raise ValueError("Inconsistent paired means or covariance")
    return effects, math.sqrt(variance)


def comparison(report):
    # The table supplies the levels at seven decimals. S retains the paired precision.
    lines = (DOCS / "fresh-results.md").read_text(encoding="utf-8").splitlines()

    def risks(label):
        row, = (line for line in lines if line.startswith("| " + label + " |"))
        return [float(cell.split()[0]) for cell in row.split("|")[2:4]]

    n, g = risks("N · unmodified"), risks("G · companions")
    own, full = oracle()
    for i, law in enumerate("LO"):
        saving = sum(report["stats"][f"S.{law}.{t}"]["mean"] for t in (512, 2048)) / 2
        if n[i] <= 0 or abs(n[i] - g[i] - saving) > 1e-7 + 1e-15:
            raise ValueError("Paired saving disagrees with rounded risk levels")
        yield (law, 100 * eta(n[i], own, full), 100 * eta(g[i], own, full),
               100 * saving / (own - full), 100 * saving / n[i])


def main():
    report = json.loads((DOCS / "threeway.json").read_bytes())
    own, full = oracle()
    print(f"Continuous single pinball: R0*={own:.8f} R1*={full:.8f} Vpred={own-full:.8f}")
    print("Task   eta(N)   eta(G)   Change (pp)   Saving vs N")
    for law, native, amplified, pp, pct in comparison(report):
        print(f"{law:4} {native:7.2f}% {amplified:7.2f}% {pp:+12.2f} {pct:+12.2f}%")
    effects, se = context(report)
    for k, value in effects.items():
        print(f"J_{k} = {value:+.8f}")
    print(f"Paired SE(J_B) = {se:.8f}")
    short, long = (report["stats"][f"B.O.{t}"]["mean"] for t in (512, 2048))
    w = break_even(short, long)
    print(f"Exploratory recurrent B(0.5) = {mixture(short, long, .5):+.8f}")
    print(f"Break-even long-context share = {w:.5f} ({w:.1%})")


if __name__ == "__main__":
    main()
