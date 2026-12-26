"""Rebuild inputs from the aggregate records and reported intervals. No network or model calls."""

import hashlib, json, math, re, csv
from statistics import NormalDist
from pathlib import Path

src = Path(__file__).resolve().parent


def weights(alpha):
    """Target and summed companion weights at a common head input."""
    a, b = alpha, 1 - alpha
    return {
        "N": (a, b),
        "W": (a / (1 + b), 2 * b / (1 + b)),
        "C3": (a * (1 + b), b * (1 + b)),
        "G": (a, 2 * b),
    }


def oracle():
    """Continuous residual scales and mean optimum across the nine deciles."""
    normal = NormalDist()
    k = sum(normal.pdf(normal.inv_cdf(i / 10)) for i in range(1, 10)) / 9
    return k, math.sqrt(1 - 2 * 0.4**2)



def decision_data():
    """Unrounded values for both sizes of the map and history figure."""
    import sys
    root = src.parents[1]
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    from experiments.history_choice.limits import WINDOWS, STEPS, infer

    folder = root / 'experiments/history_choice'
    moments = json.loads((folder / 'moments.json').read_bytes())
    est = infer(moments)
    matched = json.loads((folder / 'matched_limits.json').read_bytes())['arms']
    savings, rates = {}, {}
    for law, arms in matched.items():
        native = float(arms['N'])
        savings[law] = [native - float(arms[k]) for k in ('G', 'C3')]
        rates[law] = [100 * value / native for value in savings[law]]
    g, c = [o - l for l, o in zip(savings['L'], savings['O'])]
    windows = []
    for t, step in zip(WINDOWS, STEPS, strict=True):
        rule = est['selectors'][t]['primary']
        history = est['history']['primary'][step]
        windows.append(dict(rows=int(t), change=step, gain=history['mean'] * 1e6,
                            lower=history['limit'] * 1e6, share=rule['fraction'],
                            original=rule['capture_band'],
                            refined=rule['post_hoc_full_capture']['intersection']))
    return dict(n=moments['n'], matched_rates=rates, scale_ratio=c/g,
                switches=int(moments['diagnostics']['G/switch'][2]['sum']),
                ideal_second=est['ideal']['second4'], omega=est['oracle']['omega'],
                windows=windows)


def collect():
    def read(name):
        return (src.parents[1] / name).read_text(encoding="utf-8")

    expected = {
        r["file"]: r["sha256"] for r in csv.DictReader(read("data/inputs.csv").splitlines())
    }

    def data(name):
        s = read("data/" + name + ".json")
        assert hashlib.sha256(s.encode()).hexdigest() == expected[name + ".json"]
        return json.loads(s)

    matched = data("matched")
    docs = read("docs/fresh-results.md")

    def row(prefix, j):
        line = next(l for l in docs.splitlines() if l.startswith("| " + prefix + " |"))
        xs = re.findall(r"[+−-]?[0-9]+\.[0-9]+", line.split("|")[2 + j])
        a = [float(x.replace("−", "-")) for x in xs]
        assert len(a) == 3
        return a

    old, new = {}, {}
    for j, k in enumerate(["L", "O"]):
        m = matched[k]
        for key, v in [
            ("G", m["N"] - m["G"]),
            ("C3", m["N"] - m["C"]),
            ("W", m["key_saving"]),
            ("direct", m["C"] - m["G"]),
        ]:
            old[k + key] = [v, *matched["limits"][k][key]]
        for key, n in [
            ("G", "S = N − G"),
            ("C3", "C = N − C3"),
            ("W", "A = N − W"),
            ("direct", "B = C3 − G"),
        ]:
            new[k + key] = row(n, j)
    old["change"] = [
        old["Odirect"][0] - old["Ldirect"][0],
        *matched["limits"]["change"]["direct"],
    ]
    t = json.loads(read("docs/threeway.json"))

    def ci(a):
        return [a["mean"], *a["ci10000"]]

    new["change"] = ci(t["length_averaged_B_gap"])
    stats = t["stats"]
    c = {
        k: ci(stats[k])
        for k in (
            "B.L.512",
            "B.L.2048",
            "B.O.512",
            "B.O.2048",
            "B.J",
            "S.J",
            "C.J",
            "S.DL",
            "S.DO",
            "C.DL",
            "C.DO",
            "B.DL",
            "B.DO",
        )
    }
    # Use full precision for the means also documented in rounded tabular form.
    for task in ("L", "O"):
        for arm, key in [("S", "G"), ("C", "C3"), ("B", "direct")]:
            mean = sum(stats[f"{arm}.{task}.{length}"]["mean"] for length in (512, 2048)) / 2
            assert abs(mean - new[task + key][0]) < 5.1e-8
            new[task + key][0] = mean
    for arm in "SCB":
        assert abs(c[arm + ".J"][0] - c[arm + ".DO"][0] + c[arm + ".DL"][0]) < 1e-10
    assert abs(c["B.J"][0] - (c["S.J"][0] - c["C.J"][0])) < 1e-10
    pct = {
        k: [round(100 * new[k + v][0] / row("N · unmodified", j)[0], 2) for v in ["G", "C3"]]
        for j, k in enumerate(["L", "O"])
    }
    assert pct == {"L": [2.75, 2.43], "O": [-1.83, -1.77]}
    assert abs((new["OC3"][0] - new["LC3"][0]) / (new["OG"][0] - new["LG"][0]) - 0.9172) < 0.00005
    sensor = data("probes")
    assert all(x["reverse"] > 0 for x in sensor["sensor"])
    assert sum(data("history")["counts"][:2]) == 998
    g = data("germany")
    de = {}
    for pop in ["21", "19"]:
        h = g[pop]
        mu, V = h["mu"], h["V"]
        de[pop] = {}
        for fit in ["raw", "ols", "olsMean", "pin", "pinMean"]:
            for arm in ["G", "C"]:
                i = h["names"].index(fit + "_N")
                j = h["names"].index(fit + "_" + arm)
                s = mu[i] - mu[j]
                se = math.sqrt(V[i][i] + V[j][j] - 2 * V[i][j])
                de[pop][fit + "_" + arm] = [s, s - 5 * se, s + 5 * se]
    assert de["19"]["raw_G"][1] < 0 < de["19"]["raw_G"][2]
    assert all(d["pinMean_G"][1] > 0 for d in de.values())
    german_percent = []
    for arm, want in [("raw", -2.74), ("pinMean", 4.13)]:
        risk = g["21"]["mu"][g["21"]["names"].index(arm + "_N")]
        german_percent.append(100 * de["21"][arm + "_G"][0] / risk)
        assert round(100 * de["21"][arm + "_G"][0] / risk, 2) == want
    # The study reports 4,096 pairs. The other count columns concern forced changes.
    switches = [sum(data("history")["counts"][:2]), 4096]
    r = data("history")["risks"]
    table = []
    for p, arm in [("0.6", 1), ("0.6", 2), ("0.0", 1)]:
        v = [r["I/" + p + "/" + q] for q in ("LL", "OL", "LO", "OO")]
        xs = [(q[0] - q[arm]) * 1000 for q in v]
        table.append(xs + [xs[3] - xs[2] - xs[1] + xs[0]])
    assert [[round(u, 3) for u in row] for row in table] == [
        [4.713, -8.033, -6.805, -4.112, 15.439],
        [3.263, -10.829, -11.073, -5.489, 19.676],
        [7.887, 3.973, 0.990, 12.923, 15.848],
    ]
    return dict(
        history=table,
        switches=switches,
        german_percent=german_percent,
        initial=old,
        repeat=new,
        context=c,
        percent=pct,
        loadings=sensor["prefix"][:2],
        germany=de,
    )
