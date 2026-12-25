"""Matched output maps, one arm and one lead at a time."""
from math import fsum, isfinite

from .records import vector
from .theory import TAUS


def features(deciles, last, history_mean, scale):
    q = sorted(vector(deciles, 9))
    vector((last, history_mean, scale), 3)
    if scale <= 0:
        raise ValueError("Expected a positive station scale")
    m = q[4]
    return m, (1, (m-last)/scale, (history_mean-m)/scale), [(x-m)/scale for x in q]


def apply_map(deciles, last, history_mean, scale, beta, width):
    m, design, offsets = features(deciles, last, history_mean, scale)
    if len(beta) not in (2, 3) or width < 0 or not isfinite(width):
        raise ValueError("Invalid location or width")
    shift = fsum(x*b for x, b in zip(design, vector(beta, len(beta))))
    return [m+scale*(shift+width*w) for w in offsets]


def fit_width(residuals, offsets):
    """Right derivative of twice pinball with location fixed at no-mean LS."""
    if not residuals or len(residuals) != len(offsets):
        raise ValueError("Missing or unpaired LS residuals")
    vector(residuals, len(residuals))
    for row in offsets:
        vector(row, 9)
        if row[4] != 0 or list(row) != sorted(row):
            raise ValueError("Offsets must be sorted and median-centered")

    def derivative(width):
        return fsum(w*(1-2*t)+(abs(w) if width*w == r else w if width*w > r else -w)
                    for r, row in zip(residuals, offsets) for w, t in zip(row, TAUS))

    if derivative(0) >= 0:
        return 0.0
    lo, hi = 0, 1
    while derivative(hi) < 0:
        if hi >= 2**20:
            raise ValueError("Could not bracket width")
        hi *= 2
    for _ in range(52):
        mid = (lo+hi)/2
        if derivative(mid) < 0:
            lo = mid
        else:
            hi = mid
    return hi
