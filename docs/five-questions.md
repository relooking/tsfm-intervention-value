# Five questions about forecast interventions

[Back to the project](../README.md) · [Large image](figures/five-questions.png) · [Vector image](figures/five-questions.svg)

A different presentation of the same observations can improve a forecast. A change in the earlier history can also alter how a model responds to a recent signal. Neither observation tells us whether increasing that response will improve accuracy. The middle panel tests this directly. Its results motivate the two questions below it. The arrows show the logic of the investigation across distinct experiments.

## Can the same data help twice?

In two previously examined samples of 256 histories each, Toto achieved lower loss when it received a transformed copy of the original observations. Replacing the last few values of the copy with a constant increased loss in both samples relative to the original input alone. Both variants retained the original input, so neither supplied new observations. These exploratory results concern the particular transformations tested.

## Does context change the response?

We kept the recent signal fixed and changed the order of earlier observations in 128 paired histories. The measured response of Chronos-2 to perturbing the signal rose from 0.044 with shuffled history to 0.262 with seasonal history. That coefficient measures how far predictions move. Whether they move in a useful direction is a separate question.

## Does amplification improve the forecast?

In two Gaussian tasks, access to the same companion series reduces optimal expected pinball loss by about 0.05413. In [18,432 new pairs](fresh-results.md), doubling their contributions lowered Chronos-2 loss by 2.75% without target recurrence and raised it by 1.83% with recurrence. Scaling the whole cross-series output lowered loss by 2.43% and raised it by 1.77%, respectively. The chart shows these four estimates. Percentage saving is 100 × (original loss − modified loss) / original loss within each task.

Dividing the cross-task change in **absolute loss savings** for scaling the whole output by the corresponding change for doubling the companion contributions gives 91.72%. Use loss differences before conversion to percentages. The [initial study](controls.md) found a similar pattern in 512 pairs, with a ratio of 95.50%. The ratios describe the size of the two contrasts. They cannot establish mediation or equivalence.

## Can older history change the choice?

In the [four-action study](decision-results.md), N and G traded places between twins on 4,635 of 18,432 roots. Even frequent changes can cost little. Paired ridge made a supported gain from 512 to 1,024 rows. Its second step remained unresolved despite positive remaining ideal value. The forecaster always saw 2,048 rows.

In an earlier study, after fixing the last 1,024 observations and the assigned condition, we sampled the earlier 1,024 observations again. In this exploratory comparison, the preferred forecast changed in 998 of 4,096 pairs. A separate comparison that imposed different earlier histories from two specified distributions produced 1,445 switches. Neither count measures how much a decision maker would save. [Check the conditional cost calculation](redraw.md). That depends on the cost of choosing incorrectly. That exploratory sample alone left the value of the first step unresolved.

## Does adjustment change the ranking?

Across 21 German stations, amplification raised scaled twice-pinball loss by 2.74% as issued. When we adjusted both forecasts separately using the same smooth pinball objective and the mean of the last 512 target observations, amplification reduced loss by 4.13% relative to the adjusted original forecast. Excluding two stations preserved the adjusted advantage and left the unadjusted comparison inconclusive. The two percentages use different reference forecasts.

## Rebuild the figures

The [input calculations](figures/collect.py) run with the standard library. The [drawing code](figures/draw.py) lays out each diagram separately for desktop and phone. In a separate Python environment, run from the project root

```sh
python -m pip install -r docs/figures/requirements.txt
python docs/figures/draw.py
```

The optional renderer writes fourteen layouts for seven diagrams as PDF, SVG and PNG under `build/figures/`. Compare the PNGs with [the displayed files](figures/). The PDF and SVG versions retain vector paths. Font rendering can vary across environments. The renderer uses the included [IBM Plex Sans](figures/fonts/OFL.txt) regular and bold files. The [Inter notice](figures/Inter-OFL.txt) accompanies earlier artwork.

| Paper display | Data and interpretation |
| --- | --- |
| Figure 1 · [Five questions](figures/five-questions.png) | The schematic reversed sensor uses X[\|507 − t\|], the held comparison X[min(t,507)], over 512 positions. [Probe estimates](../data/probes.json) are rounded. The Gaussian curves use residual variances 1 and 0.68 about the respective conditional means. The nine-decile optimal risks are 0.30865923 and 0.25452692. |
| Section 4 · [Four operations](controls.md#four-ways-to-compute-the-same-heads-output) | Illustrative weights at a common input. The self weight and the recurrence coefficient play different roles. |
| Figure 2 · [Matched effects](fresh-results.md) | [Initial summaries](../data/matched.json) and the [new risk tables](fresh-results.md#four-risks-on-the-same-histories) give the pooled estimates and reported paired limits. The new S, C and B means use both lengths at full precision. W savings and pooled marginal limits use the displayed precision. |
| Section 4.2 · [Paired changes](fresh-results.md#how-does-recurrence-change-the-context-effect) | The [paired record](threeway.json) supplies length-specific means, direct change intervals and the O minus L gap in B averaged over lengths. Plot the 10,000-draw limits for each contrast itself. |
| Table 3 · [Earlier history](studies.md#history-future-and-decision-memory) | [Joint task summaries](../data/history.json) give N, G and C3 risks in that order. Compute each difference before rounding. The redraw study is separate. |
| Figure 3 · [Decision memory](decision-results.md) | [Grouped scores](../experiments/history_choice/moments.json) give paired increments for the primary rule in millionths. Filled circles are estimates and triangles are simultaneous lower limits. Dashed prespecified intervals and solid post hoc intervals compare capture of the same full-history opportunity. [Numerical details](decision-tables.md). |
| Figure 4 · [German stations](evidence.md#german-analyses) | [Joint risks and covariances](../data/germany.json) give all 20 points and their five-design-SE limits. Check `{21,19}/S/{raw,ols,olsMean,pin,pinMean}/{G,C}` in `build/german.csv`. C denotes C3 here. |
| Figure 5 · [Alternative selectors](figures/selector-intervals.tex) | [Paired comparisons in text](decision-tables.md#learning-to-choose) give all 15 estimates, intervals and raw differences. A positive gap favors paired ridge. All 15 intervals cross zero. |

Figure 5 is a separate editable LaTeX picture in Appendix F. It uses the document font and the xcolor names `ink` (RGB 19, 45, 68) and `green` (0, 93, 96). The renderer above covers the seven diagrams. To check the interval plot, use the [offline JSON command](decision-reproduction.md#1-check-the-summaries-offline). Under `benchmark`, select a window, then `paired` and a method. Multiply `mean`, both endpoints of `limit` and `raw` by one million. Round the estimates to the nearest tenth and the limits outward. The horizontal position in points is 204 plus half the gain in millionths.

Matched and weather plots multiply absolute savings by 1,000. The map uses percentages for the intervention and adjustment comparisons. A positive saving means lower loss. The synthetic and weather studies use different scoring units. [Study designs and scales](studies.md) · [Source credits](../THIRD_PARTY.md)
