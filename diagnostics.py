"""Historical diagnostics v1. Standard library only, no neural calls."""
import csv
import json
import math
from pathlib import Path
from intervention.paired import Risks

ROOT=Path(__file__).resolve().parent
MENU=('raw','ols','pin','olsMean','pinMean','olsDay','pinDay','joint','R')


def effects(risks):
    result={}
    for law in 'LO':
        a=risks[law]
        limits=risks['limits'][law]
        A=a['key_saving']
        B=a['C']-a['G']
        for name,value,interval in [('A',A,limits['W']),('B',B,limits['direct']),
                    ('I',B-A,[-v for v in reversed(a['order_limits'])]),
                    ('S',a['N']-a['G'],limits['G']),('C',a['N']-a['C'],limits['C3'])]:
            result[law+'.'+name]=dict(estimate=value,low=interval[0],high=interval[1])
    for name,key in [('S','G'),('C','C3'),('B','direct')]:
        v=result['O.'+name]['estimate']-result['L.'+name]['estimate']
        low,high=risks['limits']['change'][key]
        result['delta.'+name]=dict(estimate=v,low=low,high=high)
    result['c3_ratio']=dict(estimate=result['delta.C']['estimate']/result['delta.S']['estimate'])
    return result


def joint(us):
    names,mu,V=(us[k] for k in ('names','mu','V'))
    risks=Risks(names,mu,V)
    # Symmetric pivoted Schur complements also admit singular design matrices.
    M=[list(r) for r in V]
    while M:
        j=max(range(len(M)),key=lambda i:M[i][i])
        d=M[j][j]
        if d<=1e-15:
            if max(abs(x) for r in M for x in r)>1e-15:
                raise ValueError('indefinite covariance')
            break
        rest=[i for i in range(len(M)) if i!=j]
        M=[[M[i][k]-M[i][j]*M[j][k]/d for k in rest] for i in rest]
    a={'N':1,'G':-1}
    s={'Ns':1,'Gs':-1}
    w=dict(a,Ns=-1,Gs=1)
    var=risks.cov(w,w)
    if var < -1e-15 or abs(var-(risks.cov(a,a)+risks.cov(s,s)-2*risks.cov(a,s)))>1e-15:
        raise ValueError('paired variance')
    aligned,shifted=[math.fsum(risks.risk[k]*v for k,v in leg.items()) for leg in (a,s)]
    diff=aligned-shifted
    se=math.sqrt(max(0,var))
    return dict(aligned=dict(estimate=aligned),shifted=dict(estimate=shifted),
                diff=dict(estimate=diff,low=diff-3*se,high=diff+3*se),diff_se=dict(estimate=se))


def menu(data):
    result={}
    for panel in ('21','19'):
        a=data[panel]
        values=dict(zip(a['names'],a['mu'],strict=True))
        if len(values)!=len(a['names']):
            raise ValueError('repeated coordinate')
        minima={}
        for arm in ('N','C','G'):
            pool={f:values[f+'_'+arm] for f in MENU}
            if not all(math.isfinite(x) and x>0 for x in pool.values()):
                raise ValueError('invalid risk')
            minima[arm]=v=min(pool.values())
            result[panel+'.min.'+arm]=dict(estimate=v,winners='|'.join(f for f,x in pool.items() if x==v))
        for mode,loss in [('fixed',values['pinMean_G']),('best',minima['G'])]:
            for arm in ('N','C'):
                den=minima[arm]
                result[panel+'.'+mode+'.'+arm]=dict(estimate=100*(1-loss/den),risk=loss,den=den)
    return result


def selection(savings,screen,rule):
    """Reader-supplied equal-weight cells, with True indicating edit."""
    n=len(savings)
    if not n or len(screen)!=n or len(rule)!=n or any(type(x)!=bool for x in [*screen,*rule]):
        raise ValueError('unmatched choices')
    return [math.fsum(v*(int(a)-int(b)) for v,a,b in zip(savings,screen,r))/n
            for r in ([False]*n,[True]*n,rule)]


def chart(rows,path,n,mobile):
    width=360 if mobile else 880
    start=18 if mobile else 270
    end=width-22
    step=77 if mobile else 63
    height=6*step+154
    keys=[l+'.'+k for l in 'LO' for k in 'ABI']
    span=1.09*max(abs(rows[k][f]) for k in keys for f in ('low','high'))
    span=span or .001
    def x(v):
        return (start+end)/2+(end-start)*v/(2*span)
    plot=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
          '<title id="title">Changing companion odds at two coefficient totals</title>',
          '<desc id="desc">Single pinball times 1000. Positive favors doubled odds for A and B. I is B minus A.</desc>',
          '<rect width="100%" height="100%" fill="white"/>',
          '<g font-family="Arial, sans-serif" fill="#16293d">']
    def text(x,y,s,size=15,weight=400):
        plot.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}">{s}</text>')
    text(15,27,'Matched risks  /  '+format(n,',')+' paired roots',19,700)
    text(15,51,'Single pinball × 1,000   ·   Marginal 95% limits',14)
    zero=x(0)
    if not mobile:
        plot.append(f'<path d="M{zero} 68 V{height-68}" stroke="#728398" stroke-dasharray="4 4"/>')
    for i,k in enumerate(keys):
        law,op=k.split('.')
        a=rows[k]
        v,l,h=[a[f] for f in ('estimate','low','high')]
        y=103+i*step
        label=dict(A='A = N − W',B='B = C3 − G',I='I = B − A')[op]
        c='#00695b' if law=='L' else '#824019'
        if mobile:
            plot.append(f'<path d="M{zero} {y-10} v49" stroke="#728398" stroke-dasharray="4 4"/>')
        text(15,y-16,law+' · '+label,16,700)
        text(143 if mobile else 15,y-16 if mobile else y+6,f'{v*1000:+.3f}  [{l*1000:+.3f}, {h*1000:+.3f}]',14)
        plot.append(f'<path d="M{x(l)} {y} H{x(h)} M{x(l)} {y-6} v12 M{x(h)} {y-6} v12" stroke="{c}" stroke-width="2.5"/>')
        if law=='L':
            plot.append(f'<circle cx="{x(v)}" cy="{y}" r="6" fill="{c}"/>')
        else:
            plot.append(f'<rect x="{x(v)-6}" y="{y-6}" width="12" height="12" fill="{c}"/>')
    text(zero-4,height-53,'0')
    text(15,height-31,'L  No recurrence   |   O  Recurrence',15,700)
    text(15,height-10,'For A and B, positive favors doubled odds.',14)
    path.write_text(''.join(plot)+'</g></svg>\n',encoding='utf8',newline='\n')


def main():
    def read(name):
        return json.loads((ROOT/'data'/(name+'.json')).read_bytes())
    build=ROOT/'build'
    build.mkdir(exist_ok=True)
    matched=effects(read('matched'))
    with (build/'diagnostics-v1.csv').open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames='id estimate low high unit den risk winners'.split(),lineterminator='\n')
        writer.writeheader()
        for prefix,rows in [('matched',matched),('us',joint(read('us'))),('de',menu(read('germany')))]:
            for k,row in rows.items():
                unit=('fraction' if k=='c3_ratio' else 'single') if prefix=='matched' else (
                    'percent' if 'den' in row else 'scaled_twice')
                writer.writerow(dict(id=prefix+'.'+k,unit=unit,**row))
    for small in (False,True):
        chart(matched,build/('odds-mobile.svg' if small else 'odds.svg'),512,small)


if __name__=='__main__':
    main()
