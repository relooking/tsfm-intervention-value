"""Lossless display transport, issue layout and content checks. No cloud dependencies."""
import json
from pathlib import Path
import numpy as np
from ..chronos2_matched import protocol as p

ARMS = ("N", "G", "C3", "W")
LAYOUT = ("H1", "H2", "H3")
CHUNK = 384
PER_DEVICE = 9216
IN_BYTES = 4608*3*3
OUTPUT = (3, 4, 3, 21, 32)
SIZE = int(np.prod(OUTPUT))*4
ORDER = (16, 8, 4, 2, 1)


def pack(x):
    p.require(x.shape[1:] == (3, 2048, 3) and x.dtype.str == "<f4", "history layout")
    p.require(np.array_equal(x[:, 0, -1024:], x[:, 1, -1024:]), "twin mismatch")
    p.require(np.array_equal(x[:, 0, -512:], x[:, 2, -512:]), "third display")
    a = np.concatenate((x[:, 0], x[:, 1, :1024], x[:, 2, :1536]), axis=1)*65536
    p.require(np.isfinite(a).all() and (abs(a)<2**23).all() and (a == np.rint(a)).all(), "ticks")
    return (a.astype("<i4")+2**23).view("u1").reshape(-1, 4)[:, :3].tobytes()


def unpack(blob):
    p.require(len(blob) > 0 and len(blob)%IN_BYTES == 0, "wire size")
    u = np.zeros((len(blob)//3, 4), dtype="u1")
    u[:, :3] = np.frombuffer(blob, "u1").reshape(-1, 3)
    v = (u.view("<i4").reshape(-1, 4608, 3)-2**23).astype("<f4")/65536.
    return np.stack((v[:, :2048], np.concatenate((v[:, 2048:3072], v[:, 1024:2048]), 1),
                     np.concatenate((v[:, 3072:], v[:, 1536:2048]), 1)), 1)


def group(alloc, rank):
    # Fixed disjoint ranges within the rank avoid mixing training and evaluation batches.
    return np.concatenate([np.flatnonzero((alloc[:, 2] == rank) & (alloc[:, 1] == f)) for f in (0, 1)])


def name(rank, block):
    return f"{rank}-{block:02d}"


def prepare(folder, destination):
    alloc = np.load(folder/"allocation.npy", allow_pickle=False)
    h = np.load(folder/"histories.npy", mmap_mode="r")
    p.require(alloc.shape == (18432, 3) and h.shape == (18432, 3, 2048, 3), "bank")
    p.require(all(np.all(alloc == [s, f, r], 1).sum() == 2304
                  for s in (0, 1) for f in (0, 1) for r in (0, 1)), "balance")
    destination.mkdir(parents=True, exist_ok=False)
    hashes = {}
    for rank in (0, 1):
        for j, ids in enumerate(np.split(group(alloc, rank), PER_DEVICE//CHUNK)):
            x = h[ids]
            b = pack(x)
            p.require(unpack(b).tobytes() == x.tobytes() and len(set(alloc[ids, 1])) == 1, "input round trip")
            key = name(rank, j)
            p.atomic(destination/(key+".bin"), b)
            hashes[key] = p.digest(b)
    manifest = dict(inputs=hashes, histories=LAYOUT, actions=ARMS, output=OUTPUT)
    p.atomic(destination/"layout.json", p.encode(manifest))


def layout(folder):
    old = json.loads((folder/"layout.json").read_bytes())
    p.require(old["actions"] == list(ARMS) and old["histories"] == list(LAYOUT) and
              old["output"] == list(OUTPUT) and set(old["inputs"]) ==
              {name(r, i) for r in range(2) for i in range(PER_DEVICE//CHUNK)}, "layout")
    return old["inputs"]


def read_block(path, key, inputs):
    blob = (path/(key+".bin")).read_bytes()
    p.require(p.digest(blob) == inputs[key] and len(blob) == CHUNK*IN_BYTES, "input binding")
    return unpack(blob)


def validate(data, meta, key, pin, batch):
    p.require(meta["key"] == key and meta["input"] == pin and meta["sha256"] == p.digest(data)
              and len(data) == CHUNK*SIZE and meta["calls"] == 12*CHUNK//batch, "chunk binding")
    out = np.frombuffer(data, "<f4").reshape((CHUNK, *OUTPUT))
    p.require(np.isfinite(out).all(), "invalid forecasts")
    return out


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bank", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    prepare(args.bank, args.destination)
