"""Post hoc paired law × context × arm contrast. No model or network access."""
import argparse
import hashlib
import json
import math
from pathlib import Path

ARMS = ("N", "W", "C3", "G")
LABELS = [f"{law}.{length}.{arm}" for law in "LO" for length in (512, 2048) for arm in ARMS]
COMPONENTS = [f"{x}.{term}" for x in "BSC" for term in ("DL", "DO", "J")]
CELLS = [f"{x}.{law}.{length}" for x in "BSC" for law in "LO" for length in (512, 2048)]
KEYS = CELLS + ["B.OL.512", "B.OL.2048"] + COMPONENTS


def contrasts(losses, labels):
    import numpy as np

    if list(labels) != LABELS:
        raise ValueError("Unexpected law, context or arm order")
    if losses.ndim != 2 or losses.shape[1] != 16 or losses.dtype != np.float64:
        raise ValueError("Expected complete float64 loss rows")
    if not np.isfinite(losses).all():
        raise ValueError("Nonfinite loss")
    n, _, c3, g = losses.reshape(-1, 2, 2, 4).transpose(3, 0, 1, 2)
    cols = {}
    for name, x in (("B", c3 - g), ("S", n - g), ("C", n - c3)):
        for j, law in enumerate("LO"):
            short, long = x[:, j].T
            cols[f"{name}.{law}.512"] = short
            cols[f"{name}.{law}.2048"] = long
            cols[f"{name}.D{law}"] = long - short
        cols[name + ".J"] = cols[name + ".DO"] - cols[name + ".DL"]
    for length in (512, 2048):
        cols[f"B.OL.{length}"] = cols[f"B.O.{length}"] - cols[f"B.L.{length}"]
    check_identities(cols)
    return cols


def check_identities(cols):
    import numpy as np

    for suffix in ("L.512", "L.2048", "O.512", "O.2048", "DL", "DO", "J"):
        np.testing.assert_allclose(cols["B." + suffix], cols["S." + suffix] - cols["C." + suffix],
                                   rtol=1e-10, atol=1e-12)
    np.testing.assert_allclose(cols["B.J"], cols["B.OL.2048"] - cols["B.OL.512"],
                               rtol=1e-10, atol=1e-12)


def analyze(path, seal):
    import numpy as np
    import bootstrap
    from experiments.chronos2_matched import bank, protocol
    from experiments.chronos2_matched.analysis import PRIMARY, SENSITIVITY

    loss, _ = bank.verified(path, protocol.SCOPE, seal)
    plan = json.loads((path / "plan.json").read_bytes())
    cols = contrasts(loss, plan["slots"])
    n = len(loss)
    if n != 18432 or plan["shards"] != [[0, 9216], [9216, n]] or plan["step"] != 32:
        raise ValueError("Unexpected population or partition")
    matrix = np.column_stack([cols[key] for key in KEYS])
    cov = np.cov(matrix[:, -9:], rowvar=False, ddof=1)
    if not math.isclose(cov[2, 2], cov[5, 5] + cov[8, 8] - 2*cov[5, 8],
                        rel_tol=1e-9, abs_tol=1e-16):
        raise ValueError("Interaction variance identity failed")
    stats = {}
    for key in KEYS:
        sd = float(cols[key].std(ddof=1))
        stats[key] = dict(mean=float(cols[key].mean()), sd=sd, se=sd/math.sqrt(n))
    weights = {}
    averaged = {}
    for draws, seed in bootstrap.STREAMS.values():
        point, samples, digest = bootstrap.expand(matrix, draws, seed, chunk=32)
        if digest != {10000: PRIMARY, 100000: SENSITIVITY}[draws]:
            raise ValueError("Unexpected bootstrap weights")
        weights[str(draws)] = digest
        paired = dict(zip(KEYS, samples.T, strict=True))
        check_identities(paired)
        for key, value in zip(KEYS, point, strict=True):
            if not math.isclose(stats[key]["mean"], value, rel_tol=1e-10, abs_tol=1e-12):
                raise ValueError("Point estimate changed")
            stats[key][f"ci{draws}"] = np.quantile(paired[key], [.025, .975], method="linear").tolist()
        mean_gap = (paired["B.OL.512"] + paired["B.OL.2048"]) / 2
        averaged[f"ci{draws}"] = np.quantile(mean_gap, [.025, .975], method="linear").tolist()
        del samples, paired
    averaged["mean"] = (stats["B.OL.512"]["mean"] + stats["B.OL.2048"]["mean"]) / 2
    return dict(n=n, scope=protocol.SCOPE, bank_seal=seal,
                input_sha256=hashlib.sha256(loss.astype("<f8", copy=False).tobytes()).hexdigest(),
                order_sha256=hashlib.sha256(np.arange(n, dtype="<i8").tobytes()).hexdigest(),
                weights=weights, seeds={str(d): s for d, s in bootstrap.STREAMS.values()},
                unit="conditional expected single pinball", status="post hoc, marginal paired 95%",
                stats=stats, cov_order=COMPONENTS, cov_root=cov.tolist(), cov_mean=(cov/n).tolist(),
                length_averaged_B_gap=averaged)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bank", type=Path, required=True)
    parser.add_argument("--digest", required=True, help="SHA-256 retained when the bank was sealed")
    parser.add_argument("--out", type=Path, required=True, help="New JSON file outside the bank")
    args = parser.parse_args()
    out = args.out.resolve()
    if out.is_relative_to(args.bank.resolve()) or out.exists():
        parser.error("Choose a new file outside the bank")
    report = analyze(args.bank, args.digest)
    data = json.dumps(report, indent=2, allow_nan=False) + "\n"
    with out.open("x", encoding="utf-8", newline="\n") as f:
        f.write(data)
    print("B.J", report["stats"]["B.J"])


if __name__ == "__main__":
    main()
