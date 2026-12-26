# What can the oldest observations change?

[Study guide](studies.md#history-future-and-decision-memory) · [Decision bounds](controls.md#other-checks) · [Reproduction commands](#checking-the-calculation)

A forecaster and a person choosing between forecasts face different information limits. Here both forecasts use 2,048 observations. The person choosing between them sees only the most recent 1,024. Imagine two plausible beginnings for the same visible history. When the best action differs, the chooser cannot always get it right. The size of the loss matters as much as the frequency.

## The exploratory comparison

On each of 4,096 historical draws the two beginnings came from the **same older law**, conditional on the same displayed ending. Both members used the same last 512 rows for normalization. The chooser could see neither the law label nor the forecasts. Positive savings mean a lower expected single-pinball loss than the unmodified forecast N.

| Older law | Pairs | N or G changed rank | N or C3 changed rank | Mean K for G |
| --- | ---: | ---: | ---: | ---: |
| L | 2,048 | 465 | 356 | 0.00030303 |
| O | 2,048 | 533 | 475 | 0.00031341 |
| Equal mixture | 4,096 | 998 | 831 | 0.00030822 |

The native target predictions changed in all 4,096 comparisons. Neither edit had a zero saving in either member. For G, the mean change in **unclipped saving**, redraw minus original, was −0.00003767 (stratified standard error 0.00013684). Each stratum contributes one quarter of its sample variance divided by 2,048 to the variance of that mean. A small average change can coexist with costly switches in both directions.

The separate **forced** comparison changed the older law and the first 1,536 rows. Only the last 512 stayed fixed. Each forecast used its own full-history normalization. There were 1,445 G switches, of which 1,122 had absolute savings of at least 0.001 in both directions. These members lack the conditional independence required below. The historical planning study failed its original primary criteria. The redraw finding remains exploratory.

## From a switch to a cost

First average the expected losses over eight leads and nine deciles. Then clip each complete saving N minus G separately to ±0.010. For the two resulting numbers x and y, the cost statistic is

$$K=\frac{|x|+|y|-|x+y|}{4}.$$

On opposite signs this is half the smaller absolute saving. On agreement or a tie it is zero. For example, +0.002 and −0.030 become +0.002 and −0.010, contributing 0.001. Always use the full number of pairs as the denominator.

The original four one-sided confidence calculations used the same normalization. Let ℓ(x,h) = (|x|−hx)/2, with h = +1 choosing G, −1 choosing N and zero splitting a tie evenly. The proxies infer the older law from a likelihood contrast in the observed window, with L mapped to +1. The 528-row proxy uses the 16 rows immediately before the recent block. The 1,024-row proxy uses the preceding 512. The common-donor originals under L and O have clipped gaps l and o. x is the assigned original and y its redraw.

| Direction and window | Per-root observation | Mean | One-sided endpoint |
| --- | --- | ---: | ---: |
| Lower, 512 | K(l,o) | 0.0005951665 | 0.0005230013 |
| Upper, 528 | Average proxy loss on l and o | 0.0034185893 | 0.0036401417 |
| Lower, 1,024 | K(x,y) | 0.0003082172 | 0.0002557015 |
| Upper, 1,024 | Cross-prediction cost below | 0.0010827625 | 0.0012320554 |

When the 1,024-row proxy infers the assigned side correctly, average ℓ(x,sign y) and ℓ(y,sign x). Otherwise use (|x|+|y|)/2. These four bounded statistics have ranges from zero to 0.005, 0.010, 0.005 and 0.010 respectively. Each endpoint solves 4,096 times binary relative entropy equal to log(80), after dividing by its own upper scale. The assigned redraw supplies the third statistic, a lower bound. These calculations are separate from the natural-normalization family.

For the third statistic, write V for the minimum expected regret from having only the last 1,024 rows. The [conditional-independence argument](controls.md#other-checks) gives E K ≤ V(1−V/0.010). Inverting on the increasing branch raises the lower endpoint to **0.0002625972**. This reporting refinement uses the same confidence event. Using the earlier printed mean 0.00030822 yields 0.0002625999. The original, rounded-input calculation remains available in `build/studies.csv`.

The clipped benefit of going from 512 to 1,024 is between zero and about 0.0047374. A positive residual can coexist with zero improvement from that step. Only the lower bound on residual regret carries to the unbounded savings, because undoing clipping can only raise the loss of any mistaken choice. These bounds neither establish a useful trained rule nor adjust for the choice to examine this question.

## Why the redraw has the required law

Each of the eight interleaved chains uses a target Y and two independent companion series X and Z. One step in a chain corresponds to eight rows. The target recurrence is 0 or 0.6. Each step adds 0.4 times the previous X, 0.4 times the twice-lagged Z and independent Gaussian noise of variance 0.68. Total innovation variance is one. The stationary target variance is 1/(1−r²).

The 24 displayed future parents come from L. Draw the recent O block conditional on those parents. Write R for its 512 rows and A for the last 1,024. The original construction drew the entire earlier segment under the assigned older law conditional on R. Its first half, conditional again on A and the side, has precisely the assigned law's conditional distribution. The design changes the probability of R by a factor determined by R alone, so that factor cancels once A is fixed. The redraw uses independent posterior, reverse simulation and rounding streams conditional on A and side. Conditioning on side can only improve an ideal decision. Hiding it therefore preserves a lower bound.

Stochastic rounding to grid h = 2⁻¹⁶ gives display likelihood max(0, 1−|latent−display|/h). To extend a display, draw latent values under the appropriate law conditional on **every displayed value**. Use independent triangular proposals tilted by the stationary Gaussian joint density. The first target has stationary variance and the second conditional target variance is 0.84. Thereafter use 0.68. The reverse target given the next target has mean r times that target and variance one. The two companion parents conditional on innovation d each have mean 0.4d, variance 0.84 and covariance −0.16. The remaining boundary companion uses mean 0.4(Y₂−rY₁−0.4X₁)/0.84 and variance 0.68/0.84. Copying a hidden suffix state or treating displayed seam values as exact latent inputs changes the kernel.

Two separate implementations checked the historical construction, replayed all 4,096 assigned pairs against preserved inputs and rescored the archived forecasts. This verifies the historical records under the stated simulation and numerical assumptions. It does not rerun historical neural inference. Exact reasoning assumes independent random streams, correct floating-point sampling and isolation of forecast groups. The tests include a dense Gaussian reference and numerical integration on small displays. There is no general machine-precision error bound for the full sampler.

## Checking the calculation

From the checkout root, run either standard-library command.

```sh
python -m experiments.history_choice.planning
python -m experiments.history_choice.evidence
```

[Grouped inputs](../experiments/history_choice/planning.json) give sums of the four statistics in table order, followed by the sum of raw changes. The squared changes support the stratified SE. The files include counts for switches, ties, thresholds and native changes. The grouped inputs allow arithmetic verification. They cannot authenticate the original forecasts or sampler.

For access-controlled paired records, run `python -m experiments.history_choice.paired path/to/pairs.csv`. The CSV must contain 4,096 ordered rows, with these fields.

| Fields | Meaning |
| --- | --- |
| `ordinal`, `side_O` | Zero-based row number, then 0 for L or 1 for O |
| `hL`, `hO`, `hA` | Two 528-row proxy signs and the assigned 1,024-row sign |
| `native_changed` | Whether the scored native prediction vector changed, 0 or 1 |
| `X`, `Y` | Natural G savings for the forced pair in L, O order |
| `G_L`, `G_O`, `G_far` | Raw G savings for both common-donor originals and the assigned redraw |
| `C3_L`, `C3_O`, `C3_far` | Corresponding raw C3 savings |

No individual records or simulation keys are distributed. The [separate proposed experiment](decision-methods.md) adds W and changes the visible history of a learned rule. Input transfer failed before model qualification. No forecasts or estimates were obtained for that design.
