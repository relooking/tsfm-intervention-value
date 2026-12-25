"""Small reference implementation of the four matched locations for a single lead."""
from math import fsum, hypot, isfinite, sqrt

from .adjust import features, fit_width
from .records import vector
from .theory import TAUS


def dot(a, b):
    return fsum(x*y for x, y in zip(a, b, strict=True))


def qr(columns):
    """Modified Gram-Schmidt with a second orthogonalization pass."""
    basis, upper = [], []
    for col in columns:
        v = list(col)
        coeff = [0.0]*len(basis)
        for _ in range(2):
            for j, q in enumerate(basis):
                a = dot(q, v)
                coeff[j] += a
                v = [x-a*y for x, y in zip(v, q)]
        norm = sqrt(dot(v, v))
        if norm <= 1e-12*max(1, sqrt(dot(col, col))):
            raise ValueError("Rank-deficient location design")
        upper.append(coeff+[norm])
        basis.append([x/norm for x in v])

    def coefficients(theta):
        beta = list(theta)
        for j in reversed(range(len(beta))):
            beta[j] /= upper[j][j]
            for i in range(j):
                beta[i] -= upper[j][i]*beta[j]
        return beta

    return basis, coefficients


def smooth(rows, target, spread, start):
    """Inverse BFGS in orthonormal coordinates with Armijo backtracking."""
    def evaluate(theta):
        loss, factors = [], []
        for x, t, offsets in zip(rows, target, spread):
            center = dot(x, theta)-t
            derivative = 0.0
            for w, tau in zip(offsets, TAUS):
                e = center+w
                radius = hypot(e, .001)
                loss.append(radius+(1-2*tau)*e)
                derivative += e/radius+1-2*tau
            factors.append(derivative)
        return fsum(loss), [dot(col, factors) for col in zip(*rows)]

    indices = range(len(start))
    H = [[float(i == j) for j in indices] for i in indices]
    theta = start
    value, g = evaluate(theta)
    for _ in range(200):
        if max(map(abs, g)) <= 1e-7:
            break
        direction = [-dot(row, g) for row in H]
        step = 1.0
        while step > 2**-45:
            s = [step*x for x in direction]
            candidate = [x+dx for x, dx in zip(theta, s)]
            trial, grad = evaluate(candidate)
            if trial <= value+1e-4*dot(g, s):
                break
            step /= 2
        else:
            break
        y = [a-b for a, b in zip(grad, g)]
        sy = dot(s, y)
        if sy <= 0:
            break
        Hy = [dot(row, y) for row in H]
        factor = (sy+dot(y, Hy))/sy**2
        H = [[H[i][j]+factor*s[i]*s[j]-(Hy[i]*s[j]+s[i]*Hy[j])/sy
              for j in indices] for i in indices]
        theta, value, g = candidate, trial, grad
    if not all(map(isfinite, theta+g)) or max(map(abs, g)) >= 1e-5:
        raise ValueError("Smooth QR gradient failed acceptance")
    return theta


def fit_lead(training):
    """Rows are (nine deciles, last, history mean, scale, label) from earlier issues."""
    design, target, offsets = [], [], []
    for q, x, mean, scale, y in training:
        vector((y,), 1)
        m, row, w = features(q, x, mean, scale)
        design.append(row)
        target.append((y-m)/scale)
        offsets.append(w)
    if len(target) < 3:
        raise ValueError("Too few fitting cases")
    basis, coefficients = qr(zip(*design))
    ls = [dot(col, target) for col in basis]
    residuals = [y-dot(x, ls[:2]) for x, y in zip(zip(*basis[:2]), target)]
    width = fit_width(residuals, offsets)
    spread = [[width*w for w in row] for row in offsets]
    fits = {}
    for size, suffix in ((2, ""), (3, "Mean")):
        fits["ols"+suffix] = coefficients(ls[:size])
        solution = smooth(list(zip(*basis[:size])), target, spread, ls[:size])
        fits["pin"+suffix] = coefficients(solution)
    return fits, width
