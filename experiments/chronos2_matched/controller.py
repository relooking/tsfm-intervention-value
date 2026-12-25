"""Controller for an already provisioned pair. No provider API or credentials."""
import json
import math
import multiprocessing as mp
import time
from . import protocol as p, bank, worker


def admission(rates,remaining,seconds,dollars,hourly,overhead,cleanup=2.):
    p.require(len(rates)==len(remaining)==2 and all(math.isfinite(x) and x>0
                for x in [*rates,seconds,dollars,hourly,overhead]) and cleanup>=2,'unbounded exposure')
    p.require(all(0<=n<=147456 for n in remaining) and seconds<=18000 and dollars<=25,'cap')
    protected=min(seconds,(dollars-cleanup)*3600/hourly)
    need=1.2*max(n/r for n,r in zip(remaining,rates))+overhead
    cost=need*hourly/3600+cleanup
    p.require(need<protected and cost<dollars,'BUDGET_OR_TIME_INSUFFICIENT')
    return dict(rates=rates,seconds=need,cost=cost,protected=protected)


def run(model,path,limits=None):
    path.mkdir(parents=True,exist_ok=False)
    ctx=mp.get_context('spawn')
    barrier=ctx.Barrier(2)
    peers=[]
    jobs=[]
    def broadcast(message):
        for c in peers:
            c.send(message)
    def receive():
        values=[]
        for c in peers:
            p.require(c.poll(300),'worker timeout')
            values.append(c.recv())
        return values
    start=time.monotonic()
    def gate(rates,done):
        elapsed=time.monotonic()-start
        args=dict(limits)
        args['seconds']-=elapsed
        args['dollars']-=elapsed*args['hourly']/3600
        record=admission(rates,[147456-16*n for n in done],**args)
        print(json.dumps(dict(record,completed=sum(done))),flush=True)
        return record
    try:
        for rank in range(2):
            parent,child=ctx.Pipe()
            proc=ctx.Process(target=worker.worker,args=(rank,model,path,child,barrier))
            proc.start()
            jobs.append(proc)
            child.close()
            peers.append(parent)
        devices=receive()
        p.require(devices[0]['uuid']!=devices[1]['uuid'] and
                  devices[0]['versions']==devices[1]['versions'],'duplicate or unequal devices')
        rates={}
        diagnostics={}
        for size in (1,4,2,8,16):
            if size==2 and 4 in rates and min(rates[4])>min(rates[1]):
                continue
            if size>=8:
                prev=size//2
                if prev not in rates or min(rates[prev])<=max(min(v) for b,v in rates.items() if b<prev):
                    break
                if limits is not None:
                    left=min(limits['seconds'],(limits['dollars']-limits['cleanup'])*3600/limits['hourly'])
                    left-=time.monotonic()-start+limits['overhead']
                    need=1.2*147456/min(rates[prev])
                    # Preserve a feasible run if another qualification could consume its remaining margin.
                    trial=2*diagnostics[prev]['elapsed']+16*(size-prev)/min(rates[1])
                    if left<trial or need<left<=need+trial:
                        break
            trial_start=time.monotonic()
            broadcast(size)
            results=receive()
            diagnostics[size]=dict(results=results)
            try:
                p.require(not any('failed' in x for x in results),'failed parity')
                diagnostics[size]['cross']=worker.compare(*(x['fixture'] for x in results))
            except ValueError as exc:
                broadcast(False)
                diagnostics[size]['excluded']=str(exc)
                if size==1:
                    raise
                continue
            finally:
                for result in results:
                    if 'fixture' in result:
                        result['fixture']={i:v for i,v in result['fixture'].items() if i<2}
            broadcast(True)
            windows=receive()
            diagnostics[size]['elapsed']=time.monotonic()-trial_start
            p.require(len(windows)==2 and all(len(w)==3 for w in windows),'missing timing windows')
            p.require(all(math.isfinite(x['seconds']) and x['seconds']>0 and
                          x['rate']==p.CHUNK*16/x['seconds'] for w in windows for x in w),'timing')
            rates[size]=[min(w['rate'] for w in worker_windows) for worker_windows in windows]
            diagnostics[size].update(windows=windows,rates=rates[size],
                pair_rate=[2*p.CHUNK*16/max(w[j]['seconds'] for w in windows) for j in range(3)])
        broadcast(0)
        chosen=max(rates,key=lambda b:min(rates[b]))
        report=dict(devices=devices,batch=chosen,checks=diagnostics,seconds=time.monotonic()-start,
                    source=p.sources(),model=p.HASHES)
        p.atomic(path/'qualification.json',p.encode(report))
        print('Qualified',chosen,rates,flush=True)
        if limits is None:
            broadcast(False)
        else:
            speed=rates[chosen]
            gate(speed,[0,0])
            meta=bank.plan(p.SCOPE,chosen,dict(devices=devices,qualification=p.digest(p.encode(report))))
            p.atomic(path/'bank'/'plan.json',p.encode(meta))
            broadcast(p.digest(p.encode(meta)))
            began=time.monotonic()
            for n in range(128,9217,128):
                progress=receive()
                done=[item['done'] for item in progress]
                p.require(done==[n,n],'progress')
                elapsed=time.monotonic()-began
                p.require(elapsed>0,'unmeasurable progress interval')
                gate([min(s,16*n/elapsed) for s in speed],done)
                p.atomic(path/f'progress-{2*n:05}.json',p.encode(progress))
                broadcast('go')
            final=receive()
            p.require(all(i['postcheck'] and i['forwards']==147456//chosen for i in final),'forward audit')
            p.atomic(path/'forward.json',p.encode(final))
        for job in jobs:
            job.join(45)
            p.require(job.exitcode==0,'worker exit')
    finally:
        for job in jobs:
            if job.is_alive():
                job.terminate()
            job.join()
