"""Reduce paired decision records. Statistical units are roots throughout."""
import math
import numpy as np
from .limits import ACTIONS, B, METHODS, STEPS, UNITS, WINDOWS, SCALES, close, require


def same(x, y):
    require(np.max(np.abs(x-y)) < 2e-14, "paired identity")


def pick(matrix, action):
    return np.take_along_axis(matrix, action[..., None], -1)[..., 0]


def average(member):
    return (member[:, 0]+member[:, 1])*.25 + member[:, 2]*.5


def paired(values, first, last):
    return average(pick(values, last)-pick(values, first))


def panel(v, choices, gates):
    u = (v[:, 0]+v[:, 1])*.5
    g = average(v)
    out = {}
    saved = {}
    for idx, m in enumerate((2, 3, 4)):
        s, h, e = choices[:, idx].transpose(1, 0, 2)
        q, p, full = [average(pick(v, a)) for a in (s, h, e)]
        same(p, .5*(pick(u, h[:, 0])+pick(v[:, 2], h[:, 2])))
        same(q, pick(g, s[:, 0]))
        t = paired(v, s, h)
        a = paired(v, h, e)
        direct = paired(v, s, e)
        same(direct, t+a)
        same(direct, full-q)
        same(t, p-q)
        win = v[..., :m].max(-1)
        regret = win-pick(v, s)
        oracle = average(win)
        k = .5*(win[:, 0]+win[:, 1])-u[:, :m].max(-1)
        twin = e[:, :2]
        swap = (pick(v[:, :2], twin)-pick(v[:, :2], twin[:, ::-1])).mean(1)
        stats = dict(Q=q, P=p, Dpay=full, T=t, A=a, Direct=direct, O=oracle,
                     L=gates[:, idx]*(p-g[:, :m].max(-1)), K=k, U=average(regret),
                     C=average(win-pick(v, h)), Y=average(regret)-k, S=swap)
        if m == 2:
            x, y = v[:, 0, 1], v[:, 1, 1]
            stable = np.where(x*y<0, .5*np.minimum(abs(x), abs(y)), 0.)
            same(k, stable)
            stats["K"] = stable
        out.update({name+str(m):value for name, value in stats.items()})
        if m > 2:
            out[f"B{m}F"] = p-out["P"+str(m-1)]
            out[f"B{m}R"] = q-out["Q"+str(m-1)]
            out[f"I{m}"] = t-out["T"+str(m-1)]
            same(out[f"I{m}"], out[f"B{m}F"]-out[f"B{m}R"])
        saved[m] = stats
    out["KRD"] = out["O4"]-g.max(-1)
    for j, action in enumerate(ACTIONS):
        out["fixed/"+action] = g[:, j]
        out["H/"+action] = average(win-v[..., j])
    for idx, method in enumerate(METHODS):
        actions = choices[:, idx+2]
        for j, t in enumerate(WINDOWS):
            key = method+"/"+t
            selected = pick(v, actions[:, j])
            out[key] = average(selected)
            out["M/"+key] = average(win-selected)
            same(out["M/"+key], out["O4"]-out[key])
            for a, action in enumerate(ACTIONS):
                out[key+"/"+action] = average(selected-v[..., a])
                same(out[key+"/"+action], out[key]-g[:, a])
            if idx:
                out["gap/"+key] = average(pick(v, choices[:, 2, j])-selected)
                same(out["gap/"+key], out["M/"+key]-out["M/primary/"+t])
        for step, i, j, name in zip(STEPS, (0, 1, 0), (1, 2, 2), ("T4", "A4", "Direct4")):
            gain = paired(v, actions[:, i], actions[:, j])
            if idx:
                out[method+"/"+step] = gain
                same(gain, out[name]+out[f"gap/{method}/{WINDOWS[i]}"]-out[f"gap/{method}/{WINDOWS[j]}"])
            else:
                same(gain, out[name])
            for action in ACTIONS:
                same(gain, out[f"{method}/{WINDOWS[j]}/{action}"]-out[f"{method}/{WINDOWS[i]}/{action}"])
    return out


def scale(key):
    if key in SCALES:
        return SCALES[key]
    if key == "K2":
        return B/2
    if key == "KRD" or key.startswith(("K", "O", "fixed/")):
        return B
    if "/" in key:
        if key.split("/")[-1] in ACTIONS:
            return UNITS[key.split("/")[-1]]
        if key.count("/") == 1 and key.split("/")[-1] in WINDOWS:
            return B
    return 4*B if key == "I3" else 2*B


def summary(choices, z, d, gates, side, bounded, raw):
    n = len(choices)
    weights = np.broadcast_to([.25, .25, .5], (n, 3))
    scores = {}
    for key, x in bounded.items():
        unit = scale(key)
        a = x/unit
        require(np.max(abs(a)) <= 1+2e-14, "range "+key)
        scores[key] = [n, math.fsum(a), math.fsum(a*a), unit, math.fsum(raw[key])]
    products = {}
    raw_products = {}
    for method in METHODS:
        keys = ("T4", "A4", "Direct4") if method == "primary" else [method+"/"+s for s in STEPS]
        for panel_data, denom, store in ((bounded, 2*B, products), (raw, 1., raw_products)):
            x, y, net = [panel_data[k]/denom for k in keys]
            same(x+y, net)
            close(np.mean(net**2), np.mean(x*x)+np.mean(y*y)+2*np.mean(x*y))
            close(np.var(net), np.var(x)+np.var(y)+2*np.mean((x-x.mean())*(y-y.mean())))
            store[method] = math.fsum(x*y)
    usage = {}
    transitions = {}
    for k, method in enumerate(("binary", "three", *METHODS)):
        seq = choices[:, k]
        usage[method] = []
        for j in range(3):
            mass = np.bincount(seq[:, j].ravel(), weights.ravel(), minlength=4)
            usage[method].append(dict(mass=mass.tolist(), count=np.bincount(seq[:, j].ravel(), minlength=4).tolist(),
                                      match=float(weights[seq[:, j] == choices[:, 2, j]].sum())))
        if k > 2:
            continue
        transitions[method] = {}
        for step, i, j in zip(STEPS, (0, 1, 0), (1, 2, 2)):
            s, e = seq[:, i], seq[:, j]
            delta = pick(z, e)-pick(z, s)
            gap = pick(d, e)-pick(d, s)
            cell = (4*s+e).ravel()
            def matrix(w):
                return np.bincount(cell, w.ravel() if w is not None else None, minlength=16).reshape(4, 4)
            mass = matrix(weights)
            same(mass.sum(1), np.array(usage[method][i]["mass"]))
            same(mass.sum(0), np.array(usage[method][j]["mass"]))
            record = dict(count=matrix(None).tolist(), mass=mass.tolist(),
                          return_count=int(((seq[:, 0] == seq[:, 2]) & (seq[:, 0] != seq[:, 1])).sum()))
            for a, changes in (("clipped", delta), ("raw", gap)):
                contrib = matrix(weights*changes)
                close(contrib.sum()/n, average(changes).mean())
                require(not np.any(contrib.diagonal()), "diagonal")
                record[a] = contrib.tolist()
                record[a+"_switches"] = [int(((s != e) & (np.sign(changes) == x)).sum()) for x in (-1, 0, 1)]
            transitions[method][step] = record
    by_side = {}
    for j in (0, 1):
        ids = side == j
        by_side[str(j)] = {k:[math.fsum(bounded[k][ids]), math.fsum(raw[k][ids])] for k in bounded}
    return dict(side=np.bincount(side, minlength=2).tolist(), gates=gates.sum(0).tolist(), scores=scores,
                products=products, raw_products=raw_products, usage=usage, transitions=transitions,
                by_side=by_side)


def twins(d, z, side, changed):
    diagnostics = {"native_changed":changed.astype(float)}
    for j, edit in enumerate(ACTIONS[1:], 1):
        x, y = d[:, :2, j].T
        a, b = z[:, :2, j].T
        diagnostics[edit+"/K"] = np.where(a*b<0, .5*np.minimum(abs(a), abs(b)), 0.)
        for k, v in dict(switch=x*y<0, tie1=x==0, tie2=y==0, near1=abs(x)<.001,
                         near2=abs(y)<.001, from_positive=(x>0)&(y<0), from_negative=(x<0)&(y>0),
                         signed=y-x, absolute=abs(y-x), original=x, redraw=y).items():
            diagnostics[edit+"/"+k] = v.astype(float)
    for name in ("C3", "W"):
        diagnostics["G-"+name] = diagnostics["G/K"]-diagnostics[name+"/K"]
    result = {}
    for key, v in diagnostics.items():
        rows = [v[side == j] for j in (0, 1)]
        def summarize(x, se):
            return dict(n=len(x), sum=math.fsum(x), square=math.fsum(x*x), mean=float(x.mean()), se=float(se),
                        marginal95=[float(x.mean()+t*1.96*se) for t in (-1, 1)])
        errors = [x.std(ddof=1)/np.sqrt(len(x)) for x in rows]
        result[key] = [summarize(x, se) for x, se in zip(rows+[v], errors+[math.hypot(*errors)/2])]
    return result


def aggregate(risk, choices, gates, fold, side, native_changed):
    n = len(risk)
    require(risk.shape == (n, 3, 4) and np.isfinite(risk).all() and (risk >= 0).all(), "risk")
    require(choices.shape == (n, 8, 3, 3) and np.issubdtype(choices.dtype, np.integer)
            and choices.min() >= 0 and choices.max() < 4, "decisions")
    require(gates.shape == (n, 3) and np.isin(gates, (0, 1)).all(), "gates")
    require((choices[:, :, 0] == choices[:, :, 0, :1]).all() and
            (choices[:, :, 1, 0] == choices[:, :, 1, 1]).all(), "visibility")
    require(choices[:, 0].max() < 2 and all(((choices[:, j] == choices[:, j-1]) |
            (choices[:, j] == j+1)).all() for j in (1, 2)), "menu")
    d = risk[..., :1]-risk
    z = np.clip(d, -B, B)
    bounded, raw = [panel(v, choices, gates) for v in (z, d)]
    for j in (0, 1, 2):
        same(raw[("Q4", "P4", "Dpay4")[j]], average(risk[..., 0]-pick(risk, choices[:, 2, j])))
    result = []
    for j in (0, 1):
        ids = fold == j
        require(all(((side == s)&ids).sum() == n//4 for s in (0, 1)), "balance")
        result.append(summary(choices[ids], z[ids], d[ids], gates[ids], side[ids],
                              *({k:a[ids] for k, a in p.items()} for p in (bounded, raw))))
    def ties(v):
        return (v == v.max(-1, keepdims=True)).sum(-1)>1
    induced = ties(z) & ~ties(d)
    return dict(n=n, folds=result, native_sum=math.fsum(average(risk[..., 0])),
                diagnostics=twins(d, z, side, native_changed),
                saturation=(abs(d)>B).sum((0, 1)).tolist(),
                ties=[int(ties(v).sum()) for v in (d, z)], new_ties=int(induced.sum()),
                w_tied=[int((induced & (choices[:, 2, j] == 3)).sum()) for j in range(3)])
