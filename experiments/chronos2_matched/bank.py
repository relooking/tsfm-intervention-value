"""Bounded, atomic complete-root chunks and ordered cohort validation."""
import json
from pathlib import Path
import numpy as np
from .protocol import (SCOPE, N, CHUNK, SHARDS, LABELS, HASHES, DOMAIN, REV, seed,
                       require, encode, digest, atomic, sources, filehash, history)

FIXTURE='manufactured'
HEADER='S_L,S_O,M_L,M_O,dC'


def plan(scope,batch,environment):
    require(scope in (FIXTURE,SCOPE) and type(batch) is int and batch in (1,2,4,8,16),'scope or batch')
    return dict(scope=scope,n=N,batch=batch,slots=LABELS,shards=list(map(list,SHARDS)),
                step=CHUNK,revision=REV,weights=HASHES,code=sources(),environment=environment,
                seed=seed(DOMAIN if scope==SCOPE else FIXTURE))


def directories(path,i):
    return path/str(i//9216)/f'{i:05}.json'


def pack(plan_id,i,key,losses):
    require(len(losses)==16 and np.isfinite(losses).all(),'scores')
    return [i,key,[[name,float(x)] for name,x in zip(LABELS,losses,strict=True)],
            digest(encode([plan_id,i,key,list(zip(LABELS,map(float,losses)))]))]


def save_chunk(path,start,rows):
    require(start%CHUNK==0 and 0<=start<N and
            [r[0] for r in rows]==list(range(start,start+CHUNK)),'incomplete chunk')
    f=directories(path,start)
    b=encode(rows)
    atomic(f,b)
    atomic(f.with_suffix('.sha256'),digest(b).encode())


def scan(path,worker,scope,partial=False,rebuild=False):
    meta=json.loads((path/'plan.json').read_bytes())
    require(meta==plan(scope,meta['batch'],meta['environment']),'stale plan')
    pid=digest(encode(meta))
    folder=path/str(worker)
    items=set(folder.iterdir()) if folder.exists() else set()
    for i in range(*SHARDS[worker],CHUNK):
        f=directories(path,i)
        h=f.with_suffix('.sha256')
        if partial and not items:
            break
        require(f in items and h in items,'missing or interrupted chunk')
        items.difference_update((f,h))
        b=f.read_bytes()
        require(digest(b)==h.read_text(),'digest')
        rows=json.loads(b)
        require(len(rows)==CHUNK,'length')
        for k,row in enumerate(rows,i):
            idx,key,pairs,tag=row
            require(type(idx) is int and idx==k and len(key)==64,'root order')
            if rebuild:
                expected=digest(history(k,DOMAIN).tobytes()) if scope==SCOPE else digest(encode(k))
                require(expected==key,'history')
            require([v[0] for v in pairs]==LABELS,'arm or length')
            losses=[v[1] for v in pairs]
            require(encode(row)==encode(pack(pid,k,key,losses)),'binding')
            yield k,key,losses
    require(not items,'extra shards or files')


def contrasts(losses):
    z=losses.reshape(-1,2,2,4).mean(axis=2)
    n,w,c,g=z.transpose(2,0,1)
    return np.column_stack((n-g,w-c,np.diff(n-c,axis=1)))


def serialize(x):
    return (HEADER+'\n'+''.join(','.join(map(repr,map(float,row)))+'\n' for row in x)).encode()


def check_input(b,loss):
    require(loss.shape==(N,16) and np.isfinite(loss).all(),'wrong count')
    require(b==serialize(contrasts(loss)),'matched-18432 ordered input')
    return contrasts(loss)


def census(path,scope,rebuild=False):
    require({q.name for q in path.iterdir() if q.is_dir()}=={'0','1'},'unexpected shard')
    loss=np.empty((N,16))
    seen=set()
    binding=[]
    for worker in (0,1):
        for i,k,v in scan(path,worker,scope,rebuild=rebuild):
            require(k not in seen,'duplicate input')
            seen.add(k)
            loss[i]=v
            if i%CHUNK==0:
                binding.append([i,filehash(directories(path,i))])
    require(len(seen)==N and np.isfinite(loss).all(),'incomplete')
    return loss,dict(scope=scope,plan=filehash(path/'plan.json'),ordered=binding,
                     roots=N,logical=N*16,physical=N*16//json.loads((path/'plan.json').read_bytes())['batch'])


def seal(path,scope):
    loss,manifest=census(path,scope,rebuild=True)
    b=serialize(contrasts(loss))
    atomic(path/'matched.csv',b)
    atomic(path/'seal.json',encode(dict(manifest,matched=digest(b))))
    return filehash(path/'seal.json')


def verified(path,scope,seal_sha):
    require(filehash(path/'seal.json')==seal_sha,'unrecognized seal')
    loss,manifest=census(path,scope)
    b=(path/'matched.csv').read_bytes()
    require(encode(dict(manifest,matched=digest(b)))==(path/'seal.json').read_bytes(),'changed bank')
    return loss,check_input(b,loss)
