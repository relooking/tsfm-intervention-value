"""One local, hash-verified model. No credentials or network calls."""
import math
import os
from contextlib import contextmanager
from importlib.metadata import version

import numpy as np
from .protocol import TAU, parents, require, score, verify_model


def groups(ids):
    require(ids==[i//3 for i in range(len(ids))] and len(ids)%3==0,'group membership')


class Reader:
    def __init__(self,path,device):
        verify_model(path)
        os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',CUBLAS_WORKSPACE_CONFIG=':4096:8')
        import torch
        from chronos.chronos2.model import Chronos2Model
        self.t=torch
        self.device=device
        self.calls=0
        self.max_w=0.
        self.min_update=None
        self.counts={}
        torch.use_deterministic_algorithms(True)
        torch.set_num_threads(1)
        torch.backends.cuda.matmul.allow_tf32=False
        torch.backends.cudnn.allow_tf32=False
        torch.backends.cudnn.benchmark=False
        torch.set_float32_matmul_precision('highest')
        require(version('chronos-forecasting')=='2.2.2','library version')
        self.net,info=Chronos2Model.from_pretrained(
            str(path),local_files_only=True,use_safetensors=True,attn_implementation='eager',
            dtype=torch.float32,output_loading_info=True)
        require(not any(info.values()),'incomplete weights')
        self.net.eval().requires_grad_(False).to(device)
        require(all(p.dtype==torch.float32 for p in self.net.parameters()),'requires FP32')
        c=self.net.chronos_config
        require(c.use_arcsinh and c.output_patch_size==c.input_patch_size==16 and
                len(c.quantiles)==21 and c.time_encoding_scale==8192,'transform or levels')
        self.pick=[c.quantiles.index(j/10) for j in range(1,10)]
        self.layers=[]
        for block in self.net.encoder.block:
            site=block.layer[1]
            a=site.self_attention
            require(type(site).__name__=='GroupSelfAttention' and not a.use_rope
                    and a.o.bias is None and a.config._attn_implementation=='eager'
                    and '_eager_attention' not in vars(a),'wrong site')
            self.layers.append(a)
        require(len(self.layers)==12,'blocks')

    @contextmanager
    def edit(self,arm,ids,tokens,audit):
        t=self.t
        calls=[0]*12
        if arm=='reference':
            yield
            return
        require(arm in ('N','W','C3','G'),'unknown arm')
        valid=ids[:,None]==ids[None,:]
        target=t.arange(0,len(ids),3,device=self.device)
        bias=t.zeros_like(valid,dtype=t.float32)
        bias[target,target+1]=bias[target,target+2]=math.log(2)
        stats=[]
        def wrap(fn,index):
            def apply(q,k,v,mask):
                calls[index]+=1
                require(q.shape==k.shape==v.shape==(tokens,12,len(ids),64)
                        and q.dtype==t.float32 and mask.shape==(tokens,1,len(ids),len(ids)),'mask dimension')
                if audit:
                    require(t.equal(mask,(~valid).float().mul(t.finfo(t.float32).min).expand_as(mask)),'mask values')
                z,w=fn(q,k,v,mask)
                if index==11:
                    return z,w
                if arm=='N' and not audit:
                    return z,w
                if arm=='W' and not audit:
                    return fn(q,k,v,mask+bias)
                alpha=w[...,target,target].unsqueeze(-1)
                if audit or arm=='G':
                    c=sum(w[...,target,target+j].unsqueeze(-1)*v[...,target+j,:] for j in (1,2))
                native=z[...,::3,:]
                if audit or arm=='W':
                    weighted,probs=fn(q,k,v,mask+bias)
                out=z.clone()
                if arm=='G':
                    out[...,::3,:]=native+c
                elif arm=='C3':
                    out[...,::3,:]=native+(1-alpha)*native
                elif arm=='W':
                    out,w=weighted,probs
                if audit:
                    for j in (1,2):
                        require(t.equal(out[...,j::3,:],z[...,j::3,:]),'other rows changed locally')
                    expected=(native+c)/(2-alpha)
                    t.testing.assert_close(weighted[...,::3,:],expected,atol=2e-5,rtol=2e-5)
                    stats.append(t.stack(((weighted[...,::3,:]-expected).abs().max(),
                                          (out[...,::3,:]-native).abs().max())))
                return out,w
            return apply
        installed=[]
        try:
            for i,layer in enumerate(self.layers):
                layer._eager_attention=wrap(layer._eager_attention,i)
                installed.append(layer)
            yield
            require(calls==[1]*12,'wrong eager call counts')
            self.counts[arm]=calls
            if audit:
                values=t.stack(stats).cpu().numpy()
                self.max_w=max(self.max_w,float(values[:,0].max()))
                if arm!='N':
                    value=float(values[:,1].min())
                    require(value>0,'inactive edit')
                    self.min_update=min(value,self.min_update or value)
        finally:
            for layer in installed:
                del layer._eager_attention
            require(all('_eager_attention' not in vars(a) for a in self.layers),'hook remaining')

    def predict(self,contexts,law,arm,audit=False):
        t=self.t
        batch=len(contexts)
        seq=[i//3 for i in range(3*batch)]
        groups(seq)
        ids=t.tensor(seq,device=self.device)
        x=t.tensor(np.concatenate(contexts),dtype=t.float32,device=self.device)
        capture=[]
        head=self.net.output_patch_embedding
        with t.inference_mode(),t.autocast(device_type=x.device.type,enabled=False):
            handle=head.register_forward_hook(lambda m,a,y:capture.append(y.detach())) if audit else None
            try:
                with self.edit(arm,ids,x.shape[1]//16+3,audit):
                    out=self.net(context=x,group_ids=ids,num_output_patches=2).quantile_preds
                    self.calls+=1
            finally:
                if handle: handle.remove()
            require(out.shape==(3*batch,21,32),'queries')
            restored=out[::3].transpose(1,2)
            raw=None
            if audit:
                compact=restored[:,:8,self.pick].cpu().numpy()
                restored=restored.cpu().numpy()
                require(np.array_equal(compact,restored[:,:8,self.pick]),'target selection')
                raw=capture[0][::3].reshape(batch,2,21,16).transpose(2,3).reshape(batch,32,21)
                _,scale=self.net.instance_norm(x)
                rec=self.net.instance_norm.inverse(raw.reshape(batch,-1),tuple(v[::3] for v in scale))
                t.testing.assert_close(rec.reshape(batch,32,21),out[::3].transpose(1,2),atol=1e-6,rtol=1e-6)
                raw=raw.cpu().numpy()
        selected=restored[:,:,self.pick] if audit else restored[:,:8,self.pick].cpu().numpy()
        ordered=np.sort(selected,axis=-1)
        result=[]
        for i,ctx in enumerate(contexts):
            p=parents(ctx)
            loss=score(p,law,ordered[i,:8])
            row={'loss':loss}
            if audit:
                row.update(raw=raw[i].tolist(),restored=restored[i].tolist(),
                           ordered=ordered[i].tolist(),parents=p.tolist())
            result.append(row)
        return result
