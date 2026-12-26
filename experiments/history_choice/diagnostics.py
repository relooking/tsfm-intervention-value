"""CPU-only tests for the reverse Gaussian and the displayed-history bridge."""
import hashlib
import json
import numpy as np
from numpy.polynomial.legendre import leggauss

from . import generate as g


def dense(n, r):
    # Precision of a stationary forward segment in chronological Y, X, Z order.
    mat = np.eye(n*3)
    mat[0, 0] = np.sqrt(1-r*r)
    for k in range(3, 3*n, 3):
        mat[k, k-3:k-1] = -r, -.4
        if k >= 6:
            mat[k, k-4] = -.4
        mat[k] /= np.sqrt(.84 if k == 3 else .68)
    return mat


def compare(r, gen):
    m = 4
    mat = dense(m+3, r)
    p = m*3
    h = mat.T@mat
    cov = np.linalg.inv(h[:p, :p])
    mean = -cov@h[:p, p:]
    def reverse(z, noise):
        edge = .4*(z[3]-r*z[0]-.4*z[1])/.84 + np.sqrt(.68/.84)*noise[0]
        return g.backward(z[0], edge, r, noise[1:].reshape(m, 3)).ravel()
    affine = np.stack([reverse(z, np.zeros(p+1)) for z in np.eye(9)], 1)
    factor = np.stack([reverse(np.zeros(9), v) for v in np.eye(p+1)], 1)
    delta = max(abs(mean-affine).max(), abs(cov-factor@factor.T).max())
    g.check(delta < 5e-13, "conditional Gaussian")
    # Two independent draws at each fixed suffix. Whiten both by the dense reference.
    n = 65536
    z = gen.normal(size=(8, 9))[np.arange(n) % 8]
    e = gen.normal(size=(2, n, p+1))
    v = (z@(affine-mean).T + e@factor.T)@np.linalg.inv(np.linalg.cholesky(cov)).T
    joint = np.hstack(v)
    error = abs(np.cov(joint.T)-np.eye(2*p)).max()
    g.check(error < .04 and abs(joint.mean(0)).max() < 6/np.sqrt(n), "twin residuals")
    g.check(abs((v[0]-v[1]).mean(0)).max() < 6*np.sqrt(2/n), "exchangeability")
    g.check(abs(np.cov(np.hstack([v[0], v[0]]).T)-np.eye(2*p)).max() > .9, "shared noise")
    bad = mat.copy()
    bad[6, 2], bad[6, 5] = 0., bad[6, 2]
    g.check(abs(np.linalg.inv((bad.T@bad)[:p, :p])-cov).max() > .05, "shifted lag")
    for a in (np.zeros((7, 3)), gen.normal(size=(7, 3)), np.full((7, 3), 127.)):
        g.check(np.max(abs(g.whiten(a, r).ravel()-dense(len(a), r)@a.ravel())) < 5e-13, "joint law")
    return dict(matrix_error=delta, twin_error=error, max_mean=abs(joint.mean(0)).max())


def integral(r, tick, order, partial=False):
    """Integrate triangular display kernels over two rows via two low-dimensional factors."""
    u, weights = leggauss(order)
    u = np.r_[(u-1)/2, (u+1)/2]
    w = np.tile(weights/2, 2)*(1-abs(u))
    y = 1.+tick*u[:, None, None]
    x = -.5+tick*u[None, :, None]
    t = 2.+tick*u[None, None, :]
    d = t-r*y-.4*x
    kernel = (w[:, None, None]*w[None, :, None]*w[None, None, :]) * np.exp(
        -.5*((1-r*r)*y*y+x*x+t*t if partial else (1-r*r)*y*y+x*x+d*d/.84))
    return float((kernel*d).sum()/kernel.sum()*.4/.84)


def run():
    gen = np.random.default_rng(8675309)
    report = {}
    for r in (0., .6):
        result = compare(r, gen)
        for step in (g.STEP, .5):
            ref = integral(r, step, 20)
            err = abs(ref-integral(r, step, 12))
            g.check(err < 5e-13, "quadrature")
            seam = .4*(2.-r+.2)/.84
            g.check(abs(ref-seam) > 1e-13, "rounded seam")
            if step == .5:
                g.check(abs(ref-integral(r, step, 20, True)) > .005, "missing second row")
                g.check(abs(ref-integral(.6-r, step, 20)) > .1, "wrong law")
            result[str(step)] = dict(mean=ref, seam_error=ref-seam, quadrature_error=err)
        report[str(r)] = result
    uniform = np.full(65536, -4.25*g.STEP)
    g.check(abs((g.display(uniform, gen)-uniform).mean()) < .012*g.STEP, "rounding")
    seed = hashlib.sha256(b"bridge diagnostic, no study inputs").digest()
    for side in range(2):
        a, trace, _ = g.generate(seed, side, side)
        g.validate(a)
        seq = [g.phase(seed, side, k, side) for k in range(8)]
        for k, (v, _, _) in enumerate(seq):
            g.check(np.array_equal(a[:, k::8], v), "phase packing")
        changed = a.copy()
        changed[2] = a[1]
        g.check(g.digest(changed) != g.digest(a), "copied opposite history")
        tokens = [h for _, t, _ in seq for h in t]
        g.check(len(set(tokens)) == 40 and hashlib.sha256(b"".join(tokens)).hexdigest() == trace,
                "independent posterior streams in fixture")
        tokens[2] = tokens[1]
        g.check(hashlib.sha256(b"".join(tokens)).hexdigest() != trace, "copied posterior")
    return report


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
