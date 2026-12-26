"""Displayed Gaussian histories. Only explicit commands write synthetic banks."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy.signal import lfilter

STEP = 2.0**-16
DOMAIN = b"history-choice/v1/"
N = 18432


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(x):
    return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()


def rng(seed, *parts):
    encoded = json.dumps(parts, separators=(",", ":"), ensure_ascii=True).encode()
    h = hashlib.sha256(DOMAIN + seed + encoded).digest()
    return np.random.Generator(np.random.PCG64DXSM(int.from_bytes(h, "big")))


def allocation(seed, n=N):
    """Shuffle the side assignment first. Fold and device are balanced within side."""
    check(n > 0 and n % 8 == 0, "allocation balance")
    result = np.empty((n, 3), dtype="u1")
    for side, ids in enumerate(np.split(rng(seed, "assignment").permutation(n), 2)):
        for fold, rows in enumerate(np.split(rng(seed, "fold", side).permutation(ids), 2)):
            for device, group in enumerate(np.split(rng(seed, "device", side, fold).permutation(rows), 2)):
                result[group] = side, fold, device
    return result


def display(x, gen):
    ans = np.floor(x / STEP + gen.random(x.shape)) * STEP
    check(np.isfinite(ans).all() and (abs(ans) < 128).all(), "display range")
    return ans


def whiten(x, r):
    """Joint density includes the first two boundary targets and all X and Z."""
    y, u, v = x.T
    out = x.copy()
    out[0, 0] = math.sqrt(1 - r*r) * y[0]
    out[1, 0] = (y[1] - r*y[0] - .4*u[0]) / math.sqrt(.84)
    out[2:, 0] = (y[2:] - r*y[1:-1] - .4*(u[1:-1] + v[:-2])) / math.sqrt(.68)
    return out


def latent(suffix, r, gen):
    """Rejection from the product of triangular kernels over the complete display."""
    residual = whiten(suffix, r)
    envelope = STEP * np.abs(residual * whiten_bound(len(suffix), r)).sum()
    for attempt in range(1000):
        shift = gen.random(suffix.shape) - gen.random(suffix.shape)
        change = STEP * whiten(shift, r)
        exponent = -np.sum(change * (residual + .5 * change))
        check(exponent <= envelope, "posterior envelope")
        if math.log1p(-gen.random()) <= exponent - envelope:
            return suffix + STEP * shift, attempt
    raise RuntimeError("posterior rejection limit reached")


def whiten_bound(n, r):
    bound = np.ones((n, 3))
    bound[:, 0] = (1.8 + r) / math.sqrt(.68)
    bound[0, 0] = math.sqrt(1 - r*r)
    bound[1, 0] = (1.4 + r) / math.sqrt(.84)
    return bound


def backward(next_y, edge_z, r, normals):
    """Walk one phase in reverse, returning rows in chronological order."""
    e, a, b = normals.T
    y, _ = lfilter([1.], [1., -r], e, zi=[r*next_y])
    u = .4*(np.r_[next_y, y[:-1]] - r*y)
    x = u + math.sqrt(.84)*a
    z = u - .16/math.sqrt(.84)*a + math.sqrt(.68/.84)*b
    return np.column_stack((y, x, np.r_[edge_z, z[:-1]]))[::-1]


def phase(seed, root, k, side):
    # Every posterior, backward simulation and dither has a unique stream.
    def stream(branch, component):
        return rng(seed, root, k, branch, component)

    p = display(stream("parents", "latent").standard_normal(3), stream("parents", "grid"))
    gen = stream("recent", "terminal")
    low2 = max(abs(p[0])-STEP, 0.)**2
    for _ in range(1000):
        y = p[0] + STEP*(gen.random()-gen.random())
        if math.log1p(-gen.random()) <= -.32*(y*y-low2):
            break
    else:
        raise RuntimeError("terminal rejection limit reached")
    tail = backward(y, p[2], .6, stream("recent", "path").standard_normal((63, 3)))
    last_z = stream("recent", "last").standard_normal()
    recent = display(np.vstack([tail, [y, p[1], last_z]]), stream("recent", "grid"))
    recent[-1, :2], recent[-2, 2] = p[:2], p[2]
    tokens = []
    rejects = []

    def extend(fixed, law, tag):
        r = .6*law
        post, count = latent(fixed, r, stream(tag, "posterior"))
        tokens.append(hashlib.sha256(post.tobytes()).digest())
        rejects.append(count)
        z = (.4/.84)*(post[1, 0]-r*post[0, 0]-.4*post[0, 1])
        z += math.sqrt(.68/.84)*stream(tag, "seam").standard_normal()
        u = backward(post[0, 0], z, r, stream(tag, "path").standard_normal(fixed.shape))
        return np.vstack([display(u, stream(tag, "grid")), fixed])

    a = extend(recent, side, "assigned")
    h1 = extend(a, side, "prefix1")
    h2 = extend(a, side, "prefix2")
    other = extend(recent, 1-side, "opposite")
    h3 = extend(other, 1-side, "prefix3")
    return np.stack((h1, h2, h3)), tokens, rejects


def generate(seed, root, side):
    check(type(seed) is bytes and len(seed) == 32 and side in (0, 1), "stream inputs")
    values, traces, counts = zip(*(phase(seed, int(root), k, int(side)) for k in range(8)))
    histories = np.stack(values, axis=2).reshape(3, 2048, 3).astype("<f4")
    return histories, hashlib.sha256(b"".join(sum(traces, []))).hexdigest(), sum(map(sum, counts))


def validate(x):
    check(x.shape == (3, 2048, 3) and x.dtype.str == "<f4", "history layout")
    check(np.isfinite(x).all() and (abs(x) < 128).all() and (x/STEP == np.rint(x/STEP)).all(), "grid")
    check(np.array_equal(x[0, -1024:], x[1, -1024:]), "twin mismatch")
    check((x[:, -512:] == x[0, -512:]).all(), "common suffix mismatch")


def build(seed, folder, count=N, replay=False):
    """A new run is distributional. Replay requires the original simulation seed."""
    folder = Path(folder)
    alloc = allocation(seed, count)
    if replay:
        check(np.array_equal(alloc, np.load(folder/"allocation.npy")), "assignment changed")
        bank = np.load(folder/"histories.npy", mmap_mode="r")
        check(bank.shape == (count, 3, 2048, 3), "bank shape")
    else:
        folder.mkdir(parents=True, exist_ok=False)
        np.save(folder/"allocation.npy", alloc)
        bank = np.lib.format.open_memmap(folder/"histories.npy", mode="w+", dtype="<f4",
                                        shape=(count, 3, 2048, 3))
    with (folder/"roots.jsonl").open("r" if replay else "x", encoding="ascii", newline="\n") as f:
        for i, (side, fold, device) in enumerate(alloc):
            x, trace, rejects = generate(seed, i, side)
            validate(x)
            row = [i, int(side), int(fold), int(device), *map(digest, x), digest(x[0,-512:]), trace, rejects]
            if replay:
                check(json.loads(f.readline()) == row and np.array_equal(x, bank[i]), f"root {i}")
            else:
                bank[i] = x
                f.write(json.dumps(row, separators=(",", ":")) + "\n")
            if i % 512 == 511:
                print(i+1, "roots", flush=True)
                if not replay:
                    bank.flush()
                    f.flush()
        if replay:
            check(not f.read(), "trailing entries")
        else:
            bank.flush()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--seed-file", required=True, type=Path, help="32 independent simulation bytes")
    cli.add_argument("--replay", action="store_true")
    args = cli.parse_args()
    build(args.seed_file.read_bytes(), args.folder, replay=args.replay)
