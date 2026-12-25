"""Population calculations and local operations. No checkpoint is loaded."""
from fractions import Fraction
from itertools import product
from math import fsum, isfinite, sqrt
from statistics import NormalDist

NORMAL = NormalDist()
TAUS = tuple(j/10 for j in range(1, 10))


def expected_pinball(q, tau, mu, sigma):
    if not (0 < tau < 1 and sigma > 0 and all(map(isfinite, (mu, q, sigma)))):
        raise ValueError("Invalid normal pinball arguments")
    z = (q-mu)/sigma
    return sigma*NORMAL.pdf(z) + (q-mu)*(NORMAL.cdf(z)-tau)


def oracle():
    k = fsum(NORMAL.pdf(NORMAL.inv_cdf(t)) for t in TAUS)/len(TAUS)
    noise = .68
    return k*sqrt(noise+2*.4**2), k*sqrt(noise)


def linear_reader(loading):
    """Illustration only. The center uses the known own lag plus loading times signal."""
    residual_sd = sqrt(.68 + (1-loading)**2 * 2*.4**2)
    return fsum(expected_pinball(sqrt(.68)*NORMAL.inv_cdf(t), t, 0, residual_sd)
                for t in TAUS)/len(TAUS)


def head_reads(alpha, self_value, companion_sum):
    """One coordinate. companion_sum already includes native attention weights."""
    if not (0 <= alpha <= 1 and all(map(isfinite, (self_value, companion_sum)))):
        raise ValueError("Invalid read")
    if alpha == 1 and companion_sum != 0:
        raise ValueError("No companion mass")
    z = alpha*self_value + companion_sum
    return {"N": z, "G": z+companion_sum, "W": (z+companion_sum)/(2-alpha),
            "C3": (2-alpha)*z}


def restore_past(receiver, donor):
    """Pass only the historical patch keys for the affected query."""
    if (len(receiver) != len(donor) or
            any(not isfinite(x) or x < 0 for v in (receiver, donor) for x in v) or
            not 0 < fsum(donor) <= 1+1e-12 or fsum(receiver) > 1+1e-12):
        raise ValueError("Invalid historical attention weights")
    factor = fsum(receiver)/fsum(donor)
    return [factor*u for u in donor]


def six_states(edit):
    """Exact population LS with intercept and regressors median, d."""
    if edit not in ("N", "G"):
        raise ValueError(edit)
    atoms = [(f, d, f + (Fraction(abs(f), 4) if edit == "N" else Fraction(d, 2)))
             for f, d in product((-1, 0, 1), (-1, 1))]

    def mean(fn):
        return sum(fn(f, d, m) for f, d, m in atoms)/6

    center = mean(lambda f, d, m: m)
    cov = mean(lambda f, d, m: d*m)
    # E[f] = E[d] = E[fd] = 0 and E[d^2] = 1.
    slope = mean(lambda f, d, m: f*m)/(mean(lambda f, d, m: (m-center)**2)-cov**2)
    return dict(slope=slope, intercept=-center*slope, history=-cov*slope,
                issued=mean(lambda f, d, m: abs(f-m)),
                adjusted=mean(lambda f, d, m: abs(f-slope*(m-center-d*cov))))


def theory(add):
    own, full = oracle()
    for key, x in [("own", own), ("full", full), ("gain", own-full)]:
        add("oracle/"+key, x, "single", "analytic")
    for edit in ("N", "G"):
        for name, value in six_states(edit).items():
            unit = "absolute" if name in ("issued", "adjusted") else "coefficient"
            add(f"reader/{edit}/{name}", float(value), unit, "analytic")
    for b in (.5, 1):
        add(f"illustration/loading_{b}", linear_reader(b)-linear_reader(2*b),
            "single", "demo")
