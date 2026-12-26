"""CPU selectors. Training accepts only the opposite fold's rewards."""
import os
for variable in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

import hashlib
import json
import pickle
import time
from pathlib import Path

import numpy as np
from scipy.special import ndtr
from threadpoolctl import threadpool_limits

from .generate import check, digest

B = .010
METHODS = ("primary", "ridge", "boost", "boost_extra", "extra_trees", "policy")
WIDTH = (512, 1024, 2048)
WEIGHTS = ((1.,), (.5, .5), (.25, .25, .5))
MATCHED = (66, 67, 139)


def risk(h, quantiles):
    """h is the common displayed suffix. Input shape n,3,4,8,9 for quantiles."""
    q = np.ascontiguousarray(quantiles, dtype=float)
    check(q.shape == (len(h), 3, 4, 8, 9) and np.isfinite(q).all(), "quantile shape")
    q.sort(axis=-1)
    y, x, z = np.asarray(h[:, -16:], dtype=float).transpose(2, 0, 1)
    mean = .6*y[:, 8:] + .4*(x[:, 8:] + z[:, :8])
    sd = np.sqrt(.68)
    d = (q - mean[:, None, None, :, None])/sd
    tau = np.arange(1, 10)/10
    score = sd*(np.exp(-.5*d*d)/np.sqrt(2*np.pi) + d*(ndtr(d)-tau))
    return score.reshape(len(h), 3, 4, 72).mean(-1)


def _summary(x, lags):
    a = np.ascontiguousarray(x.swapaxes(-1, -2))
    mu = a.mean(-1)
    v = a-mu[..., None]
    stats = [mu, np.sqrt(np.mean(v*v, axis=-1))]
    stats.extend((v[..., k:]*v[..., :-k]).mean(-1) for k in lags)
    return np.stack(stats, -1).reshape(len(x), -1), v


def features(history):
    """Return one enriched matrix for individual displays of one supported width."""
    x = np.ascontiguousarray(history, dtype=float)
    n, t, c = x.shape
    check(t in WIDTH and c == 3 and np.isfinite(x).all(), "display")
    parts = [x[:, -16:].reshape(n, 48)]
    for k in (32, 128, 512):
        parts.append(_summary(x[:, -k:], ())[0])
    if t >= 1024:
        y, u, v = np.ascontiguousarray(x[:, -1024:-512].transpose(2, 0, 1))
        def error(r):
            return ((y[:, 16:]-r*y[:, 8:-8]-.4*u[:, 8:-8]-.4*v[:, :-16])**2).sum(-1)
        parts.append((error(.6) < error(0.))[:, None])
    if t == 2048:
        parts.append(_summary(x[:, :1024].reshape(n, 8, 128, 3), (8,))[0])
    for start in range(t-512, -1, -512):
        stats, centered = _summary(x[:, start:start+512], (1, 8, 16))
        y, u, v = centered.transpose(1, 0, 2)
        crosses = (y*u, y*v, u*v, y[:, 8:]*u[:, :-8], y[:, 16:]*v[:, :-16])
        parts.extend([stats, np.column_stack([a.mean(-1) for a in crosses])])
    data = np.column_stack(parts)
    check(data.shape == (n, (86, 107, 219)[WIDTH.index(t)]), "feature count")
    return data


def prepare(h):
    """Stream inputs. Each feature uses exactly one history."""
    a = np.empty((len(h), 3, 219))
    for j in range(0, len(h), 32):
        block = h[j:j+32]
        check(np.array_equal(block[:, 0, -1024:], block[:, 1, -1024:]), "twin display")
        check((block[:, :, -512:] == block[:, :1, -512:]).all(), "shared display")
        a[j:j+32] = features(block.reshape(-1, 2048, 3)).reshape(-1, 3, 219)
    return a


def visible(x, t):
    return np.concatenate([x[..., :MATCHED[t]], x[..., 139:139+20*2**t]], axis=-1)


def standardize(x, weight):
    mu = np.average(x, axis=0, weights=weight)
    sd = np.sqrt(np.average((x-mu)**2, axis=0, weights=weight))
    return mu, np.maximum(sd, 1e-8)


def slopes(x, y, w):
    cross = x.T*w
    return np.linalg.solve(cross@x + np.eye(x.shape[1])*(.01*w.sum()), cross@y)


def ridge(x, y, w):
    a = np.average(x, axis=0, weights=w)
    b = np.average(y, axis=0, weights=w)
    beta = slopes(x-a, y-b, w)
    return np.vstack([b-a@beta, beta])


def primary(x, z, test):
    """Common short and middle regressions, plus a matched prefix correction."""
    train = x[:, 0, :66]
    center, scale = standardize(train, None)
    a = (train-center)/scale
    e = (test[..., :66]-center)/scale
    q = x[:, (0, 2), 66]
    target = np.stack([(z[:, 0]+z[:, 1])*.5, z[:, 2]], 1)
    fitted = []
    corrected = []
    state = dict(center=center.tolist(), scale=scale.tolist(), classes=[])
    for j in range(2):
        i, member = np.nonzero(q == j)
        if len(i):
            model = ridge(a[i], target[i, member], np.ones(len(i)))
        else:
            model = np.zeros((67, 3))
            model[0] = target.mean(axis=(0, 1))
        base = e@model[1:] + model[0]
        fitted.append(base)
        ids = q[:, 0] == j
        if ids.any():
            pair = x[ids, :2, 67:139]
            mu, sd = standardize(pair.reshape(-1, 72), None)
            v = (pair-mu)/sd
            beta = slopes(v[:, 0]-v[:, 1], z[ids, 0]-z[ids, 1], np.ones(ids.sum()))
        else:
            mu, sd, beta = np.zeros(72), np.ones(72), np.zeros((72, 3))
        corrected.append(base + ((test[..., 67:139]-mu)/sd)@beta)
        state["classes"].append(dict(rows=len(i), twins=int(ids.sum()), model=model.tolist(),
                                     mu=mu.tolist(), sd=sd.tolist(), beta=beta.tolist()))
    state["gates"] = np.column_stack([
        native(fitted[0][:, 0])[..., :m].argmax(-1) != native(fitted[1][:, 0])[..., :m].argmax(-1)
        for m in (2, 3, 4)]).astype("u1").tolist()
    label = test[..., 66:67] == 1
    return np.stack([(fitted[0]+fitted[1])*.5, np.where(label, *fitted[::-1]),
                     np.where(label, *corrected[::-1])], 1), state


def policy_tree(x, y, w):
    """Best eligible split on a global grid. Each column's bins are fixed once."""
    check(np.all(w > 0) and y.shape == (len(x), 3), "tree weights")
    cuts = []
    bins = np.empty(x.shape[::-1], dtype="u1")
    for j, col in enumerate(x.T):
        order = np.argsort(col, kind="stable")
        pos = np.searchsorted(w[order].cumsum(), np.arange(1, 8)*w.sum()/8)
        grid = np.unique(col[order[pos]])
        cuts.append(grid)
        bins[j] = np.searchsorted(grid, col)
    payoff = np.column_stack([np.zeros(len(w)), y])*w[:, None]
    def split(ids, depth):
        total = payoff[ids].sum(0)
        leaf = dict(values=total.tolist())
        if depth == 4 or w[ids].sum() < 256:
            return leaf
        base = total.max()
        opts = []
        weight = w[ids]
        reward = np.ascontiguousarray(payoff[ids].T)
        for j, grid in enumerate(cuts):
            idx = bins[j, ids].astype(np.intp)
            left = np.bincount(idx, weight, len(grid)+1).cumsum()[:-1]
            ok = (left >= 128) & (weight.sum()-left >= 128)
            if not ok.any():
                continue
            sums = np.array([np.bincount(idx, a, len(grid)+1) for a in reward]).cumsum(1)[:, :-1]
            gains = sums.max(0)+(total[:, None]-sums).max(0)-base
            for k in np.flatnonzero(ok & (gains > 1e-10)):
                opts.append((float(gains[k]), j, float(grid[k])))
        if not opts:
            return leaf
        top = max(g for g, _, _ in opts)
        gain, j, threshold = next(o for o in opts if top-o[0] <= 1e-10)
        keep = x[ids, j] <= threshold
        return dict(column=j, threshold=threshold, gain=gain, left=split(ids[keep], depth+1),
                    right=split(ids[~keep], depth+1))
    return split(np.arange(len(x)), 0)


def traverse(tree, x):
    result = np.empty((len(x), 3))
    def visit(node, ids):
        if "values" in node:
            result[ids] = node["values"][1:]
            return
        left = x[ids, node["column"]] <= node["threshold"]
        visit(node["left"], ids[left])
        visit(node["right"], ids[~left])
    visit(tree, np.arange(len(x)))
    return result


def learner(which):
    from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor
    if which == 4:
        return ExtraTreesRegressor(n_estimators=96, criterion="squared_error", max_depth=14,
            min_samples_split=2, min_samples_leaf=24, min_weight_fraction_leaf=0.,
            max_features=.5, max_leaf_nodes=None, min_impurity_decrease=0., bootstrap=False,
            oob_score=False, n_jobs=1, random_state=2702, verbose=0, warm_start=False,
            ccp_alpha=0., max_samples=None, monotonic_cst=None)
    return HistGradientBoostingRegressor(loss="squared_error", quantile=None, learning_rate=.06,
        max_iter=80, max_leaf_nodes=15, max_depth=None, min_samples_leaf=64,
        l2_regularization=1., max_features=1., max_bins=63, categorical_features=None,
        monotonic_cst=None, interaction_cst=None, warm_start=False, early_stopping=False,
        scoring="loss", validation_fraction=None, n_iter_no_change=10, tol=1e-7,
        verbose=0, random_state=2701)


def examples(x, z, t):
    members = ((0,), (0, 2), (0, 1, 2))[t]
    values = visible(x[:, members], t)
    u = (z[:, 0]+z[:, 1])*.5
    targets = (((u+z[:, 2])*.5)[:, None], np.stack([u, z[:, 2]], 1), z)[t]
    w = np.tile(WEIGHTS[t], len(x))
    check(len(w) == len(x)*(t+1) and w.sum() == len(x), "example weighting")
    return values.reshape(len(w), -1), targets.reshape(len(w), 3)/B, w


def challenger(which, t, x, y, w, test):
    tic = time.process_time()
    if which < 3:
        x = np.ascontiguousarray(x[:, :MATCHED[t]])
        test = np.ascontiguousarray(test[:, :MATCHED[t]])
    state = dict(rows=len(w), weight=float(w.sum()), columns=x.shape[1],
                 x=digest(x), y=digest(y), weights=digest(w))
    size = 0
    predict_seconds = 0.
    if which == 1:
        mu, sd = standardize(x, w)
        model = ridge((x-mu)/sd, y, w)
        state.update(center=mu.tolist(), scale=sd.tolist(), model=model.tolist())
        size = mu.nbytes+sd.nbytes+model.nbytes
        start = time.process_time()
        scores = ((test-mu)/sd)@model[1:] + model[0]
        predict_seconds = time.process_time()-start
    elif which == 5:
        model = policy_tree(x, y, w)
        state["model"] = model
        size = len(json.dumps(model))
        start = time.process_time()
        scores = traverse(model, test)
        predict_seconds = time.process_time()-start
    else:
        scores = np.empty((len(test), 3))
        state["models"] = []
        for edit in ([None] if which == 4 else range(3)):
            model = learner(which)
            model.fit(x, y if edit is None else y[:, edit], sample_weight=w)
            start = time.process_time()
            if edit is None:
                scores[:] = model.predict(test)
            else:
                scores[:, edit] = model.predict(test)
            predict_seconds += time.process_time()-start
            blob = pickle.dumps(model, protocol=5)
            state["models"].append(hashlib.sha256(blob).hexdigest())
            size += len(blob)
            del blob, model
    state.update(bytes=size, cpu=time.process_time()-tic, predict_cpu=predict_seconds)
    return scores.reshape(-1, 3, 3), state

def native(scores):
    return np.concatenate([np.zeros_like(scores[..., :1]), scores], axis=-1)


def fit_fold(x, z, test, seal):
    """No evaluation labels in this interface. Seal all predictions before scoring."""
    check(z.shape == (len(x), 3, 3) and np.all(abs(z) <= B), "bounded training rewards")
    with threadpool_limits(limits=1):
        tic = time.process_time()
        scores, state = primary(x, z, test)
        state["cpu"] = time.process_time()-tic
        seal("primary", native(scores), state)
        for t, width in enumerate(WIDTH):
            a, y, w = examples(x, z, t)
            b = visible(test, t).reshape(len(test)*3, -1)
            for k, method in enumerate(METHODS[1:], 1):
                scores, state = challenger(k, t, a, y, w, b)
                seal(f"{method}-{width}", native(scores), state)


def choices(scores):
    check(scores.shape[-1] == 4 and np.isfinite(scores).all(), "scores")
    actions = np.argmax(scores, axis=-1).astype("u1")
    diff = np.diff(np.sort(scores, axis=-1)[..., -2:], axis=-1)
    return actions, int((diff == 0).sum()), int(((diff > 0) & (diff <= 1e-12)).sum())


def crossfit(values, risks, fold, location):
    """Return actions [root, policy, window, member], with M2, M3, M4 first."""
    n = len(values)
    check(fold.shape == (n,) and set(np.unique(fold)) == {0, 1} and fold.sum()*2 == n, "folds")
    check(risks.shape == (n, 3, 4) and np.isfinite(risks).all(), "risks")
    folder = Path(location)
    folder.mkdir(parents=True, exist_ok=False)
    actions = np.empty((n, 8, 3, 3), dtype="u1")
    gates = np.empty((n, 3), dtype="u1")
    records = {}
    for f in (0, 1):
        held = fold == f
        train = risks[~held]
        z = np.clip(train[..., :1]-train[..., 1:], -B, B)

        def seal(name, predictions, state):
            key = f"{f}-{name}"
            check(key not in records, "duplicate fit")
            np.save(folder/(key+".npy"), predictions)
            act, ties, near = choices(predictions)
            state.update(scores=digest(predictions), decisions=digest(act), test_ids=digest(np.flatnonzero(held)),
                         ties=ties, near=near)
            if name == "primary":
                gates[held] = state["gates"]
                for m in (2, 3, 4):
                    actions[held, m-2] = predictions[..., :m].argmax(-1)
            else:
                method, width = name.split("-")
                actions[held, METHODS.index(method)+2, WIDTH.index(int(width))] = act
            with (folder/(key+".json")).open("x", encoding="utf-8") as file:
                json.dump(state, file, allow_nan=False)
            records[key] = {k: state[k] for k in ("scores", "decisions", "cpu", "ties", "near", "test_ids")}

        fit_fold(values[~held], z, values[held], seal)
    check(len(records) == 32, "fit coverage")
    for j in (1, 2):
        check(((actions[:, j] == actions[:, j-1]) | (actions[:, j] == j+1)).all(), "menu truncation")
    check((actions[:, :, 0] == actions[:, :, 0, :1]).all(), "short invariance")
    check((actions[:, :, 1, 0] == actions[:, :, 1, 1]).all(), "twin invariance")
    np.save(folder/"gates.npy", gates)
    np.save(folder/"actions.npy", actions)
    with (folder/"seal.json").open("x", encoding="utf-8") as file:
        json.dump(dict(actions=digest(actions), gates=digest(gates), records=records), file, allow_nan=False)
    return actions


def fixture(n=1024):
    gen = np.random.Generator(np.random.PCG64(662310))
    x = gen.integers(-180000, 180001, size=(n, 3, 2048, 3), dtype=np.int32).astype(float)/65536
    x[:, 1, -1024:] = x[:, 0, -1024:]
    x[:, 2, -512:] = x[:, 0, -512:]
    q = gen.normal(size=(n, 3, 4, 8, 9)).astype("f4")
    return x, risk(x[:, 0], q), np.arange(n) % 2
