# Working with your own aligned records

To compare forecasts fairly, give each procedure the same eligible forecast origins, labels and adjustment features. These routines score and adjust predictions that you supply as Python objects. [The fixture](../tests/fixture.py) is invented. The historical weather observations, phase joins, sampling ledger and forecasts are absent. The checks below exercise scoring and fitting after alignment. They cannot validate how a caller selected origins or generated predictions.

## Minimal replay

From the project root, run these statements in Python.

```python
from tests.fixture import synthetic, panel
from intervention.records import baselines, score, paired_panel
from intervention.paired import Risks

fit, issue = synthetic()
q = baselines(fit, issue)["cal"]
print(score(issue.labels, q, twice=True, scale=issue.scale))
moments = paired_panel(*panel())
print(Risks(**moments).contrast({"N": 1, "G": -1}, 3, "N"))
```

Each `Origin(site, time, last, labels, scale)` has a nonempty string key, a timezone-aware UTC datetime at 00, 08 or 16, a measured last target, eight finite labels ordered T+1 through T+8, and a positive station scale. Time denotes issue, including the last observed hour T. Supply the complete frame as a dictionary from `(site, year, month)` to eligible count M, including each expected cell. Supply procedure names and an iterable of `(site, time, procedure, grid)`. Every key needs exactly one forecast for every requested procedure, with no extras. Each grid is eight lists of nine deciles. For already inverse-transformed 32 × 21 output, `select_deciles` selects zero-based indices 2, 4, …, 18 before sorting within each of the first eight leads.

`score` takes the arithmetic mean of (y−q)(τ−1[y<q]) over 8 × 9 terms and applies the requested multiplier and scale once. Use `twice=False` with unit scale for synthetic single pinball. The weather panel uses twice pinball. Sorting applies to these issued and matched quantiles. Do not feed unsorted displacement hybrids to this scorer.

`baselines` requires 32 distinct earlier issues for the same station and scale, with every earlier final label strictly before the new issue. The caller must enforce the actual phase windows. The point baseline repeats the measured last target. Averaging twice pinball then gives absolute error. Climate uses earlier labels by lead. Calibrated persistence adds deciles of earlier label minus its own measured last value to the new last observation. Both interpolate adjacent ordered values at zero-based index 31τ. Keep the baseline's measured last value separate from the model's FP32 history.

## Joint sampling calculation

`paired_panel` forms the full loss vector per issue before averaging. Default `weighting="equal"` assigns equal mass to station-month cells. `"selected"` uses sampled counts, `"eligible"` uses frame counts. `scaling="winter"` uses the supplied positive interdecile range, `"floor"` floors it at one, and `"degree"` omits division. Keep all fitted maps unchanged during rescoring. With normalized weights w, n sampled and M eligible, covariance sums w²(1/n−1/M) times each cell's sample covariance with divisor n−1. Census cells contribute zero. Noncensus singletons cannot estimate variance. The routine returns moments only. The caller must check concentration before making directional claims about a new panel.

To compare fixed and refitted forecasts on a reduced panel, use the same later observations and include both sets of predictions as distinct arms in **one** call. Their cross-products are essential. Comparing separate marginal intervals cannot recover the interval for the change.

## Matched fitting

Fit separately for every arm and lead. Each row for `fit_lead` is `(deciles, last, history_mean, scale, label)`. Supply only eligible earlier rows, one per origin, using the same keys for all procedures. Use the model's stored target values for last and the 512-hour average. The lower-level solver accepts numeric rows and cannot check dates. For the historical design, eight earlier origins per station-month give equal weights.

```python
from intervention.fit import fit_lead
from intervention.adjust import apply_map

# A separate invented one-lead illustration
training = [([i+j/4 for j in range(-4, 5)], i-i%3, i+i%5, 2, i+0.2*(i%4))
            for i in range(32)]
locations, width = fit_lead(training)
print(apply_map(list(range(9)), 3, 5, 2, locations["pinMean"], width))
```

Write m for the sorted median, x for the last target, s for scale. Fit (y−m)/s against (1,(m−x)/s) by least squares. For residual r and offset w = (q−m)/s, find a nonnegative λ minimizing pinball at r−λw. Use the right derivative at zero, bracket by doubling up to 2²⁰, then bisect 52 times. Keep λ for both location objectives and both feature sets. The extra feature is (mean−m)/s. For smooth fitting minimize the sum of √(e²+0.001²)+(1−2τ)e with e = Xβ+λw−(y−m)/s, starting at LS in orthonormal coordinates. Output m+s(Xβ+λw). Evaluate with unsmoothed loss.

The standalone solver uses reorthogonalized QR and inverse BFGS with backtracking, 200 iterations, gradient target 10⁻⁷ and acceptance below 10⁻⁵. Line search and floating point details can differ from the historical optimizer. It is tested on artificial cases only. The aggregate command requires no refit. The alternative 24-hour control replaces the history mean with the target at T−24. The reported pooled rule adds (b₀+b₂t)(mean−m)+(b₁+b₃t)(q−m) to q with t=(h−1)/31, then sorts. The joint alternative uses lead-specific location and width fitted together. Those bounded penalized fits and the transferred coefficients are represented only by their risk summaries.

## Reconstructing the weather inputs

The German design uses 10 cm soil temperature as target, 5 cm temperature and solar radiation as companions. Sum six ten-minute global energies in J/cm² ending at the UTC hour and multiply by 10,000/3,600 to get W/m². Require complete solar coverage, observed soil endpoints, at least 502 of 512 soil hours, interior gaps at most three hours and all labels. Interpolate only inside the available history. Exclude missing, sentinel and invalid values. The recorded valid quality levels were 1 or 3 for soil and 3 for solar. The site scale is the unfloored January–February 2026 target P90 minus P10.

The study records date the retrospective protocol to 20 December 2026, before sampling. The team reports completing the original forecasts, fitted adjustments and fits omitting one training month at a time before extracting evaluation labels for scoring. This is a recorded sequence of work without public preregistration. Aggregates alone cannot verify the chronology.

Fit in March–June, leave July out and evaluate August–November. At 00, 08 and 16 UTC the two four-month periods cover 244 days and 21 stations, giving 15,372 grid times. Boundary checks exclude 42, solar coverage excludes 1,728 and six lack labels. Eight fitting occasions per station-month give 672 fitting occasions. The last possible fitting label is 30 June at 16 UTC and the first possible later history begins 10 July at 17 UTC. At evaluation take a census below 1 °C scale and up to 36 eligible origins per cell elsewhere. Counts 793, 851, 870 and 839 give 3,353 later issues. The 21 sites come from 170 intersecting identifiers after 134 coverage and 15 continuity exclusions. The two omitted ranges are 0.2 and 0.5 °C. Removing them changes the target population. Nothing here reconstructs those historical choices from station data.

## US station inputs

Use [USCRN Hourly02](../THIRD_PARTY.md) fields 35, 21 and 14 for 10 cm soil temperature, surface temperature and solar radiation. Treat target readings at or below −99, companion sentinels and nonzero companion flags as invalid. Require observed endpoints, at most 2% missing per channel in 512 hours, no gap longer than three hours and all eight hourly labels. Interpolate only inside the available history. The station scale uses the year ending 16 October 2026 at 00 UTC.

The seasonal comparison sampled 12 eligible origins without replacement in each of 332 station-season strata. Origins ran from 19 December 2025 at 08 UTC through 15 October 2026 at 16 UTC. The shifted comparison delays companions by 28 days. Keep the paired risks together within stratum and weight the strata equally.

In the separate fitting study, 647 origins through 10 November 2026 at 08 UTC supplied the fit. Seven intervening origins allowed the labels to mature. The 620 later origins from 11 November through 7 December have equal weights. The 364-day shift uses a smaller shared sample of 635 fit and 591 evaluation origins. See [US results and output keys](studies.md#us-weather-and-resampling). Reconstructing the exact samples would require the original station records and selections.
