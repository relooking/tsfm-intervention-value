# From Predictive Information to Intervention Value in Time Series Foundation Models

**Lilian Xu and Bertrand Hassani**<br>
Quant AI Lab, Paris, France · Provisional manuscript

[Technical supplement (PDF)](docs/technical-supplement.pdf) · [Reproduce results](#run-offline) · [Citation](#citation)

**If a forecaster benefits from observing another time series, should it give that series more weight?**

The same information can call for different decisions. In two Gaussian tasks, observing companion series gives an ideal forecaster the same reduction in expected loss (0.05413231). Yet on **18,432 matched pairs**, doubling their contributions inside Chronos-2 lowered loss **2.75%** without target recurrence and raised it **1.83%** with recurrence.

Scaling the whole attention output reproduced **91.72%** of the difference in absolute savings. That leaves little basis for attributing the reversal to selective weighting alone. A separate experiment asks how much a rule can save by choosing when to intervene.

<picture>
  <source media="(max-width: 760px)" srcset="docs/figures/five-questions-mobile.png">
  <img src="docs/figures/five-questions.png" width="100%" alt="A redundant view and the context of a shared signal can change forecasts. The matched test finds opposite effects of amplification. The lower panels ask whether a chooser can exploit history and whether adjustment changes the ranking.">
</picture>

[Text description](docs/five-questions.md) · [Enlarge map](docs/figures/five-questions.svg) · [Mobile map](docs/figures/five-questions-mobile.svg) · [Guide to the paper, supplement and evidence](docs/paper-map.md)

The traces are schematic. Arrows connect questions across separate studies. Percentage savings use each comparison’s own reference loss. [Matched risks and direct paired intervals](docs/fresh-results.md)

## Run offline

From a clean checkout with Python 3.10 or later, run

```sh
python reproduce.py --all
python reproduce.py --verify
python comparisons.py
python -m experiments.history_choice.planning
python -m experiments.history_choice.evidence
python -m experiments.history_choice.report
python -m experiments.history_choice.companion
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

**Earlier history.** In an exploratory study, redrawing the older half of a 2,048-row history changed the better choice between N and G in **998 of 4,096 pairs**. We replayed the inputs and rescored the saved forecasts. Accounting for the size of each mistake gives a lower limit of about **0.00026260** on the value of the hidden half to an ideal chooser. That older study left the gain from 512 to 1,024 unresolved. [How the bound works](docs/redraw.md)

**Adjustment.** At 21 German stations, amplification raised loss by 2.74% as issued and lowered it by 4.13% when both forecasts received smooth adjustments using the target history mean. Removing two stations preserved the adjusted gain and left the issued ranking uncertain. [German sensitivity](docs/evidence.md#german-analyses) · [US weather comparisons](docs/studies.md#us-weather-and-resampling)

## Can a learned rule use the extra history?

In a separate experiment, Chronos-2 always saw 2,048 rows. A rule trained to choose between its four forecasts saw 512, 1,024 or 2,048 rows. There were **18,432 independent roots**, each with three related histories, giving **221,184 forecasts**.

<picture>
  <source media="(max-width: 760px)" srcset="docs/figures/decision-memory-mobile.png">
  <img src="docs/figures/decision-memory.png" width="100%" alt="Paired ridge gained from 512 to 1,024 rows and across the full span. The second step remains unresolved. The longer windows captured about 5% of the opportunity. Only the refined intervals exclude zero there.">
</picture>

[Text and numbers](docs/decision-results.md) · [Enlarge figure](docs/figures/decision-memory.svg) · [Mobile figure](docs/figures/decision-memory-mobile.svg)

**More information left room for better choices.** The preferred forecast between N and G switched on 4,635 of 18,432 twin pairs. The cost of mistakes matters too. At 1,024 rows, paired ridge saved about **0.04%** of native loss on the raw scale. We found no clear gain from the next 1,024 rows despite evidence that an ideal chooser could benefit.

**W helped as an option.** Always using W raised raw loss by 0.00152654. Offering W at 1,024 rows added 144.76 millionths of bounded reward (lower limit 47.88). The change in that menu benefit from 512 to 1,024 was 144.84. Switching from N to W accounted for 136.26 of the 138.65 millionths gained from 512 to 2,048.

For inference, each saving against N is clipped at ±0.010. N led the fixed choices in this sample. The figure compares the rule with the best constant and divides by the full-history oracle opportunity. The original simultaneous intervals all include zero. A post hoc refinement gives positive lower limits at both longer windows. Neither window is established as optimal. Four of six methods established the first and direct gains. None established the second. Enriched boosting led on point estimates at all three windows, yet all 15 paired intervals against the primary rule include zero. That leaves the ranking unresolved.

[All rules and paired bounds](docs/decision-tables.md) · [Menus, twins and folds](docs/decision-detail.md) · [Study design](docs/decision-methods.md) · [Reproduce](docs/decision-reproduction.md)

## Reproduction scope

| Starting point | What you can check |
| --- | --- |
| [Included summaries](docs/evidence.md) | Gaussian optimum, historical effects, timing, decision bounds and paired weather inference. Check [paired summary arithmetic](docs/fresh.md#paired-context-interaction-on-cpu) offline. |
| [Paired records supplied separately](docs/bootstrap.md) | Historical resampling requires the original linked records. NumPy enables these calculations and the optional fixture tests. |
| [Matched model run](docs/fresh.md#start-from-a-clean-checkout) | Generate 294,912 forecasts and recompute the eight protected tests and paired contrasts with 10,000 and 100,000 resamples. This study uses one frozen checkpoint and two nested lengths. |
| [Four-action study](docs/decision-reproduction.md) | Rebuild paired limits from grouped scores. Rescoring needs separate records. A new model run generates 221,184 forecasts from new synthetic inputs. |
| [Reported results](reference/reported.csv) | Some historical findings, including the cross-model screen, remain available only as summaries. Individual forecasts and station observations are excluded. |

[Study designs and mathematics](docs/studies.md) · [Checks on input records](docs/records.md) · [Historical claim index](claims.csv) · [Rebuild the seven figures](docs/five-questions.md#rebuild-the-figures)

[Editable supplement](docs/technical-supplement/main.tex) · [Offline PDF build](docs/build-supplement.md) · [Reproduce the decision study](docs/decision-reproduction.md)

## Citation

Xu, Lilian and Hassani, Bertrand. *From Predictive Information to Intervention Value in Time Series Foundation Models*. Provisional manuscript.

## Reuse

These terms are proposed for author review. [Apache-2.0](LICENSE) covers the original software. [CC BY 4.0](LICENSES/CC-BY-4.0.txt) covers the original documentation, artwork and specifically listed contributions to research tables. The [file inventory](data/REUSE.csv) identifies exceptions. Read [data terms](DATA_LICENSE.md), [source credits](THIRD_PARTY.md) and the [licensing guide](LICENSING.md) before reuse. [Citation metadata](CITATION.cff) identifies the project. Please record the commit you used.
