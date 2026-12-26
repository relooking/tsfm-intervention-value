"""CPU analysis only. Keep the requested output directory private."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import sys
import time

from . import selector as sc
import numpy as np
from . import limits, moments, wire
from ..chronos2_matched import protocol as p


def check_bank(bank):
    alloc = np.load(bank/"allocation.npy", allow_pickle=False)
    h = np.load(bank/"histories.npy", mmap_mode="r")
    p.require(alloc.shape == (18432, 3) and h.shape == (18432, 3, 2048, 3), "bank")
    p.require(all(np.all(alloc == [s, f, r], 1).sum() == 2304
                  for s in (0, 1) for f in (0, 1) for r in (0, 1)), "balance")
    with (bank/"roots.jsonl").open(encoding="ascii") as f:
        for i, a in enumerate(alloc):
            row = json.loads(f.readline())
            expected = [i, *map(int, a), *map(sc.digest, h[i]), sc.digest(h[i, 0, -512:])]
            p.require(row[:8] == expected, "bank binding")
        p.require(not f.read(), "duplicate")
    return alloc, h


def rescore(bank, output, location):
    alloc, h = check_bank(bank)
    location.mkdir(parents=True, exist_ok=False)
    report = json.loads((output/"qualified.json").read_bytes())
    final = json.loads((output/"finished.json").read_bytes())
    batch = report["batch"]
    p.require(report["model"] == p.HASHES and batch in wire.ORDER and
              final["calls"] == [110592//batch]*2 and final["logical"] == 221184, "forward binding")
    risks = np.empty((18432, 3, 4))
    changed = np.zeros(18432, bool)
    seen = np.zeros(18432, bool)
    hashes = {}
    inputs = {}
    for rank in (0, 1):
        for j, ids in enumerate(np.split(wire.group(alloc, rank), 24)):
            key = wire.name(rank, j)
            data = (output/(key+".f32")).read_bytes()
            meta = json.loads((output/(key+".json")).read_bytes())
            inputs[key] = p.digest(wire.pack(h[ids]))
            full = wire.validate(data, meta, key, inputs[key], batch)
            hashes[key] = meta["sha256"]
            q = full[..., 0, 2:19:2, :8].swapaxes(-2, -1)
            changed[ids] = (np.sort(q[:, 0, 0]) != np.sort(q[:, 1, 0])).any((1, 2))
            risks[ids] = sc.risk(h[ids, 0, -512:], q)
            p.require(not seen[ids].any(), "duplicate root")
            seen[ids] = True
    manifest = dict(inputs=inputs, histories=wire.LAYOUT, actions=wire.ARMS, output=wire.OUTPUT)
    p.require(p.digest(p.encode(manifest)) == final["layout"] and seen.all(), "incomplete bank")
    p.require({f.stem for f in output.glob("*-*.f32")} == set(hashes), "extra records")
    np.save(location/"risks.npy", risks)
    np.save(location/"changed.npy", changed)
    p.atomic(location/"scored.json", p.encode(dict(outputs=hashes, source=final["layout"],
             risks=sc.digest(risks), changed=sc.digest(changed), manifests=p.filehash(bank/"roots.jsonl"))))


def fit(h, risks, fold, location):
    import psutil
    start, cpu = time.perf_counter(), time.process_time()
    values = sc.prepare(h)
    np.save(location/"features.npy", values)
    prepared = time.perf_counter()
    actions = sc.crossfit(values, risks, fold, location/"fits")
    timing = dict(features_s=prepared-start, fit_s=time.perf_counter()-prepared, cpu_s=time.process_time()-cpu,
                  features=sc.digest(values), decisions=sc.digest(actions), risks=sc.digest(risks),
                  folds=sc.digest(fold), environment=[platform.platform(), sys.version])
    mem = psutil.Process().memory_info()
    timing["process_bytes"] = getattr(mem, "peak_wset", mem.rss)
    p.atomic(location/"fit.json", p.encode(timing))
    return timing


def analyze(folder, risks, changed, fold, side):
    fitted = folder/"fits"
    actions = np.load(fitted/"actions.npy")
    gates = np.load(fitted/"gates.npy")
    seal = json.loads((fitted/"seal.json").read_bytes())
    fitlog = json.loads((folder/"fit.json").read_bytes())
    p.require(sc.digest(actions) == seal["actions"] == fitlog["decisions"] and sc.digest(gates) == seal["gates"]
              and sc.digest(risks) == fitlog["risks"] and sc.digest(fold) == fitlog["folds"], "fit seal")
    for key, record in seal["records"].items():
        values = np.load(fitted/(key+".npy"))
        held = fold == int(key[0])
        p.require(sc.digest(values) == record["scores"] and sc.digest(np.flatnonzero(held)) == record["test_ids"],
                  "prediction binding")
        method = key[2:].split("-")
        if method[0] == "primary":
            for m in (2, 3, 4):
                p.require(np.array_equal(actions[held, m-2], values[..., :m].argmax(-1)), "primary choices")
            p.require(np.array_equal(gates[held], json.loads((fitted/(key+".json")).read_bytes())["gates"]), "gate")
        else:
            k = sc.METHODS.index(method[0])+2
            j = sc.WIDTH.index(int(method[1]))
            p.require(np.array_equal(actions[held, k, j], values.argmax(-1)), "challenger choices")
    summary = moments.aggregate(risks, actions, gates, fold, side, changed)
    estimates = limits.infer(summary, len(risks))
    p.atomic(folder/"moments.json", p.encode(summary))
    p.atomic(folder/"estimates.json", p.encode(estimates))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("fixture", "rescore", "fit", "analyze"))
    parser.add_argument("folder", type=Path)
    parser.add_argument("--bank", type=Path)
    parser.add_argument("--outputs", type=Path)
    args = parser.parse_args()
    folder = args.folder
    if args.action == "fixture":
        folder.mkdir(parents=True, exist_ok=False)
        x, risks, fold = sc.fixture()
        print(fit(x, risks, fold, folder))
        analyze(folder, risks, np.ones(len(x), bool), fold, (np.arange(len(x))//2)%2)
        return
    p.require(args.bank is not None, "pass --bank")
    if args.action == "rescore":
        p.require(args.outputs is not None, "pass --outputs")
        return rescore(args.bank, args.outputs, folder)
    alloc, h = check_bank(args.bank)
    score = json.loads((folder/"scored.json").read_bytes())
    risks = np.load(folder/"risks.npy")
    changed = np.load(folder/"changed.npy")
    p.require(p.filehash(args.bank/"roots.jsonl") == score["manifests"] and sc.digest(risks) == score["risks"]
              and sc.digest(changed) == score["changed"], "risk binding")
    if args.action == "fit":
        print(fit(h, risks, alloc[:, 1], folder))
    else:
        analyze(folder, risks, changed, alloc[:, 1], alloc[:, 0])


if __name__ == "__main__":
    main()
