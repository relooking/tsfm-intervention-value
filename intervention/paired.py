"""Linear contrasts of joint risk estimates and bounded Fieller intervals."""
from math import copysign, fsum, isfinite, sqrt
from sys import float_info


class Risks:
    def __init__(self, names, mu, V):
        n = len(names)
        if not n or len(set(names)) != n or len(mu) != n or len(V) != n:
            raise ValueError("Missing or repeated risk columns")
        if not all(isfinite(x) and x > 0 for x in mu):
            raise ValueError("Positive finite risks required")
        if any(len(row) != n or not all(map(isfinite, row)) for row in V):
            raise ValueError("Invalid joint covariance")
        for i in range(n):
            if V[i][i] < 0:
                raise ValueError("Negative variance")
            for j in range(i):
                if (abs(V[i][j] - V[j][i]) > 1e-15 or
                        abs(V[i][j]) > sqrt(V[i][i] * V[j][j]) + 1e-15):
                    raise ValueError("Inconsistent paired covariance")
        self.risk = dict(zip(names, mu))
        self.V = {a: dict(zip(names, row)) for a, row in zip(names, V)}

    def cov(self, x, y):
        return fsum(u * v * self.V[a][b] for a, u in x.items() for b, v in y.items())

    def contrast(self, weights, z, denominator=""):
        if not weights or not isfinite(z) or z <= 0 or not all(map(isfinite, weights.values())):
            raise ValueError("Check weights and critical value")
        x = fsum(v * self.risk[k] for k, v in weights.items())
        vx = self.cov(weights, weights)
        if vx <= 0 or not isfinite(vx):
            raise ValueError("Nonpositive or invalid variance, withhold inference")
        se = sqrt(vx)
        out = dict(estimate=x, se=se, low=x-z*se, high=x+z*se)
        if not denominator:
            return out
        y = self.risk[denominator]
        vy = self.V[denominator][denominator]
        xy = self.cov(weights, {denominator: 1})
        if y-z*sqrt(vy) <= sqrt(float_info.epsilon)*y:
            raise ValueError("Fieller denominator too near zero")
        a, b, c = y*y-z*z*vy, x*y-z*z*xy, x*x-z*z*vx
        if weights == {denominator: 1}:
            lo = hi = 1.0
        else:
            # One root avoids subtraction, the other follows from their product.
            disc = b*b-a*c
            if disc < 0:
                raise ValueError("No real ratio interval")
            t = b + copysign(sqrt(disc), b)
            lo, hi = sorted((t/a, c/t)) if t else (0.0, 0.0)
            if not lo <= x/y <= hi or not all(map(isfinite, (lo, hi))):
                raise ValueError("Unstable Fieller interval")
        return dict(out, reference=denominator, den=y, pct=100*x/y,
                    pct_low=100*lo, pct_high=100*hi)


def holm(probabilities):
    """Adjust a complete family and restore input order."""
    values = list(probabilities)
    if not values or not all(0 <= p <= 1 for p in values):
        raise ValueError("Expected probabilities in [0,1]")
    adjusted = [0] * len(values)
    last = 0
    for rank, i in enumerate(sorted(range(len(values)), key=values.__getitem__)):
        last = max(last, min(1, (len(values)-rank)*values[i]))
        adjusted[i] = last
    return adjusted
