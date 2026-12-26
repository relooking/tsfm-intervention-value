# From Predictive Information to Intervention Value in Time Series Foundation Models

**Lilian Xu and Bertrand Hassani**<br>
Quant AI Lab, Paris, France · Provisional manuscript

**If a forecaster benefits from observing another time series, should it give that series more weight?**

In two Gaussian tasks, observing two companion series reduces an ideal forecaster’s expected loss by exactly the same amount. We doubled their contributions inside Chronos-2 on **18,432 paired histories**. Compared with the original forecast, loss fell **2.75%** without target recurrence and rose **1.83%** when the target depended on its own past.

Scaling the whole attention output while preserving the original proportions reproduced **91.72%** of the difference in absolute savings between tasks. This comparison alone cannot tell us how much of the effect came from selective weighting.

[Run offline](#run-offline) · [Paper and evidence map](docs/paper-map.md) · [Paired results](docs/fresh-results.md) · [Run Chronos-2](docs/fresh.md)

<picture>
  <source media="(max-width: 760px)" srcset="docs/figures/five-questions-mobile.png">
  <img src="docs/figures/five-questions.png" width="100%" alt="Five questions connect predictive information to forecast decisions. Both tasks have the same optimal gain, but amplification has opposite effects. Earlier history can change the preferred forecast, and adjustment can reverse the ranking.">
</picture>

[Read the five questions in text](docs/five-questions.md) · [Enlarge the map](docs/figures/five-questions.svg)

The traces are schematic. In both tasks, the optimal gain on continuous histories is **0.05413231** in single-pinball loss. On that [common scale](docs/fresh-results.md#where-do-the-forecasts-fall-between-the-two-oracles), the original forecast was stronger in the task where amplification hurt. The bars use each original forecast’s own loss as the denominator.

## Run offline

From a clean checkout with Python 3.10 or later, run

```sh
python reproduce.py --all
python reproduce.py --verify
python comparisons.py
python -m experiments.history_choice.planning
python -m experiments.history_choice.evidence
python diagnostics.py
python weather_summary.py
python -m unittest discover -s tests
```

The standard library suffices to build and verify the aggregate tables and plots against 514 numerical references. `comparisons.py` prints the oracle and context calculations separately. NumPy enables additional tests. [Check a weather result by hand](docs/evidence.md#check-a-result-offline).

## Four ways to use the same observations

**N** is the native forecast. **G** doubles the companions’ contributions. **C3** scales the full group attention output to match G’s total at the original proportions. **W** doubles companion odds at unit total. Comparing W with N tests reweighting at fixed total. W raised average loss by 1.06% without recurrence and 1.04% with recurrence.

<picture>
  <source media="(max-width: 760px)" srcset="docs/figures/intervention-design-mobile.png">
  <img src="docs/figures/intervention-design.png" width="100%" alt="At an illustrative self weight of 0.60, target and companion weights are N 0.60 and 0.40, W 3/7 and 4/7, C3 0.84 and 0.56, G 0.60 and 0.80.">
</picture>

Each bar adds target and companion weights at one illustrative head input. G and C3 share a total. G and W share relative odds. Equal totals need not give equal output norms or later network states. [Formulas and exact weights](docs/controls.md#four-ways-to-compute-the-same-heads-output)

## What changes the decision?

| Amplification compared with the original | No recurrence | Recurrence |
| --- | ---: | ---: |
| [Initial 512 pairs](docs/controls.md) | 2.90% lower loss | 1.72% higher loss |
| [18,432 matched pairs](docs/fresh-results.md) | 2.75% lower loss | 1.83% higher loss |

**Context length.** With recurrence, C3 beat G by 0.00017954 on average, just 0.062% of original loss. The marginal paired 95% interval for C3 minus G was [−0.000246, −0.000113]. Their ordering reversed between 512 and 2,048 observations, yet the original forecast beat both at each length. [Paired uncertainty and exploratory interaction](docs/fresh-results.md#how-does-recurrence-change-the-context-effect)

**Earlier history.** In an exploratory study, redrawing the older half of a 2,048-row history changed the better choice between N and G in **998 of 4,096 pairs**. We replayed the inputs and rescored the saved forecasts. Accounting for the size of each mistake gives a lower limit of about **0.00026260** on the value of the hidden half to an ideal chooser. The gain from seeing 1,024 instead of 512 rows could still be zero. [How the bound works](docs/redraw.md)

**Can a learned rule use the extra history?** A separate [four-action study](docs/decision-methods.md) was designed to compare rules seeing 512, 1,024 or 2,048 rows. Input transfer failed before model qualification. The study produced no scientific forecasts or estimates. [Try the artificial examples](docs/decision-reproduction.md)

**Adjustment.** At 21 German stations, amplification raised loss by 2.74% as issued and lowered it by 4.13% when both forecasts received smooth adjustments using the target history mean. Removing two stations preserved the adjusted gain and left the issued ranking uncertain. [German sensitivity](docs/evidence.md#german-analyses) · [US weather comparisons](docs/studies.md#us-weather-and-resampling)

## Reproduction scope

| Starting point | What you can check |
| --- | --- |
| [Included summaries](docs/evidence.md) | Gaussian optimum, historical effects, timing, decision bounds and paired weather inference. Check [paired summary arithmetic](docs/fresh.md#paired-context-interaction-on-cpu) offline. |
| [Paired records supplied separately](docs/bootstrap.md) | Historical resampling requires the original linked records. NumPy enables these calculations and the optional fixture tests. |
| [Matched model run](docs/fresh.md#start-from-a-clean-checkout) | Generate 294,912 forecasts and recompute the eight protected tests and paired contrasts with 10,000 and 100,000 resamples. This study uses one frozen checkpoint and two nested lengths. |
| [Reported results](reference/reported.csv) | Some historical findings, including the cross-model screen, remain available only as summaries. Individual forecasts and station observations are excluded. |

[Study designs and mathematics](docs/studies.md) · [Checks on input records](docs/records.md) · [Historical claim index](claims.csv) · [Rebuild the six figures](docs/five-questions.md#rebuild-the-figures)

## Licensing and citation

These terms are proposed for author review. [Apache-2.0](LICENSE) covers the original software. [CC BY 4.0](LICENSES/CC-BY-4.0.txt) covers the original documentation, artwork and specifically listed contributions to research tables. The [file inventory](data/REUSE.csv) identifies exceptions. Read [data terms](DATA_LICENSE.md), [source credits](THIRD_PARTY.md) and the [licensing guide](LICENSING.md) before reuse. [Citation metadata](CITATION.cff) identifies the project. Please record the commit you used.
