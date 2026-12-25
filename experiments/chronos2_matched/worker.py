"""Two persistent workers, barriers at each timed window and each 256 roots."""
import json
import os
import platform
import time
import subprocess
from collections import defaultdict
from importlib.metadata import version
import numpy as np
from . import protocol as p, bank
from .reader import Reader

SMOKE='TSFM-B/technical/check/v1'
TIMING='TSFM-B/technical/timing/v1'


def records(model,ids,domain,batch,audit=False,reverse=False):
    histories={i:p.history(i,domain) for i in ids}
    rows={i:{} for i in ids}
    for law,length,arm in (reversed(p.SLOTS) if reverse else p.SLOTS):
        key=f'{law}.{length}.{arm}'
        for j in range(0,len(ids),batch):
            block=ids[j:j+batch]
            p.require(len(block)==batch,'incomplete batch')
            inputs=[p.context(histories[i],law,length) for i in block]
            outputs=model.predict(inputs,law,arm,audit)
            for i,out in zip(block,outputs,strict=True):
                rows[i][key]=out
    return histories,rows


def compare(first,second):
    errors=defaultdict(float)
    for i,record in first.items():
        p.require(set(record)==set(second[i])==set(p.LABELS),'key mismatch')
        for label,row in record.items():
            for field,value in row.items():
                a,b=np.asarray(value),np.asarray(second[i][label][field])
                atol,rtol=(2e-6,2e-6) if field=='loss' else ((0.,0.) if field=='parents' else (5e-5,2e-5))
                p.require(a.shape==b.shape and np.isfinite(a).all() and
                          np.allclose(a,b,atol=atol,rtol=rtol),f'parity {label} {field}')
                errors[field]=max(errors[field],float(abs(a-b).max()))
    return dict(errors)


def qualify(model,batch,baseline):
    ids=list(range(max(4,batch)))
    if len(baseline)<len(ids):
        _,extra=records(model,ids[len(baseline):],SMOKE,1,True)
        baseline.update(extra)
    _,candidate=records(model,ids,SMOKE,batch,True)
    _,production=records(model,ids,SMOKE,batch)
    p.require(all(production[i][k]['loss']==candidate[i][k]['loss']
                  for i in ids for k in p.LABELS),'production score mismatch')
    _,order=records(model,ids[::-1],SMOKE,batch,True,True)
    _,isolated=records(model,ids[:-1]+[len(ids)],SMOKE,batch,True)
    return candidate,[compare({i:baseline[i] for i in ids},candidate),compare(candidate,order),
                      compare({i:candidate[i] for i in ids[:-1]},isolated)]


def identity(model):
    h=p.history(0,SMOKE)
    ids=model.t.tensor([0,0,0],device=model.device)
    class Stop(Exception):
        pass
    try:
        with model.edit('G',ids,35,True):
            raise Stop
    except Stop:
        pass
    for law in 'LO':
        for length in (512,2048):
            inputs=[p.context(h,law,length)]
            a=model.predict(inputs,law,'reference',True)
            b=model.predict(inputs,law,'N',True)
            model.predict(inputs,law,'G',True)
            c=model.predict(inputs,law,'reference',True)
            p.require(a==b==c,'native identity or repeat')


def work(model,folder,start,batch,domain,pid):
    ids=list(range(start,start+p.CHUNK))
    h,rows=records(model,ids,domain,batch)
    packed=[bank.pack(pid,i,p.digest(h[i].tobytes()),[rows[i][k]['loss'] for k in p.LABELS]) for i in ids]
    bank.save_chunk(folder,start,packed)
    p.require(bank.directories(folder,start).read_bytes()==p.encode(packed),'disk round trip')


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


def worker(rank,model_path,path,conn,barrier):
    device=hardware(rank)
    os.environ['CUBLAS_WORKSPACE_CONFIG']=':4096:8'
    import torch as t
    t.cuda.set_device(rank)
    model=Reader(model_path,'cuda:'+str(rank))
    device.update(cuda=t.version.cuda,python=platform.python_version(),
                  versions={n:version(n) for n in ('torch','transformers','numpy','chronos-forecasting',
                            'safetensors','accelerate','scikit-learn','einops')})
    p.require(t.cuda.device_count()==2 and str(t.cuda.get_device_properties(rank).uuid).removeprefix('GPU-')==device['uuid'].removeprefix('GPU-'),
              'device mapping')
    identity(model)
    _,baseline=records(model,list(range(4)),SMOKE,1,True)
    conn.send(device)
    while True:
        batch=conn.recv()
        if not batch:
            break
        try:
            candidate,errors=qualify(model,batch,baseline)
            identity(model)
            conn.send(dict(fixture=candidate,errors=errors,counts=model.counts,
                           max_w=model.max_w,min_update=model.min_update))
        except t.cuda.OutOfMemoryError:
            t.cuda.empty_cache()
            conn.send({'failed':'insufficient device memory'})
        except (ValueError,AssertionError) as e:
            conn.send({'failed':str(e)})
        if not conn.recv():
            continue
        def sync():
            t.cuda.synchronize()
            barrier.wait(timeout=120)
        windows=[]
        for j in range(3):
            sync()
            begin=time.monotonic()
            work(model,path/f'bench-{batch}-{rank}',j*p.CHUNK,batch,TIMING,'benchmark')
            t.cuda.synchronize()
            elapsed=time.monotonic()-begin
            windows.append(dict(seconds=elapsed,rate=p.CHUNK*16/elapsed,**memory(model)))
        conn.send(windows)
    command=conn.recv()
    if not command:
        return
    folder=path/'bank'
    meta=json.loads((folder/'plan.json').read_bytes())
    pid=p.digest(p.encode(meta))
    p.require(pid==command,'plan mismatch')
    batch=meta['batch']
    start,end=p.SHARDS[rank]
    done=sum(1 for _ in bank.scan(folder,rank,p.SCOPE,partial=True))
    start+=done
    initial=model.calls
    for k in range(start,end,p.CHUNK):
        tic=time.monotonic()
        work(model,folder,k,batch,p.DOMAIN,pid)
        completed=k+p.CHUNK-p.SHARDS[rank][0]
        if completed%128==0 or k==end-p.CHUNK:
            conn.send(dict(done=completed,chunk_seconds=time.monotonic()-tic,
                           forwards=model.calls-initial,**memory(model)))
            p.require(conn.recv()=='go','halted')
    p.require(model.calls-initial==(end-start)*16//batch,'forward count')
    physical=model.calls-initial
    identity(model)
    sample=p.SHARDS[rank][0]
    h,rows=records(model,list(range(sample,sample+batch)),p.DOMAIN,batch)
    stored=json.loads(bank.directories(folder,sample).read_bytes())
    for j in range(batch):
        i=sample+j
        rec=bank.pack(pid,i,p.digest(h[i].tobytes()),[rows[i][k]['loss'] for k in p.LABELS])
        p.require(rec==stored[j],'fixed repeat failed')
    conn.send({'postcheck':True,'forwards':physical,'technical':model.calls-physical})
