"""Deterministic invented temperatures. Arbitrary names and UTC dates."""
from datetime import datetime, timedelta, timezone

from intervention.records import Origin


def synthetic():
    start = datetime(2000, 3, 1, tzinfo=timezone.utc)
    fit = [Origin("A", start+timedelta(days=i), i, (2*i,)*8, 2) for i in range(32)]
    test = Origin("A", start.replace(month=8), 5, (8,)*8, 2)
    return fit, test


def point(x):
    return [[x]*9 for _ in range(8)]


def panel():
    _, o = synthetic()
    origins, forecasts = [], []
    for i, err in enumerate([1, 3, 4, 6, 8]):
        date = o.time.replace(month=8 if i < 2 else 9, day=i+1)
        origins.append(Origin(o.site, date, o.last, o.labels, o.scale))
        for arm, value in [("N", 8+err), ("G", 8+err/2)]:
            forecasts.append((o.site, date, arm, point(value)))
    return origins, forecasts, ["N", "G"], {origins[0].cell: 4, origins[-1].cell: 3}
