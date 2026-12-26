"""Explicit two-device rerun. Technical fixtures precede any study prediction."""
import argparse
import hashlib
import json
import math
import multiprocessing as mp
import os
from pathlib import Path
import platform
import subprocess
import time
from importlib.metadata import version

import numpy as np

from ..chronos2_matched import protocol as p
from ..chronos2_matched.reader import Reader
from . import wire


class Common(Reader):
    def issue(self, x, arm, audit=False):
        """Install the last-512 donor for both the context and its inverse."""
        t = self.t
        batch = len(x)
        rows = batch*3
        ids = t.arange(batch, device=self.device).repeat_interleave(3)
        tensor = t.as_tensor(x.transpose(0, 2, 1).copy(), device=self.device).reshape(rows, 2048)
        norm = self.net.instance_norm
        original, inverse = norm.forward, norm.inverse
        head = self.net.output_patch_embedding
        seen = []
        raw = []
        with t.inference_mode(), t.autocast(device_type="cuda", enabled=False):
            donor = tensor[:, -512:].contiguous()
            _, stats = original(donor)
            if audit:
                mu = t.nanmean(donor, -1, keepdim=True)
                sd = t.nanmean((donor-mu)**2, -1, keepdim=True).sqrt()
                for a, b in zip(stats, (mu, sd), strict=True):
                    t.testing.assert_close(a, b, atol=1e-6, rtol=1e-6)

            def hook(values, loc_scale=None):
                if loc_scale is None:
                    loc_scale = stats
                if values.shape[-1] == 2048:
                    seen.append("context")
                    if audit:
                        p.require(t.equal(values, tensor) and all(t.equal(a,b) for a,b in zip(loc_scale, stats)),
                                  "common scaling")
                return original(values, loc_scale)

            def restore(values, loc_scale):
                seen.append("inverse")
                if audit:
                    p.require(all(t.equal(a,b) for a,b in zip(loc_scale, stats)), "inverse donor")
                return inverse(values, loc_scale)

            handle = head.register_forward_hook(lambda m,a,y:raw.append(y.detach())) if audit else None
            try:
                norm.forward, norm.inverse = hook, restore
                with self.edit(arm, ids, 131, audit):
                    out = self.net(context=tensor, group_ids=ids, num_output_patches=2).quantile_preds
                    self.calls += 1
            finally:
                del norm.forward, norm.inverse
                if handle:
                    handle.remove()
            p.require(seen == ["context", "inverse"] and out.shape == (rows, 21, 32)
                      and out.dtype == t.float32, "model path")
            if audit:
                pre = raw[0].reshape(rows, 2, 21, 16).transpose(2, 3).reshape(rows, 32*21)
                restored = inverse(pre, stats).reshape(rows, 32, 21).transpose(1, 2)
                t.testing.assert_close(restored, out, atol=1e-6, rtol=1e-6)
            return out.reshape(batch, 3, 21, 32)


def forward(model, x, batch, audit=False, reverse=False):
    p.require(len(x)%batch == 0, "batch size")
    y = model.t.empty((len(x), *wire.OUTPUT), device=model.device, dtype=model.t.float32)
    order = range(11, -1, -1) if reverse else range(12)
    start = model.calls
    for i in order:
        branch, arm = divmod(i, 4)
        for k in range(0, len(x), batch):
            block = x[k:k+batch, branch]
            y[k:k+batch, branch, arm] = model.issue(block, wire.ARMS[arm], audit)
    p.require(model.calls-start == 12*len(x)//batch, "call count")
    data = y.cpu().numpy()
    p.require(np.isfinite(data).all(), "nonfinite forecasts")
    return data


def fixture(n, seed=716352):
    x = np.random.default_rng(seed).integers(-180000, 180001, (n, 3, 2048, 3), dtype="i4").astype("<f4")/65536.
    x[:, 1, -1024:] = x[:, 0, -1024:]
    x[:, 2, -512:] = x[:, 0, -512:]
    return wire.unpack(wire.pack(x))


def compare(x, a, b):
    p.require(a.shape == b.shape == (len(x), *wire.OUTPUT) and
              np.allclose(a, b, atol=5e-5, rtol=2e-5), "forecast parity")
    from scipy.special import ndtr
    def loss(out):
        mu = x[:, 0, -8:, :2].astype(float)@np.array([.6,.4]) + .4*x[:, 0, -16:-8, 2].astype(float)
        q = np.sort(out[:, :, :, 0, 2:19:2, :8].astype(float).swapaxes(-2, -1))
        z = (q-mu[:, None, None, :, None])/math.sqrt(.68)
        return math.sqrt(.68)*(z*(ndtr(z)-np.arange(1, 10)/10)+np.exp(-.5*z*z)/math.sqrt(2*math.pi)).mean((-1,-2))
    left, right = loss(a), loss(b)
    p.require(np.allclose(left, right, atol=2e-6, rtol=2e-6), "risk parity")
    return [float(abs(a-b).max()), float(abs(left-right).max())]


def parity(model, x, ref, batch):
    y = forward(model, x, batch, True)
    p.require(y.tobytes() == forward(model, x, batch).tobytes(), "audit parity")
    perm = forward(model, x[::-1], batch, reverse=True)[::-1]
    p.require(y.tobytes() == perm.tobytes(), "permutation dependence")
    other = x.copy()
    other[-1] = fixture(1, 33699)[0]
    altered = forward(model, other, batch)
    p.require(y[:-1].tobytes() == altered[:-1].tobytes(), "neighbor interference")
    return y, dict(single=compare(x, ref, y), permutation=compare(x, y, perm),
                   replacement=compare(x[:-1], y[:-1], altered[:-1]), max_w=model.max_w,
                   min_update=model.min_update, calls=model.counts)


def hardware(worker):
    query='index,name,uuid,pci.device_id,memory.total,mig.mode.current,driver_version'
    lines=subprocess.check_output(['nvidia-smi','--query-gpu='+query,'--format=csv,noheader,nounits'],text=True).splitlines()
    p.require(len(lines)==2,'device count')
    idx,name,uid,pci,ram,mig,driver=map(str.strip,lines[worker].split(','))
    p.require(int(idx)==worker and name=='NVIDIA H100 80GB HBM3' and pci.upper()=='0X233010DE'
              and 79000<=int(ram)<=83000 and mig=='Disabled','SXM full devices required')
    return dict(uuid=uid,pci=pci,ram=ram,driver=driver,name=name)


def memory(model):
    from pathlib import Path
    pressure=Path('/proc/meminfo').read_text().split('MemAvailable:')[1].split()[0]
    p.require(int(pressure)>2**21,'host RAM')
    return dict(available_kib=int(pressure),peak_vram=model.t.cuda.max_memory_allocated())


def worker(rank, model_path, inputs, dest, conn, barrier):
    device = hardware(rank)
    os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"
    import torch as t
    t.cuda.set_device(rank)
    model = Common(model_path, "cuda:"+str(rank))
    state = hashlib.sha256()
    for key, tensor in model.net.state_dict().items():
        state.update(key.encode())
        state.update(tensor.detach().cpu().contiguous().numpy().tobytes())
    device["state"] = state.hexdigest()
    p.require(device["state"] == "a862ae6ef5cc2fe4c31f8e1d4ab7b293a72895bc2c68f1676d7d476f6c278b33",
              "loaded parameter identity")
    device.update(cuda=t.version.cuda, python=platform.python_version(),
                  versions={n:version(n) for n in ("torch", "transformers", "numpy", "chronos-forecasting",
                            "safetensors", "accelerate", "scikit-learn", "einops")})
    p.require(t.cuda.device_count() == 2 and
              str(t.cuda.get_device_properties(rank).uuid).removeprefix("GPU-") == device["uuid"].removeprefix("GPU-"),
              "device mapping")
    p.require(model.pick == list(range(2, 19, 2)), "decile order")
    x = fixture(16)
    baseline = forward(model, x, 1, True)
    for k in range(3):
        value = model.issue(x[:1, k], "reference", True).cpu().numpy()
        p.require(np.array_equal(value, baseline[:1, k, 0]), "disabled edit")
    conn.send((device, baseline))
    while True:
        batch = conn.recv()
        if not batch:
            break
        try:
            candidate, report = parity(model, x, baseline, batch)
            conn.send((candidate, report))
        except (ValueError, AssertionError, t.cuda.OutOfMemoryError) as error:
            t.cuda.empty_cache()
            conn.send((None, dict(failed=str(error)[:160])))
        if not conn.recv():
            continue
        windows = []
        for j in range(3):
            values = fixture(64, 89211+j)
            t.cuda.synchronize()
            barrier.wait(timeout=120)
            tic = time.monotonic()
            y = forward(model, values, batch)
            t.cuda.synchronize()
            elapsed = time.monotonic()-tic
            windows.append(dict(seconds=elapsed, rate=64*12/elapsed,
                                digest=p.digest(y.tobytes()), **memory(model)))
        conn.send(windows)
    command = conn.recv()
    batch, cutoff = command
    pins = wire.layout(inputs)
    start = model.calls
    for j in range(wire.PER_DEVICE//wire.CHUNK):
        tic = time.monotonic()
        key = wire.name(rank, j)
        x = wire.read_block(inputs, key, pins)
        p.require(time.time() < cutoff, "deadline")
        payload = forward(model, x, batch).tobytes()
        meta = dict(key=key, sha256=p.digest(payload), input=pins[key], calls=12*wire.CHUNK//batch,
                    technical=start, seconds=time.monotonic()-tic, **memory(model))
        p.atomic(dest/(key+".f32"), payload)
        p.atomic(dest/(key+".json"), p.encode(meta))
        conn.send(meta)
        p.require(conn.recv() == "go", "aborted")
    p.require(model.calls-start == 12*wire.PER_DEVICE//batch, "total calls")
    conn.send(model.calls-start)


def admission(left, rates, seconds, overhead):
    p.require(left >= 0 and len(rates) == 2 and min(rates) > 0 and overhead >= 0, "speed inputs")
    eta = left/(2*min(rates)) + overhead
    p.require(math.isfinite(eta) and eta < seconds, "insufficient time")
    return eta


def run(model, inputs, dest, cutoff, handshake):
    ctx = mp.get_context("spawn")
    barrier = ctx.Barrier(2)
    jobs = []
    pipes = []
    dest.mkdir(parents=True, exist_ok=False)
    epoch, clock = time.time(), time.monotonic()
    def left():
        return cutoff-max(time.time(), epoch+time.monotonic()-clock)
    def send(msg):
        for c in pipes:
            c.send(msg)
    def receive():
        values = []
        for c in pipes:
            p.require(c.poll(min(360, max(0., left()))), "worker timeout")
            values.append(c.recv())
        return values
    try:
        for i in range(2):
            parent, child = ctx.Pipe()
            proc = ctx.Process(target=worker, args=(i, model, inputs, dest, child, barrier))
            proc.start()
            jobs.append(proc)
            child.close()
            pipes.append(parent)
        devices, baseline = zip(*receive())
        x = fixture(16)
        p.require(devices[0]["uuid"] != devices[1]["uuid"] and
                  devices[0]["versions"] == devices[1]["versions"], "devices")
        report = dict(devices=devices, model=p.HASHES, singleton_cross=compare(x, *baseline), trials={})
        for batch in wire.ORDER:
            send(batch)
            values, docs = zip(*receive())
            trial = dict(devices=docs)
            report["trials"][str(batch)] = trial
            try:
                p.require(all(v is not None for v in values), "failed within device")
                trial["cross"] = compare(x, *values)
                p.require(values[0].tobytes() == values[1].tobytes(), "device dependence")
            except ValueError as exc:
                trial["excluded"] = str(exc)
                send(False)
                continue
            send(True)
            windows = receive()
            rates = [.85*min(w["rate"] for w in rows) for rows in windows]
            report.update(windows=windows, safe_rates=rates, batch=batch, elapsed=time.monotonic()-clock)
            for i, v in enumerate([*baseline, *values]):
                p.atomic(dest/f"fixture{i}.f32", v.tobytes())
            break
        else:
            raise ValueError("no qualified batch")
        p.atomic(dest/"qualified.json", p.encode(report))
        while handshake and not (inputs/"approved.json").is_file():
            p.require(left() > 0, "admission timeout")
            time.sleep(1)
        if handshake:
            token = json.loads((inputs/"approved.json").read_bytes())
            p.require(token == [p.filehash(dest/"qualified.json"), p.filehash(inputs/"layout.json")], "host gate")
        pins = wire.layout(inputs)
        for key in pins:
            p.require(p.filehash(inputs/(key+".bin")) == pins[key], "input digest")
        admission(221184, rates, left(), 90)
        send(0)
        send([batch, cutoff])
        started = time.monotonic()
        for j in range(wire.PER_DEVICE//wire.CHUNK):
            records = receive()
            elapsed = time.monotonic()-started
            completed = 2*wire.CHUNK*(j+1)
            safe = min(*rates, .9*completed*6/elapsed)
            eta = admission(221184-completed*12, [safe]*2, left(), 60)
            p.atomic(dest/f"progress{j:02d}.json", p.encode(dict(roots=completed, elapsed=elapsed,
                     safe=safe, eta=eta, records=records)))
            send("go")
        calls = receive()
        p.require(calls == [110592//batch]*2, "physical forwards")
        p.atomic(dest/"finished.json", p.encode(dict(calls=calls, seconds=time.monotonic()-started,
                 layout=p.filehash(inputs/"layout.json"), logical=221184, ended=time.time())))
    finally:
        for proc in jobs:
            proc.join(timeout=3)
            if proc.is_alive():
                proc.terminate()
                proc.join(timeout=5)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("model", type=Path)
    cli.add_argument("inputs", type=Path)
    cli.add_argument("dest", type=Path)
    cli.add_argument("--cutoff-utc", type=int, required=True)
    cli.add_argument("--host-gate", action="store_true")
    cli.add_argument("--run-full", action="store_true", required=True)
    args = cli.parse_args()
    run(args.model, args.inputs, args.dest, args.cutoff_utc, args.host_gate)
