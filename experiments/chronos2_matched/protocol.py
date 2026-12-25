"""Fixed informative L/O design. Only technical streams may be used for testing."""
import hashlib
import itertools
import json
import math
import os
from pathlib import Path

import numpy as np

REV = '29ec3766d36d6f73f0696f85560a422f50e8498c'
MODEL = 'amazon/chronos-2'
HASHES = {'config.json':'ef1143bfdc9c0376d9a056eefca46cb4b1ec3d0ffacd541ff56feb40fb708031',
          'model.safetensors':'ddcda3c7508bf2528087723e98a20707cc04b7f370ae275a9fd88078ddba4f42'}
DOMAIN = 'TSFM-B/AV1-11/chronos2/public/18432/v1'
N = 18432
SHARDS = ((0,9216),(9216,N))
CHUNK = 32
SLOTS = tuple(itertools.product('LO',(512,2048),('N','W','C3','G')))
LABELS = [f'{law}.{length}.{arm}' for law,length,arm in SLOTS]
TAU = np.arange(1,10)/10
SIGMA = math.sqrt(.68)
SCOPE = 'fresh18432.rq024'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def filehash(path):
    with open(path,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def encode(obj):
    return json.dumps(obj,sort_keys=True,allow_nan=False,separators=(',',':')).encode()


def atomic(path,b):
    path.parent.mkdir(parents=True,exist_ok=True)
    require(not path.exists(),f'Already exists: {path.name}')
    tmp=path.with_suffix(path.suffix+'.tmp')
    with tmp.open('xb') as f:
        f.write(b)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)


def seed(domain):
    return int.from_bytes(hashlib.sha256(domain.encode()).digest()[:16],'big')


def rng(root,stream,domain):
    require(type(root) is int and 0<=root<N,'root')
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence(
        seed(domain),spawn_key=(root,stream))))


def display(x,u):
    a=x*65536
    k=np.floor(a)
    return ((k+(u<a-k))/65536).astype('<f4')


def history(root,domain):
    def normal(i,n):
        return rng(root,i,domain).standard_normal(n)
    x,z=normal(0,2064),normal(1,2064)
    l=.4*x[8:-8]+.4*z[:-16]+SIGMA*normal(2,2048)
    o=np.empty_like(l)
    prev=normal(3,8)/.8
    for t in range(0,2048,8):
        prev=o[t:t+8]=.6*prev+l[t:t+8]
    src=[display(a,rng(root,i,domain).random(2048))
         for i,a in enumerate((l,o,x[16:],z[16:]),4)]
    return np.stack(src)


def context(h,law,length):
    require(law in 'LO' and len(law)==1 and length in (512,2048),'law or length')
    return h[['LO'.index(law),2,3],-length:]


def parents(ctx):
    y,x,z=ctx.astype('f8')
    return np.stack([y[-8:],x[-8:],z[-16:-8]])


def score(p,law,levels):
    require(levels.shape==(8,9) and np.isfinite(levels).all() and
            (np.diff(levels,axis=1)>=0).all(),'unordered or incomplete quantiles')
    mu=np.array([0. if law=='L' else .6,.4,.4])@p
    d=levels.astype('f8')-mu[:,None]
    u=d/SIGMA
    cdf=np.array([.5*math.erfc(-v/math.sqrt(2)) for v in u.flat]).reshape(u.shape)
    return float((SIGMA/math.sqrt(2*math.pi)*np.exp(-.5*u*u)+d*(cdf-TAU)).mean())


def sources():
    return {f.name:filehash(f) for f in sorted(Path(__file__).parent.glob('*.py'))}


def verify_model(path):
    require(set(p.name for p in path.iterdir())==set(HASHES),'Unexpected model files')
    for name,h in HASHES.items():
        require(filehash(path/name)==h,'checkpoint mismatch '+name)


def fetch(path):
    from urllib.request import urlopen
    path.mkdir(parents=True,exist_ok=False)
    for name,h in HASHES.items():
        with urlopen(f'https://huggingface.co/{MODEL}/resolve/{REV}/{name}',timeout=120) as a:
            with (path/name).open('xb') as f:
                while b:=a.read(1<<20):
                    f.write(b)
        require(filehash(path/name)==h,'checkpoint mismatch')
    verify_model(path)
