# From Predictive Information to Intervention Value in Time Series Foundation Models

**Lilian Xu<sup>1&#42;</sup> and Bertrand Hassani<sup>2,3,4,5</sup>**<br>
[lilian.xu@quant.global](mailto:lilian.xu@quant.global) · [bertrand.hassani@quant.global](mailto:bertrand.hassani@quant.global)<br>
\* Corresponding author: Lilian Xu

<details>
<summary>Affiliations</summary>

1. Quant AI Lab, Paris, France
2. QUANT AI Lab, C. de Arturo Soria, 122, 28043 Madrid, Spain
3. Department of Computer Science, University College London, Gower Street, London WC1E 6EA, UK
4. Centre d’Économie de la Sorbonne (CES), Maison des Sciences Économiques (MSE), Université Paris 1 Panthéon-Sorbonne, 106-112 Boulevard de l’Hôpital, 75013 Paris, France
5. Institut Louis Bachelier, Palais Brongniart, 28 Place de la Bourse, 75002 Paris, France

</details>

**If a time series helps a forecast, should the model give it more weight?** At 83 US weather stations, including surface temperature and solar radiation reduced soil-temperature forecast loss by 8.36% compared with using the target alone. Doubling their contributions inside Chronos-2 raised loss by an estimated 1.83% relative to the forecast that already used both series. The paired limits allow either a gain or a loss.

To separate the value of the information from the effect of changing the model, we constructed two tasks where the companion series give an ideal forecaster the same reduction in expected loss. Doubling their contributions in Chronos-2 helped when the target had no recurrence and hurt when the target depended on its own past.

| Effect of amplification on loss | Without target recurrence | With target recurrence |
| --- | ---: | ---: |
| [Initial study, 512 pairs](docs/controls.md) | 2.90% lower | 1.72% higher |
| [Repeat study, 18,432 new pairs](docs/fresh-results.md) | 2.75% lower | 1.83% higher |

Scaling the entire cross-series attention output preserved the relative weights at each intervention site. This control reproduced **91.72% of the difference in absolute loss savings** between the tasks in the larger study. The reversal alone tells us little about the role of selective weighting.

[Run the aggregate analysis offline](#run-offline) · [Reproduce the larger study with Chronos-2](docs/fresh.md) · [Compare interventions](#the-matched-experiment) · [Context length](#fresh-matched-reproduction) · [Earlier observations](#when-the-preferred-action-changes) · [US weather](#us-weather) · [German stations](#german-stations) · [Reproduction scope](#reproduction-scope)

<picture>
  <source media="(max-width: 700px)" srcset="docs/figures/five-questions-mobile.png">
  <img src="docs/figures/five-questions.png" width="100%" alt="Five forecast questions. In 18,432 pairs, doubling companion contributions and scaling the entire output saved 2.75% and 2.43% without recurrence and cost 1.83% and 1.77% with recurrence. Other studies ask how presentation, earlier history and adjustment change the decision.">
</picture>

The arrows connect questions across separate studies. Circles mark amplification of the companions and squares mark scaling of the whole output. Positive percentages indicate lower expected loss than the original forecast. These are point estimates. [Five questions in text](docs/five-questions.md) · [Paired uncertainty](docs/fresh-results.md) · [Vector figure](docs/figures/five-questions.svg) · [Phone layout](docs/figures/five-questions-mobile.png)

## Run offline

The aggregate analysis runs with **Python 3.10+** and the standard library. From the project root, run

```sh
python reproduce.py --all
python reproduce.py --verify
python diagnostics.py
python -m unittest discover -s tests
```

Run `python weather_summary.py` for the weather results and their denominators. No model download or GPU is required. The first command writes four CSV files and one SVG to `build/`. The second checks those files and 514 numerical references. A warning identifies rounded inputs. The [technical supplement](docs/evidence.md) connects each question to its methods, output keys and limits. [Try a worked comparison](docs/evidence.md#check-a-result-offline) using the two German baselines.

The tests can also run before the first build. The diagnostics command adds a [control comparison](docs/controls.md), its CSV and two plots. Optional bootstrap and synthetic fixture tests need NumPy. The offline analysis was tested with CPython 3.12.10 on Windows 11 x64. Remove `build/` to start over.

## The matched experiment

In the continuous Gaussian model, access to the companion series reduces optimal expected single-pinball loss by **0.05413231** in both tasks over leads 1–8. The trained model receives rounded histories. Its response need not follow this ideal gain. We call the task without recurrence **L** and the one with recurrence **O**. We compare the unmodified forecast (**N**) with three interventions. Earlier development work compared multipliers of 1, 1.1, 1.5 and 2 on a different delay task and led to the choice of doubling.

- **G** doubles the contributions of the companion series.
- **C3** scales the entire attention output so that the weights have the same total as in G, while preserving their relative proportions.
- **W** doubles the odds of attending to the companions while keeping the weights normalized.

<picture>
  <source media="(max-width: 700px)" srcset="docs/figures/matched-effects-mobile.png">
  <img src="docs/figures/matched-effects.png" width="100%" alt="Without target recurrence G and C3 reduce loss, while with recurrence both raise loss. W raises loss in both tasks. The fitted median loading rises from 0.193 to 0.399 without recurrence and falls from 0.714 to 0.654 with recurrence.">
</picture>

These are point estimates for the **initial 512 pairs**. In panel A, positive bars show savings relative to the original forecast in single-pinball units multiplied by 1,000. In B, doubling the companion terms moves the fitted loading toward one in L and away from one in O. This regression measures how the median forecast tracks the signal. The earlier context comparison instead measures sensitivity to a perturbation.

**Why the control changes the answer.** In the historical sample, doubling companion odds at fixed total weight raises loss in both tasks (N to W). At the larger total, the same change lowers loss in L (C3 to G). In O the gain is small and uncertain. Both edits at the larger total still lose to the original forecast in O.

<picture>
  <source media="(max-width: 700px)" srcset="docs/figures/odds-mobile.svg">
  <img src="docs/figures/odds.svg" width="100%" alt="Initial 512 pairs. Doubling the companion odds increases loss at the original weight total in both tasks. At the higher total it helps without recurrence and the effect with recurrence is uncertain.">
</picture>

The horizontal lines show marginal paired 95% limits for 512 pairs in thousandths of single-pinball loss. Positive A and B favor doubled odds at the original and higher weight totals respectively. I is B minus A. [Estimates, limits and four operations](docs/controls.md). The change in loss savings from L to O was −0.01364307 for G. The analysis accounted for eight planned comparisons.

**What can we attribute to targeting?** Scaling the whole attention output reproduced **95.50%** of the change in absolute savings across tasks in the initial study. The ratio uses differences in loss units before conversion to percentages. It cannot establish mediation or equivalence. Restoring the model’s original timing narrowed the gap by 36.3% and 34.8% in two further samples, partly by hurting performance without recurrence.

### Fresh matched reproduction

Each of **18,432 new pairs** supplied both tasks and two context lengths, 512 and 2,048 observations. The shorter history is the end of the longer one. We averaged the two lengths equally within each pair. The table shows changes in expected pinball loss relative to the unmodified forecast for that task.

| Edit | L · no recurrence | O · recurrence |
| --- | ---: | ---: |
| W · companion odds | 1.06% higher | 1.04% higher |
| C3 · whole output | 2.43% lower | 1.77% higher |
| G · companion terms | 2.75% lower | 1.83% higher |

**With recurrence, the original forecast beat all three alternatives.** Averaging the two lengths equally, C3 had slightly lower loss than G. The paired loss difference C3 − G was −0.00017954 (marginal 95% interval −0.000246 to −0.000113), only 0.062% of the original forecast’s loss. The initial study gave an uncertain estimate of the opposite sign.

In an exploratory analysis, C3 beat G at 512 observations under recurrence, while G beat C3 at 2,048. The shift toward G was larger under recurrence by 0.001456 pinball units (marginal 95% interval 0.001338 to 0.001577). Most of that difference came from C3 performing worse relative to the original forecast. The corresponding change for G was uncertain.

[Fresh results and exploratory context interaction](docs/fresh-results.md#how-does-recurrence-change-the-context-effect) · [Run the frozen model](docs/fresh.md) · [Compare historical controls](docs/controls.md)

## When the preferred action changes

**Can the winner change without changing the model output?** We kept forecasts for 256 previously examined histories in each task fixed and changed only the future recurrence coefficient *p* in the scoring law. The entries are exploratory G savings in single-pinball units multiplied by 1,000 at length 512.

| History | *p* = 0 | *p* = 0.6 | Change |
|:--|--:|--:|--:|
| No recurrence (L) | +8.865 | +4.193 | −4.672 |
| Recurrence (O) | +16.168 | −4.209 | −20.377 |

On recurrent histories the ranking reversed even though the network issued the same forecasts. A change in the outcome distribution alone can reverse the ranking.

**What if we hold the future law fixed instead?** In a separate exploratory analysis, the preferred forecast changed in **998 of 4,096** pairs when we resampled the earlier history conditional on the same last 1,024 observations and task. Switch counts measure frequency. The value of choosing correctly also depends on the loss gaps. Under the conditional sampling assumptions, earlier observations still have value for an ideal chooser beyond 1,024. The incremental value from 512 to 1,024 remains uncertain. [Decision bounds and limitations](docs/studies.md#history-future-and-decision-memory)

## US weather

**Useful companions do not guarantee useful amplification.** Across 3,984 forecast origins at 83 US Climate Reference Network stations, the unmodified model with aligned companions reduced loss by 8.36% versus the target alone and 8.42% versus companions shifted back 28 days. Doubling their contributions raised loss by an estimated 1.83% relative to the aligned, unmodified model (paired limits −0.30% to +4.08%). Restoring the original timing on top of amplification increased loss by another 3.94% of that same baseline. The 1.83% here refers to scaled twice-pinball loss on weather observations. Its numerical agreement with the recurrent synthetic result is coincidental.

A post hoc check finds a smaller amplification cost with aligned companions than with the 28-day shift. The paired difference is +0.000703 [0.000524, 0.000882] in scaled twice pinball at ±3 design SE. The [weather checks](docs/controls.md) also compare nine adjustment procedures per arm in Germany.

A separate exploratory US comparison at 85 sites used 647 earlier origins, a seven-origin gap and 620 later origins. G lost 7.78% as issued and saved 4.35% with smooth adjustment and the history mean. Smooth adjustment without the mean already saved 0.41%. Its shifted subset used 364 days. These fits do not establish an adjusted result for the seasonal panel.

## German stations

The German study used hourly soil temperature at 10 cm with shallow soil temperature and solar radiation. The 21 sites contributed 672 forecast occasions for fitting in March–June 2026 and 3,353 for evaluation in August–November.

**The adjusted advantage survived station exclusion. The unadjusted ranking was sensitive to the two excluded stations.** On 21 sites, amplification lost 2.74% as issued and saved 4.13% after both forecasts received a smooth adjustment with the 512-hour target mean. Excluding two stations left the issued comparison inconclusive. The adjusted advantage remained with both fixed and refitted rules.

<picture>
  <source media="(max-width: 700px)" srcset="docs/figures/german-sensitivity-mobile.png">
  <img src="docs/figures/german-sensitivity.png" width="100%" alt="Paired absolute savings with the original fits. The issued G interval crosses zero on 19 stations. Both adjustments with the history mean favor the edit on both panels.">
</picture>

Both panels use the original fits. Circles show G and squares show C3. Each interval spans five design standard errors on either side of the estimate. For issued G at 19 sites the point estimate is positive, but the interval spans zero. The plot uses **absolute** differences in scaled twice-pinball loss multiplied by 1,000. The table gives **percentages** relative to the risk of the unmodified model under each rule and panel. Positive values favor the edit. Stations and months have equal weight within their respective levels.

| Fit / evaluation sites | Output rule | Original risk | G saving | C3 saving |
|:--|:--|--:|--:|--:|
| 21 / 21 | Issued | 0.211547 | −2.74% | −3.46% |
| 21 / 21 | LS + mean | 0.218002 | +6.03% | +4.67% |
| 21 / 21 | Smooth + mean | 0.211736 | +4.13% | +3.31% |
| 21 / 19 | Issued | 0.098990 | +0.26% | −0.84% |
| 21 / 19 | Smooth + mean | 0.100074 | +5.70% | +4.29% |
| 19 / 19 | Smooth + mean | 0.100027 | +6.17% | +4.67% |

For issued G on 19 sites the paired saving is +0.000262 with limits [−0.002856, +0.003380]. Keeping the original fits, smooth G with the 512-hour history mean saves **5.70125%** [3.23%, 8.02%]. Removing two sites from fitting as well changes the comparison again. The two stations with winter temperature ranges of 0.2 and 0.5 °C account for 46.45% of the change in G’s relative performance after smooth adjustment. Reweighting the remaining stations reduces this change by 40.81%. On the full panel, access to the mean improves C3’s relative performance more than G’s, even though G finishes with lower loss. The reversal is sensitive to the station population. The data do not establish that both the initial disadvantage and the adjusted advantage exceed 2% each.

**The unmodified model already delivers most of the gain over calibrated persistence.** On 21 sites it saves 74.13% as issued, compared with 75.18% for smooth G with the mean. Switching from the unmodified forecast to that fitted G saves 4.05% of the former’s loss. This last comparison changes both the edit and the output rule. On the unscaled twice-pinball score it reduces loss from 0.4245 to 0.4080 °C. The original forecast supplies 98.86% of the gain over simple persistence. Three basic benchmarks cannot establish superiority over strong local forecasting systems.

In a retrospective check, joint adjustments fitted in the US gave G a 4.06% advantage over the original model with its own US adjustment on German observations. Overlapping dates limit interpretation as a test of future performance. These weather experiments use Chronos-2. The four-checkpoint comparisons use synthetic tasks.

## Reproduction scope

| File in `build/` | Question |
|:--|:--|
| `studies.csv` | How do the controlled tasks, attention experiments, decision bounds and US results compare? |
| `central.csv` | What are the three baseline risks, N, G, C3 and paired savings under all five rules and three fitting/evaluation choices? |
| `german.csv` | Which joint means, linear contrasts, uncertainty limits, percentage denominators and sensitivity results support each conclusion? |
| `decisions.csv` | Which issued-to-adjusted reversals satisfy both interval requirements? |
| `german.svg` | What changes on removing two evaluation sites at fixed fits? |

The package recomputes 2,397 German rows, including 1,811 ratios, from **supplied joint means and covariances**. A reported risk remains an input. The reconstruction gives paired intervals conditional on the fitted rules. Individual forecasts, weather observations, fitted coefficients and resampling draws are excluded. Historical bootstrap intervals require the original paired records.

### Paired synthetic inference

| Study | What the supplied files support |
|:--|:--|
| Initial matched study · 512 pairs | Compute the matched contrasts, the descriptive C3 ratio and Holm adjustment from summaries. Raw probabilities and limits are historical inputs. |
| Repeat study · 18,432 new pairs | [Generate all 294,912 grouped forecasts](docs/fresh.md) and recompute the 10,000- and 100,000-draw paired analyses. [Read the four risks, direct contrasts and protected tests](docs/fresh-results.md). |
| Standardized comparison · 512 pairs | Compute the headroom-scaled interaction from four reported savings and fixed oracle gains. |
| Across models · 256 test draws | Read the historical findings in the study guide. The model-specific estimates and pooled selection tables are withheld. |

The [optional NumPy bootstrap](docs/bootstrap.md) works with separately supplied contrasts. None of the three historical samples ships here. Cross-model response and selection studies and the Timestral mechanism checks are reported only. The cross-model bootstrap requires all 23 contrasts together. The [evidence guide](docs/evidence.md) links individual claims to supporting files.

- [Project repository](https://github.com/relooking/tsfm-intervention-value) · [Evidence guide and output keys](docs/evidence.md) · [machine-readable claim index](claims.csv) · [input inventory](data/inputs.csv)
- [Study designs, controls and adverse findings](docs/studies.md) · [checks on user-supplied records](docs/records.md)
- [Reference comparisons](reference/checks.csv) · [reported-only results](reference/reported.csv) · [attribution and citation](ATTRIBUTION.md)

## Licensing and citation

These terms are proposed for author review. [Apache-2.0](LICENSE) covers the original software. [CC BY 4.0](LICENSES/CC-BY-4.0.txt) covers the original documentation, artwork and specifically listed contributions to research tables. The [file inventory](data/REUSE.csv) identifies exceptions. Read [data terms](DATA_LICENSE.md), [source credits](THIRD_PARTY.md) and the [licensing guide](LICENSING.md) before reuse. [Citation metadata](CITATION.cff) identifies the project. Please record the commit you used.
