"""Only after local verification and teardown. No reference data imports."""
import math
from statistics import NormalDist
import numpy as np
import bootstrap
from .bank import verified
from .protocol import atomic,encode,N,require,SCOPE

PRIMARY='eb6259bba8dd37742aada07cb07f1bb7012e029c310252017e0c0f9ea2bcacf6'
SENSITIVITY='987729ab53b5b36566d47e7c5ad03a54e7bd245d04cc361739a0d6ab1b9e0cc5'


def secondary(loss):
    z=loss.reshape(N,2,2,4)
    out={}
    for j,law in enumerate('LO'):
        for index,suffix in [(0,'.512'),(1,'.2048'),(None,'')]:
            a=z[:,j].mean(1) if index is None else z[:,j,index]
            n,w,c,g=a.T
            for name,col in dict(N=n,W=w,C3=c,G=g,S=n-g,C=n-c,M=w-c,A=n-w,B=c-g,I=c-g-n+w).items():
                out[law+suffix+'.'+name]=col
    for metric in ('B','A','I','N','S','M'):
        out['delta.'+metric]=out['O.'+metric]-out['L.'+metric]
    require(np.allclose(out['delta.I'],out['delta.B']-out['delta.A'],rtol=0,atol=2e-14),'interaction')
    out['dC']=out['O.C']-out['L.C']
    require(np.allclose(out['delta.B'],out['O.S']-out['L.S']-out['dC'],rtol=0,atol=2e-14),'B identity')
    return out


def analyze(path,seal,scope=SCOPE):
    loss,x=verified(path,scope,seal)
    names,z,null=bootstrap.design(bootstrap.MATCHED+['dC'],x)
    extra=secondary(loss)
    matrix=np.column_stack([z,*extra.values()])
    records={}
    for label,(draws,seed) in bootstrap.STREAMS.items():
        pt,samples,h=bootstrap.expand(matrix,draws,seed,chunk=32)
        require(h=={10000:PRIMARY,100000:SENSITIVITY}[draws],'weights')
        record=bootstrap.infer(names,pt[:9],samples[:,:9],null)
        rows={}
        for i,(name,col) in enumerate(extra.items(),9):
            low,high=np.quantile(samples[:,i],[.025,.975],method='linear')
            sd=col.std(ddof=1)
            rows[name]=dict(estimate=pt[i],low=low,high=high,sd=sd,se=sd/math.sqrt(N),n=N)
        for law in 'LO':
            native=rows[law+'.N']['estimate']
            require(native>0,'nonpositive denominator')
            for metric in ('B','S','C'):
                row=rows[law+'.'+metric]
                row.update(den=native,pct=100*row['estimate']/native)
        bo=rows['O.B']
        bo['direction']='G' if bo['low']>0 else ('C3' if bo['high']<0 else 'inconclusive')
        records[str(draws)]=dict(record,secondary=rows,seed=seed,weights=h)
    result=dict(scope=scope,seal=seal,primary=10000,streams=records)
    atomic(path/'inference.json',encode(result))
    return result
