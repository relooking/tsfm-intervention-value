import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import math
try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest('optional fresh analysis needs NumPy')
import bootstrap
from experiments.chronos2_matched import protocol as p, bank, controller, worker, analysis, reader


class Fresh(unittest.TestCase):
    def test_seal_uses_exact_qualification_bytes(self):
        from experiments.chronos2_matched import __main__ as cli
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            report=p.encode(dict(batch=16,source=p.sources(),checks={1:{},4:{},8:{},16:{}}))
            p.atomic(path/'qualification.json',report)
            p.atomic(path/'bank'/'plan.json',p.encode(bank.plan(p.SCOPE,16,dict(qualification=p.digest(report)))))
            p.atomic(path/'forward.json',p.encode([dict(postcheck=True,forwards=9216)]*2))
            with patch('sys.argv',['run','seal','--run',tmp]),patch.object(bank,'seal') as finish,patch('builtins.print'):
                cli.main()
                finish.assert_called_once_with(path/'bank',p.SCOPE)
                (path/'qualification.json').write_bytes(report+b' ')
                with self.assertRaises(ValueError):
                    cli.main()
                finish.assert_called_once()

    def test_batch_neighbors(self):
        class Fixture:
            def predict(self,inputs,law,arm,audit):
                return [dict(loss=float(i[0,-1])) for i in inputs]
        model=Fixture()
        baseline={}
        for size in (1,4,2,8,16):
            candidate,errors=worker.qualify(model,size,baseline)
            self.assertEqual(len(candidate),max(4,size))
            self.assertEqual(errors,[{'loss':0.}]*3)
            self.assertEqual(bank.plan(bank.FIXTURE,size,{})['batch'],size)
        class Leaky(Fixture):
            def predict(self,inputs,law,arm,audit):
                return [dict(loss=float(inputs[-1][0,-1])) for i in inputs]
        with self.assertRaises(ValueError):
            worker.qualify(Leaky(),16,baseline)

    def test_rounding(self):
        for x in (-1.25,1.25):
            rounded=p.display(np.full(4,x/65536),np.arange(4)/4)
            self.assertEqual(rounded.mean(),x/65536)
            self.assertTrue(np.all(abs(rounded*65536-x)<1))

    def test_phases(self):
        self.assertEqual(p.seed(p.DOMAIN),285463845532787703177420026136744167610)
        data={}
        for i in [9215,9216,0,18431]:
            h=p.history(i,worker.SMOKE)
            data[i]=h
            for law in 'LO':
                a=p.context(h,law,2048)
                b=p.context(h,law,512)
                np.testing.assert_array_equal(a[:,-512:],b)
                np.testing.assert_array_equal(b[1:],h[2:,-512:])
                y=p.parents(b)
                for j in range(8):
                    np.testing.assert_array_equal(y[:,j],[a[0,2040+j],a[1,2040+j],a[2,2032+j]])
            x,z,e,v=[p.rng(i,j,worker.SMOKE).standard_normal(n) for j,n in enumerate((2064,2064,2048,8))]
            for t in (0,7,8,15,2047):
                l=.4*(x[t+8]+z[t])+p.SIGMA*e[t]
                self.assertLess(abs(h[0,t]-l),2**-16)
                self.assertLess(abs(h[1,t]-l-.6*(v[t]/.8 if t<8 else h[1,t-8])),2**-15)
        for i in reversed(data):
            np.testing.assert_array_equal(data[i],p.history(i,worker.SMOKE))
        # Phase-aligned moments across nonoverlapping positions and roots.
        rows=np.concatenate([p.history(i,worker.SMOKE) for i in range(64)],axis=1).astype(float)
        self.assertAlmostEqual(rows[1].var(),1/.64,delta=.035)
        for gap,row,expected in [(8,1,.6/.64),(1,1,0),(8,2,.4),(16,3,.4),(8,3,0)]:
            self.assertAlmostEqual(np.mean(rows[1,gap:]*rows[row,:-gap]),expected,delta=.035)

    def test_scores(self):
        q=np.tile(np.linspace(-1,1,9),(8,1))
        parents=np.ones((3,8))
        y=np.linspace(-8,10,36001)
        pdf=np.exp(-.5*((y-1.4)/p.SIGMA)**2)/(np.sqrt(2*np.pi)*p.SIGMA)
        err=y[:,None]-q[0]
        area=(pdf*np.maximum(err*p.TAU,err*(p.TAU-1)).mean(1)).sum()*.0005
        self.assertAlmostEqual(p.score(parents,'O',q),area,7)
        with self.assertRaises(ValueError):
            p.score(parents,'O',q[:,::-1])

    def test_grid(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            meta=bank.plan(bank.FIXTURE,4,{})
            pid=p.digest(p.encode(meta))
            p.atomic(d/'plan.json',p.encode(meta))
            rows=[bank.pack(pid,i,p.digest(p.encode(i)),range(16)) for i in range(p.CHUNK)]
            for bad in (rows[:-1],rows[::-1],rows[:-1]+rows[:1]):
                with self.assertRaises(ValueError):
                    bank.save_chunk(d,0,bad)
            bank.save_chunk(d,0,rows)
            self.assertEqual(len(list(bank.scan(d,0,bank.FIXTURE,True,True))),32)
            with self.assertRaises(ValueError):
                bank.save_chunk(d,0,rows)
            with self.assertRaises(ValueError):
                list(bank.scan(d,0,p.SCOPE,True))
            with self.assertRaises(ValueError):
                list(bank.scan(d,0,bank.FIXTURE))
            f=bank.directories(d,0)
            rows[0][2][0],rows[0][2][1]=rows[0][2][1],rows[0][2][0]
            f.write_bytes(p.encode(rows))
            f.with_suffix('.sha256').write_text(p.filehash(f))
            with self.assertRaises(ValueError):
                list(bank.scan(d,0,bank.FIXTURE,True))
            (d/'duplicate').mkdir()
            with self.assertRaises(ValueError):
                bank.census(d,bank.FIXTURE)
            with self.assertRaises(ValueError):
                p.verify_model(d)
        with self.assertRaises(ValueError):
            reader.groups([0,0,1,1,1,0])

    def test_expanded(self):
        loss=np.random.default_rng(42).random((p.N,16))
        x=bank.contrasts(loss)
        raw=bank.serialize(x)
        np.testing.assert_array_equal(x,bank.check_input(raw,loss))
        for bad in (loss[:-1],np.vstack([loss,loss[0]]),loss[:512],loss[::-1]):
            with self.assertRaises(ValueError):
                bank.check_input(raw,bad)
        for bad in (raw.replace(b'S_L',b'L40'),raw+b'\n',raw+raw):
            with self.assertRaises(ValueError):
                bank.check_input(bad,loss)
        names,z,null=bootstrap.design(bootstrap.MATCHED+['dC'],x)
        np.testing.assert_array_equal(null,[0,-.003785,.003785,0,-.0049635,.0049635,0,0])
        secondary=analysis.secondary(loss)
        np.testing.assert_allclose(secondary['delta.B'],z[:,0]-z[:,8],atol=1e-14)
        for k in ('A','I','N','S','M'):
            np.testing.assert_array_equal(secondary['delta.'+k],secondary['O.'+k]-secondary['L.'+k])
        np.testing.assert_allclose(secondary['delta.I'],secondary['delta.B']-secondary['delta.A'],atol=2e-14)
        a,b=[bootstrap.expand(z,65,2026112709,chunk=k) for k in (32,64)]
        self.assertEqual(a[2],b[2])
        np.testing.assert_allclose(a[1],b[1],atol=1e-14)

    def test_limits(self):
        fn=controller.admission
        self.assertAlmostEqual(fn([30,31],[147456]*2,17500,24,9,180)['seconds'],6078.24)
        for rates,s,d in (([0,31],17000,24),([30,31],3000,25),([5,29],17000,25),([30,31],17000,10)):
            with self.assertRaises(ValueError):
                fn(rates,[147456]*2,s,d,9,180)
        for spec in ['0,H100 PCIe,GPU-1,0x233010de,81559,Disabled,535',
                     '0,NVIDIA H100 80GB HBM3,GPU-1,0x233010de,81559,Enabled,535']:
            with patch('subprocess.check_output',return_value=spec+'\n'+spec):
                with self.assertRaises(ValueError):
                    worker.hardware(0)
