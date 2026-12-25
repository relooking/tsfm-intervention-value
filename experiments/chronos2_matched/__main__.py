"""Run from the checkout root with python -m experiments.chronos2_matched."""
import argparse
import json
from pathlib import Path
from . import protocol as p


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['fetch','check','smoke','full','seal','verify','analyze','plot'])
    parser.add_argument('--model',type=Path,default=Path('runs/model'))
    parser.add_argument('--run',type=Path,default=Path('runs/fresh'))
    parser.add_argument('--limits',type=Path)
    parser.add_argument('--digest')
    args=parser.parse_args()
    action=args.action
    if action=='fetch':
        return p.fetch(args.model)
    if action=='check':
        return p.verify_model(args.model)
    if action in ('smoke','full'):
        from .controller import run
        limits=None
        if action=='full':
            p.require(args.limits is not None,'remaining protected limits required')
            limits=json.loads(args.limits.read_bytes())
            p.require(set(limits)=={'seconds','dollars','hourly','overhead','cleanup'},'limits')
        return run(args.model,args.run,limits)
    from . import bank
    path=args.run/'bank'
    if action=='seal':
        report=json.loads((args.run/'qualification.json').read_bytes())
        meta=json.loads((path/'plan.json').read_bytes())
        # Batch keys are integers when written and strings when decoded. Bind the exact bytes.
        p.require(meta['environment']['qualification']==p.filehash(args.run/'qualification.json') and
                  meta['batch']==report['batch'] and report['source']==p.sources(),'qualification')
        final=json.loads((args.run/'forward.json').read_bytes())
        p.require(len(final)==2 and all(x['postcheck'] and x['forwards']==147456//meta['batch']
                                       for x in final),'postcheck')
        print(bank.seal(path,p.SCOPE))
    elif action=='verify':
        bank.verified(path,p.SCOPE,args.digest)
        print('Verified 18432 paired roots and 294912 slots')
    elif action=='analyze':
        from .analysis import analyze
        analyze(path,args.digest)
    else:
        from diagnostics import chart
        bank.verified(path,p.SCOPE,args.digest)
        result=json.loads((path/'inference.json').read_bytes())
        p.require(result['seal']==args.digest and result['scope']==p.SCOPE,'inference provenance')
        chart(result['streams']['10000']['secondary'],path/'fresh.svg',18432,False)


if __name__=='__main__':
    main()
