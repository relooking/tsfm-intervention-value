"""Generate the figure and the mobile layout. Requires ReportLab, PyMuPDF and Inter Regular and Bold. Supply the two TTF paths as arguments."""
from pathlib import Path
import sys
import fitz
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
root=Path(__file__).resolve().parent
for face,path in zip(['I','IB'],sys.argv[1:3]):
    pdfmetrics.registerFont(TTFont(face,path))
ink='#132D43'
sub='#3E5364'
teal='#00695E'
accent='#8C4314'
line='#9BAEBA'
bg='#F0F6F6'
def text(x,y,s,n=18,b=False,c=ink,align='left',mw=0):
    face='IB' if b else 'I'
    w=pdfmetrics.stringWidth(s,face,n)
    start=x-(w/2 if align=='center' else w if align=='right' else 0)
    assert start>=0 and start+w<=W and (not mw or w<=mw),(s,w,mw)
    cv.setFont(face,n)
    cv.setFillColor(HexColor(c))
    cv.drawString(start,H-y,s)
def stroke(x,y,x1,y1,w=1.5,c=line):
    cv.setStrokeColor(HexColor(c));cv.setLineWidth(w);cv.line(x,H-y,x1,H-y1)
def arrow(x,y,l):
    stroke(x,y,x,y+l,1.8,sub)
    for k in (-6,6): stroke(x,y+l,x+k,y+l-7,1.8,sub)
def item(x,y,head,lines,w):
    text(x,y,head,20,True,teal,mw=w)
    for k,t in enumerate(lines):
        text(x,y+30+24*k,t,18,False,ink,mw=w)
def chart(y):

    left=30; right=W-30
    cv.setFillColor(HexColor(bg));cv.rect(0,H-y-(388 if mobile else 314),W,388 if mobile else 314,fill=1,stroke=0)
    if mobile:
        text(left,y+36,'Does amplification help?',22,True)
        text(left,y+66,'Chronos-2 on 18,432 paired histories',18)
        top=y+98
    else:
        text(left,y+39,'Does amplification improve the forecast?',23,True)
        text(right,y+38,'Chronos-2   /   18,432 paired histories',17,False,sub,'right')
        top=y+78
    text(left,top,'Loss reduction relative to the original forecast',17,False,sub)
    x0=68 if mobile else 342
    x1=W-70 if mobile else W-95
    pos=lambda v:x0+(v+2.5)*(x1-x0)/6
    ys=[top+66,top+151] if mobile else [top+51,top+118]
    axis=ys[1]+35
    for v in [-2,-1,0,1,2,3]:
        x=pos(v)
        stroke(x,ys[0]-15,x,axis,1.7 if v==0 else .7,sub if v==0 else '#CAD8DC')
        text(x,axis+22,('+' if v>0 else '')+str(v).replace('-','−')+'%',16,v==0,sub,'center')
    for i,(name,g,c) in enumerate([('Without target recurrence',2.75,2.43),('With target recurrence',-1.83,-1.77)]):
        y=ys[i]
        if mobile:
            cv.setFillColor(HexColor(bg));cv.rect(0,H-y+19,W,32,fill=1,stroke=0)
        text(left,y-26 if mobile else y+6,name,18,True,ink)
        for k,(v,col) in enumerate([(g,teal),(c,accent)]):
            dy=y-11+k*23
            stroke(pos(0),dy,pos(v),dy,4,col)
            x=pos(v)
            cv.setFillColor(HexColor(col))
            if k: cv.rect(x-5,H-dy-5,10,10,fill=1,stroke=0)
            else: cv.circle(x,H-dy,5,fill=1,stroke=0)
            text(x+(11 if v>0 else -11),dy+5,('%+.2f%%'%v).replace('-','−'),16,True,col,'left' if v>0 else 'right')
    for i,(t,col) in enumerate([('Companions only',teal),('Whole cross-series output',accent)]):
        x=(42 if mobile else 263)+i*(216 if mobile else 232)
        yy=axis+58
        cv.setFillColor(HexColor(col))
        if i:cv.rect(x-5,H-yy-5,10,10,fill=1,stroke=0)
        else:cv.circle(x,H-yy,5,fill=1,stroke=0)
        text(x+14,yy+6,t,16 if mobile else 17,True,col)
def draw(sm):
    global cv,H,W,mobile
    mobile=sm
    W,H=(546,1000) if sm else (1010,667)
    name='five-questions'+('-mobile' if sm else '')
    path=root/(name+'.pdf')
    cv=Canvas(str(path),pagesize=(W,H),invariant=True)
    cv.setTitle("From predictive information to intervention value")
    cv.setAuthor("Lilian Xu and Bertrand Hassani")
    cv.setFillColor(HexColor('#FFFFFF'));cv.rect(0,0,W,H,fill=1,stroke=0)
    l=24
    r=528
    w=494 if sm else 465
    item(l,33,'Can the same data help twice?', ['In two exploratory samples, Toto forecast','more accurately with a transformed copy','of observations it already had.'],w)
    item(l if sm else r,167 if sm else 33,'Does context change the response?', ['With the recent signal held fixed, Chronos-2','responded more strongly when the earlier','observations retained their seasonal order.'],w)
    if sm:
        stroke(24,132,W-24,132,1)
        arrow(W/2,258,23)
        chart(293)
        arrow(W/2,689,22)
    else:
        stroke(501,14,501,113,1)
        for x in (251,758): arrow(x,127,26)
        chart(165)
        for x in (251,758): arrow(x,489,26)
        stroke(501,538,501,649,1)
    item(l,746 if sm else 550,'Can older history change the choice?', ['With the last 1,024 observations fixed, the','preferred forecast changed in 998 of 4,096','pairs when we redrew the earlier observations.'],w)
    if sm:stroke(24,854,W-24,854,1)
    item(l if sm else r,891 if sm else 550,'Does adjustment change the ranking?', ['At 21 German stations, amplification raised','loss by 2.74% as issued and reduced it by','4.13% after matched adjustment.'],w)
    cv.showPage();cv.save()
    with fitz.open(str(path)) as doc:
        page=doc[0]
        path.with_suffix('.svg').write_text(page.get_svg_image(text_as_path=1),encoding='utf-8')
        page.get_pixmap(matrix=fitz.Matrix(2.5,2.5)).save(str(path.with_suffix('.png')))

for x in [False,True]:draw(x)
