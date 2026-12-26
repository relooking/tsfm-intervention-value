"""Artificial decisions for checking the statistical code. No fitting or forecasting."""
import argparse
import json
from pathlib import Path

import numpy as np

from . import limits, moments


def example():
    # A fictitious payoff matrix. Visibility first reveals the better of G and C3,
    # then whether W beats it. The ordinal is used only to enumerate these cases.
    i = np.arange(18432)
    fold = i % 2
    side = (i // 2) % 2
    state = i // 4
    first = np.where(state % 2, 1, 2)
    last = np.where((state // 2) % 2, 3, first)
    payoff = np.zeros((len(i), 3, 4))
    payoff[:, :, 1] = np.where(first == 1, .004, -.003)[:, None]
    payoff[:, :, 2] = np.where(first == 2, .004, -.003)[:, None]
    payoff[:, :, 3] = np.where(last == 3, .015, -.015)[:, None]
    choices = np.zeros((len(i), 8, 3, 3), dtype="u1")
    choices[:, 0, 1:] = (first == 1)[:, None, None]
    choices[:, 1:, 1:] = first[:, None, None, None]
    choices[:, 2:, 2] = last[:, None, None]
    # One alternative loses at the middle window but recovers at full visibility.
    choices[:, 3, 1] = (3-first)[:, None]
    # Another one never changes action.
    choices[:, 4] = 0
    gates = np.ones((len(i), 3), dtype=bool)
    stats = moments.aggregate(.3-payoff, choices, gates, fold, side, np.zeros(len(i), bool))
    stats["scope"] = "Artificial arithmetic example only. No scientific observations."
    return stats


def check(stats):
    result = limits.infer(stats)
    limits.require(set(map(int, result["statements"])) == set(range(1, 24)), "statements")
    limits.require(len(result["oracle"]["H"]) == 4, "constant regret")
    limits.require(not result["robustness"]["stepwise"] and not result["robustness"]["net"], "strict test")
    for key in limits.METHODS:
        row = result["history"][key]
        for metric in ("raw", "mean"):
            limits.close(row["net"][metric], row["first"][metric]+row["second"][metric])
        limits.require(all(len(row[s]["folds"]) == 2 for s in limits.STEPS), "history tails")
    limits.require(result["history"]["ridge"]["first"]["mean"] < 0, "adverse step")
    limits.close(result["history"]["boost"]["net"]["mean"], 0.)
    for window in limits.WINDOWS:
        primary = result["selectors"][window]["primary"]
        limits.require(len(primary["group24"]["limits"]) == 2, "selector regret")
        for method in limits.METHODS:
            item = result["selectors"][window][method]
            limits.require(set(item["fixed"]) == set(limits.ACTIONS), "menu")
            limits.close(item["theta"]+item["regret"], result["oracle"]["omega"])
            limits.close(item["raw_gain"]+item["raw_regret"], result["oracle"]["raw_omega"])
            if method != "primary":
                pair = result["benchmark"][window]["paired"][method]
                limits.close(pair["mean"], primary["theta"]-item["theta"])
                limits.require(pair["limit"][0] <= pair["mean"] <= pair["limit"][1], "gap interval")
    limits.close(result["selectors"]["2048"]["primary"]["fraction"], 1.)
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path, help="new file for artificial grouped moments")
    args = cli.parse_args()
    data = example()
    check(data)
    with args.destination.open("x", encoding="utf-8") as file:
        json.dump(data, file, allow_nan=False)
    print(data["scope"])
