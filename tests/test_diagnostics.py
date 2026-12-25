import json
import math
import unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from statistics import NormalDist

import diagnostics as d
from intervention.theory import six_states, head_reads


class Historical(unittest.TestCase):
    def test_cells(self):
        for a,v,u in product((F(0),F(2,5),F(1)),(-2,1),(-2,1)):
            c=(1-a)*u
            r=head_reads(a,v,c)
            self.assertEqual(r['G']-r['C3'],(2-a)*(r['W']-r['N']))
            self.assertEqual(r['W'],(a*v+2*c)/(2-a))
            if u==v:
                self.assertEqual(r['N'],r['W'])
                self.assertEqual(r['C3'],r['G'])
                self.assertEqual(r['G'],(2-a)*v)
        r=head_reads(F(1,2),1,F(-1,2))
        self.assertNotEqual(abs(r['C3']),abs(r['G']))
        # Positive interaction, both savings negative.
        n,w,c,g=2,5,4,5
        self.assertTrue(n-w<c-g<0)

    def test_signs(self):
        t=d.effects(json.loads((d.ROOT/'data/matched.json').read_bytes()))
        for key,point,low,high in [('L.I',.00365573,.003219,.004086),('O.I',.00305552,.002687,.003429)]:
            self.assertAlmostEqual(t[key]['estimate'],point,8)
            self.assertAlmostEqual(t[key]['low'],low,6)
            self.assertAlmostEqual(t[key]['high'],high,6)
        self.assertLess(t['O.B']['low'],0)
        self.assertGreater(t['L.B']['low'],0)
        self.assertAlmostEqual(t['c3_ratio']['estimate'],.95501,5)
        self.assertAlmostEqual(t['delta.S']['estimate']-t['delta.C']['estimate'],t['delta.B']['estimate'])

    def test_weather(self):
        a=json.loads((d.ROOT/'data/us.json').read_bytes())
        b=d.joint(a)
        self.assertAlmostEqual(b['diff']['estimate'],.00070291802,11)
        self.assertAlmostEqual(b['diff_se']['estimate'],.00005973003,11)
        q=dict(names=a['names'][::-1],mu=a['mu'][::-1],V=[row[::-1] for row in a['V'][::-1]])
        self.assertEqual(b,d.joint(q))
        toy=dict(names=['G','Ns','Gs','N'],mu=[2,2,1,3],V=[[1.]*4 for _ in range(4)])
        self.assertEqual(d.joint(toy)['diff_se']['estimate'],0)
        toy['V']=[[float(i==j) for j in range(4)] for i in range(4)]
        self.assertEqual(d.joint(toy)['diff_se']['estimate'],2)
        toy['V'][0][1]=toy['V'][1][0]=toy['V'][1][2]=toy['V'][2][1]=.9
        with self.assertRaises(ValueError):
            d.joint(toy)

    def test_choices(self):
        m=d.menu(json.loads((d.ROOT/'data/germany.json').read_bytes()))
        for panel,fixed,best in [('21',.263,.777),('19',.061,1.309)]:
            self.assertAlmostEqual(m[panel+'.fixed.C']['estimate'],fixed,3)
            self.assertAlmostEqual(m[panel+'.best.C']['estimate'],best,3)
            self.assertEqual(m[panel+'.best.C']['den'],m[panel+'.min.C']['estimate'])
        names=[a+'_'+b for a in (*d.MENU,'US') for b in 'NGC']
        toy=dict(names=names,mu=[2]*27+[1]*3)
        v=d.menu({'21':toy,'19':toy,'refit':{}})
        self.assertEqual(len(v['19.min.G']['winners'].split('|')),9)
        self.assertEqual(v['21.min.N']['estimate'],2)
        self.assertEqual(d.selection([2,-1],[True,False],[False,True]),[1,.5,1.5])

    def test_six(self):
        states=[(f,s,F(f)+F(s,2)) for f,s in product((-1,0,1),(-1,1))]
        self.assertEqual([f for f,s,m in states if m==F(1,2)],[0,1])
        self.assertTrue(all(m-s*F(1,2)==f for f,s,m in states))
        for arm,b,c,d0 in [('G',1,0,F(-1,2)),('N',F(48,49),F(-8,49),0)]:
            errors=[]
            for f,s,m in states:
                x=m if arm=='G' else f+F(abs(f),4)
                errors.append((f-b*x-c-d0*s,x,s))
            for j in (0,1,2):
                self.assertEqual(sum(r*(1,x,s)[j] for r,x,s in errors),0)
            self.assertEqual(six_states(arm)['adjusted'],sum(abs(r) for r,x,s in errors)/6)

    def test_moments(self):
        def check(distributions):
            m=v=k=F(0)
            for dist in distributions:
                a=sum(x*p for x,p in dist if x>0)
                b=sum(-x*p for x,p in dist if x<0)
                ek=sum(min(abs(x),abs(y))*p*q/2 for (x,p),(y,q) in product(dist,repeat=2) if x*y<0)
                self.assertLessEqual(ek,a*b/(a+b) if a+b else 0)
                m+=a+b
                v+=min(a,b)
                k+=ek
            self.assertLessEqual(k,v*(1-v/m) if m else 0)
            return k,v*(1-v/m) if m else 0
        check([[(0,F(1))],[(3,F(1,3)),(-1,F(2,3))],[(1,F(1,2)),(-2,F(1,2))]])
        for i in range(6):
            r=F(i,10)
            k,b=check([[(2,r),(-2,1-r)]])
            self.assertEqual(k,b)
        self.assertGreater(F(1,2),F(1,4))  # forced +/-1 vs IID signs at equal odds

    def test_display(self):
        y,step=1,.5
        def triangular(sd):
            dist=NormalDist(0,sd)
            return sum(dist.pdf(y+step*j/2000)*(1-abs(j)/2000) for j in range(-2000,2001))
        discrepancy=abs(math.log(triangular(1)/triangular(1.25))-math.log(1.25)+.18*y*y)
        self.assertGreater(discrepancy,1e-5)
        self.assertLess(discrepancy,.18*(2*step*abs(y)+step**2))
