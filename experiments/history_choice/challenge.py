"""Manufactured challenges for the optional decision analysis. CPU only."""
import itertools
import math
import unittest
from . import selector as sc, diagnostics, limits as l, moments as m, wire, issue
import numpy as np


def ideal(a, b):
    a, b = np.array(a), np.array(b)
    return [(.5*a[:j].max()+.5*b[:j].max()-.5*(a+b)[:j].max()) for j in (2,3,4)]


class Challenge(unittest.TestCase):
    def test_examples(self):
        for a,b,want in [
                ([0,1,-1,0],[0,-1,1,0],[.5,1,1]), ([0,1,-1,1],[0,-1,1,1],[.5,1,0]),
                ([0,-1,-1,1],[0,-1,-1,-1],[0,0,.5]), ([0,1,1,0],[0,-1,1,0],[.5,0,0]),
                ([0,-1,1,0],[0,-1,-1,0],[0,.5,.5]), ([0,1,0,1],[0,1,0,1],[0,0,0]),
                ([0,0,0,0],[0,0,0,0],[0,0,0]), ([0,.5,0,0],[0,1,0,0],[0,0,0])]:
            self.assertEqual(ideal(a,b),want)
        a = np.array([[0, -1, -1, w] for w in (-1,1)], float)
        k = []
        swap = []
        for i,j in itertools.product(range(2),repeat=2):
            x = a[[i,j]]
            k.append(x.max(1).mean()-x.mean(0).max())
            order = x.argmax(1)
            swap.append((m.pick(x,order)-m.pick(x,order[::-1])).mean())
        self.assertEqual((np.mean(k),np.mean(swap)),(.25,.5))
        self.assertEqual(a.max(1).mean()-a.mean(0).max(),.5)
        self.assertEqual(a[:,:2].max(1).mean(),0.)
        # A constant winner can improve on a weak short choice with no new ideal value.
        self.assertGreater(a[:, 0].mean(),a[:, 1].mean())
        self.assertEqual(ideal(a[0],a[0]),[0.,0.,0.])

    def test_law(self):
        diagnostics.run()
        x=issue.fixture(8)
        blob=wire.pack(x)
        self.assertTrue(np.array_equal(x,wire.unpack(blob)))
        self.assertRaises(ValueError,wire.unpack,blob[:-1])
        x[[0,1],2] = x[[1,0],2]
        self.assertRaises(ValueError,wire.pack,x)
        x=issue.fixture(8)
        x[0,1,-513,0] += 1
        self.assertRaises(ValueError,wire.pack,x)
        self.assertRaises(ValueError,sc.prepare,x)

    def test_w(self):
        gen=np.random.default_rng(3494)
        scores=gen.normal(size=(500,3))
        scores[:3]=[[500,0,0],[-500,0,0],[0,-np.inf,-np.inf]]
        vals=gen.normal(size=(500,3,5))
        vals[3,1:]=0
        def weight(t):
            e=np.exp(t-t.max(1,keepdims=True))
            return e/e.sum(1,keepdims=True)
        a=weight(scores)
        w=weight(scores+[0.,math.log(2),math.log(2)])
        z=(a[...,None]*vals).sum(1)
        c=(a[:,1:,None]*vals[:,1:]).sum(1)
        g=z+c
        denom=2-a[:,:1]
        normalized=(w[...,None]*vals).sum(1)
        m.same(normalized,g/denom)
        m.same(g-denom*z,denom*(normalized-z))
        m.same(w[2],np.array([1.,0.,0.]))
        m.same(g[3],z[3])

    def test_tails(self):
        l.allocation()
        for v in l.LAMBDAS:
            x=np.linspace(-1,1,10001)
            self.assertGreaterEqual((np.log1p(v*x)-v*x-(math.log1p(-v)+v)*x*x).min(),-1e-14)
        for t in (80,400,16000):
            for x in (0.,.1,.7,1.):
                left,right=[l.kl(x,18432,t,k) for k in (False,True)]
                self.assertTrue(0<=left<=x<=right<=1)
                for q in (left,right):
                    if 0<q<1:
                        div=sum(p*math.log(p/s) for p,s in [(x,q),(1-x,1-q)] if p)
                        self.assertAlmostEqual(div*18432,math.log(t),places=7)
        for limit in (800,4000,1600,120000):
            for x in (-1.,-.9,0.,.5,1.):
                n=9216
                low=l.lower(n,n*x,n*x*x,limit)
                self.assertLessEqual(low,x)
                if low>-1:
                    self.assertGreaterEqual(l.log_e(n,n*x,n*x*x,low),math.log(limit)-1e-10)
                    self.assertLess(l.log_e(n,n*x,n*x*x,low+1e-9),math.log(limit))
        self.assertRaises(ValueError,l.lower,2,2,0,800)
        self.assertRaises(ValueError,l.lower,1,float("nan"),1,800)
        self.assertRaises(ValueError,l.interval,.1,.0)
        self.assertLess(l.lower(9216,1,1,120000),0)
        self.assertLess(l.lower(9216,0,0,1600),0)

    def test_eligibility(self):
        x=issue.fixture(16).reshape(-1,2048,3)
        f=sc.features(x)
        for k,t in enumerate(sc.WIDTH):
            y=x.copy()
            y[:,:2048-t]+=4
            self.assertTrue(np.array_equal(sc.features(y[:,-t:]),sc.visible(f,k)))
            m.same(sc.features(x[::-1])[:, :66],f[::-1,:66])
        self.assertRaises(ValueError,sc.features,np.concatenate([x,x[:,:,:1]],2))
        v=x[0].astype(float)
        m.same(v[-16:].ravel(),f[0,:48])
        u=v[:128,0]-v[:128,0].mean()
        l.close(u[8:]@u[:-8]/120,f[0,69])
        y,w,z=(v[-512:]-v[-512:].mean(0)).T
        l.close(y[8:]@w[:-8]/504,f[0,157])
        l.close(y[16:]@z[:-16]/496,f[0,158])
        self.assertGreater(abs(y[15:]@z[:-15]/497-f[0,158]),1e-6)
        for width, start in enumerate((139,159,179,199)):
            l.close(v[1536-512*width:2048-512*width,0].mean(), f[0,start])
        h=np.zeros((4,2048,3))
        self.assertFalse(sc.features(h)[:,66].any())
        h[:,1024:1536,0]=1
        self.assertTrue(sc.features(h)[:,66].all())

    def test_linear(self):
        x=sc.prepare(issue.fixture(16))
        rng=np.random.default_rng(77)
        z=rng.uniform(-.01,.01,size=(16,3,3))
        x[:,:2,66]=np.arange(16)[:,None]%2
        y,_=sc.primary(x,z,x)
        order=[1,0,2]
        swap,_=sc.primary(x[:,order],z[:,order],x)
        m.same(y,swap)
        wrong,_=sc.primary(x[:,order],z,x)
        self.assertGreater(abs(y-wrong).max(),1e-8)
        h=x.copy()
        h[:,1,67:139]=h[:,0,67:139]
        equal,_=sc.primary(h,z,x)
        m.same(equal[:,1],equal[:,2])
        y,state=sc.primary(np.zeros_like(x),np.zeros_like(z),x)
        self.assertTrue((y==0).all() and state['classes'][1]['rows']==0)
        self.assertFalse(sc.choices(sc.native(y))[0].any())
        a=rng.normal(size=(32,8))
        b=rng.normal(size=(32,3))
        weights=rng.choice([.25,.5,1],32)
        fit=sc.ridge(a,b,weights)
        root=np.sqrt(weights[:,None])
        v=np.c_[np.ones(32),a]*root
        mat=np.r_[v,np.c_[np.zeros(8),np.eye(8)*math.sqrt(weights.sum()*.01)]]
        m.same(fit,np.linalg.lstsq(mat,np.r_[b*root,np.zeros((8,3))],rcond=None)[0])
        for t in range(3):
            values,reward,w=sc.examples(x,z,t)
            m.same((reward*w[:,None]).reshape(16,-1,3).sum(1),m.average(z)/.01)
            self.assertEqual(len(values),16*(t+1))

    def test_tree(self):
        x=np.tile(np.arange(512)[:,None],(1,2))
        w=np.ones(512)
        rewards=np.zeros((512,3))
        rewards[:,0]=np.where(x[:,0]<256,1.,-1.)
        tree=sc.policy_tree(x,rewards,w)
        self.assertEqual((tree['column'],tree['threshold']),(0,255.))
        def gain(k):
            pay=np.c_[np.zeros(len(w)),rewards]
            return pay[:k].sum(0).max()+pay[k:].sum(0).max()-pay.sum(0).max()
        self.assertEqual(tree["gain"],max(gain(k) for k in range(128,385,64)))
        values=sc.traverse(tree,x)
        for i,row in enumerate(x):
            node=tree
            while "column" in node:
                node=node["left" if row[node["column"]]<=node["threshold"] else "right"]
            m.same(values[i],np.array(node["values"][1:]))
        self.assertIn("values",sc.policy_tree(x,np.ones_like(rewards),w))
        self.assertIn("values",sc.policy_tree(x*0,rewards,w))

    def test_isolation(self):
        n=144
        values=sc.prepare(issue.fixture(n))
        z=np.zeros((n,3,3))
        z[:,:,0]=np.where(abs(values[:,:,0])>1.,.01,-.01)
        z[:,:,1]=.003
        def direction(features, targets):
            out={}
            sc.fit_fold(features[:128],targets[:128],features[128:],
                        lambda name,scores,state:out.update({name:scores.copy()}))
            return out
        before=direction(values,z)
        z[128:]*=-1
        h=values.copy()
        h[128:,1,67:139]*=-1
        h[128:,1,179:]*=-1
        after=direction(h,z)
        for name,value in before.items():
            same=after[name]
            if name=="primary":
                self.assertTrue(np.array_equal(value[:,:2],same[:,:2]))
                self.assertTrue(np.array_equal(value[:,:,0],same[:,:,0]))
            else:
                self.assertTrue(np.array_equal(value[:,0],same[:,0]))
                if "2048" not in name:
                    self.assertTrue(np.array_equal(value,same))

    def test_pairs(self):
        x=np.array([[[0,.2,-.4,.9],[0,.2,-.3,-1],[0,.3,-.4,.8]]])
        s=np.zeros((1,3),int)
        h=np.ones_like(s)*2
        e=np.ones_like(s)*3
        t=m.paired(x,s,h)
        a=m.paired(x,h,e)
        d=m.paired(x,s,e)
        self.assertTrue(t<0 and t*a<0 and d>0)
        m.same(d,t+a)
        m.same(m.paired(x,h,s),-t)
        m.same(m.paired(x,s,s),np.zeros(1))
        self.assertNotEqual(d[0],x[...,3].mean())
        bad=np.array([.1,.1,-.3])
        self.assertLess(bad.mean(),0)
        self.assertGreater(np.clip(bad,-.01,.01).mean(),0)
        risk=np.zeros((8,3,4))
        actions=np.zeros((8,8,3,3),int)
        gates=np.zeros((8,3),int)
        ids=np.arange(8)
        def run(a,b):
            return m.aggregate(a,b,gates,ids%2,ids//4,ids>0)
        doc=run(risk,actions)
        results=l.infer(doc,8)
        self.assertIsNone(results["selectors"]["512"]["primary"]["fraction"])
        self.assertFalse(results["robustness"]["net"])
        self.assertRaises(ValueError,run,risk[:,:,:3],actions)
        actions[0,2,0,0]=1
        self.assertRaises(ValueError,run,risk,actions)

    def test_tied_constants_unequal_folds(self):
        # The two folds favor opposite edits. Neither can be chosen after seeing the fold.
        ids = np.arange(512)
        fold = ids % 2
        risk = np.full((len(ids), 3, 4), .25)
        risk[ids, :, 1+fold] -= 1/128
        stats = m.aggregate(risk, np.zeros((len(ids),8,3,3), int), np.ones((len(ids),3), bool),
                            fold, ids//2 % 2, ids < 0)
        e = l.infer(stats, len(ids))
        self.assertEqual(e["oracle"]["bounded_leaders"], ["G", "C3"])
        p = e["selectors"]["512"]["primary"]
        pairs = [v["folds"] for v in p["fixed"].values()]
        self.assertEqual(p["lower"], min(sum(x)/2 for x in pairs))
        self.assertGreater(p["lower"], sum(map(min, zip(*pairs)))/2)
        self.assertEqual(p["fraction"], -1.)
        self.assertLess(p["post_hoc_full_capture"]["paired_lower"], 0)

    def test_opportunity(self):
        pay=np.array([[0,1,0,0],[0,0,1,0]]*2)
        best=pay.mean(0).max()
        omega=pay.max(1).mean()-best
        for choice,ratio in (([1,2,1,2],1),([1,1,1,1],0),([0]*4,-1),([1,2,1,0],.5)):
            self.assertEqual(l.ratio(m.pick(pay,np.array(choice)).mean()-best,omega),ratio)
        self.assertIsNone(l.ratio(0.,0.))
        self.assertIsNone(l.capture([0.,1.],[0.,.8],[0.,0.])["capture_band"])
        self.assertIsNone(l.capture([.1,1.],[.2,.9],[0.,.5])["same_fraction"])
        self.assertEqual(l.capture([.5,.5],[.25,.25],[0.,0.])["same_fraction"],[.5,.5])
        self.assertEqual(l.ratio(-.5,.5)*100,-100)
        self.assertRaises(ValueError,l.ratio,.6,.5)
        # Never choose after seeing the state, lead or fold.
        self.assertGreater(pay.max(1).mean(),best)
        self.assertEqual(pay[:1].mean(0).argmax(),1)
        self.assertEqual(pay[1:2].mean(0).argmax(),2)
        self.assertEqual(l.ratio(1e-16,1e-16),1.)
        self.assertNotEqual(np.argmin([.6,.4]),np.argmin(np.array([.6,.4])*[.01,.02]))


if __name__ == "__main__":
    unittest.main()
