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

After fixing the last 1,024 observations and the assigned condition, we sampled the earlier 1,024 observations again. In this exploratory comparison, the preferred forecast changed in 998 of 4,096 pairs. A separate comparison that imposed different earlier histories from two specified distributions produced 1,445 switches. Neither count measures how much a decision maker would save. That depends on the cost of choosing incorrectly. The additional value of seeing 1,024 recent observations instead of 512 remains unresolved.

## Does adjustment change the ranking?

Across 21 German stations, amplification raised scaled twice-pinball loss by 2.74% as issued. When we adjusted both forecasts separately using the same smooth pinball objective and the mean of the last 512 target observations, amplification reduced loss by 4.13% relative to the adjusted original forecast. Excluding two stations preserved the adjusted advantage and left the unadjusted comparison inconclusive. The two percentages use different reference forecasts.

## Reproducing the supporting plots

The transformed view above used X at |507−t| for t from 0 to 511. The comparison view used X at min(t,507). For the central panel, use the [four mean risks by task](fresh-results.md) and the original risk in the corresponding task. The separate figure of intervention effects below uses the initial 512 pairs.

- The history table holds the forecasts fixed. Compare the two columns using the rows `rescore/512/{L,O}/{0.0,0.6}` in `build/studies.csv` multiplied by 1,000. These previously examined draws are separate from the conditional redraw experiment. These two designs answer different questions.

- [Matched experiment](figures/matched-effects.png). In panel A, multiply unrounded mean savings in `build/studies.csv` by 1,000. Use `matched/{L,O}/{G,C3,W}`. Panel B uses `matched/{L,O}/{native,gain}`. L has no target recurrence and O has recurrence. These are fitted regression coefficients, distinct from the response to a perturbation in the context experiment.
- [German station sensitivity](figures/german-sensitivity.png). For the ten arm and rule combinations per panel, use `{21,19}/S/{raw,ols,olsMean,pin,pinMean}/{G,C}` in `build/german.csv`. C means C3. The marks show scaled twice-pinball savings multiplied by 1,000. Whiskers use the estimate plus or minus five design standard errors. The figure keeps the fits fixed. The refitted comparison in the README is separate.

The German data source is Deutscher Wetterdienst, Climate Data Center. [Source credits and modifications](../THIRD_PARTY.md) · [Full study guide](studies.md)

## Rebuilding the research map

The [editable source](figures/draw.py) draws both versions of the map from the four rounded percentages above. It needs Python, ReportLab, PyMuPDF and two static Inter font files. None of these graphics dependencies is required for the aggregate calculations. From the project root, substitute the actual paths to the regular and bold TTF files.

```sh
python docs/figures/draw.py path/to/Inter-Regular.ttf path/to/Inter-Bold.ttf
```

The script writes desktop and phone PDFs, SVGs and PNGs beside itself. The README uses the two PNGs and links to the desktop SVG. The printed and phone layouts show the same estimates. To check the percentages, use the larger experiment’s unrounded mean risks for N, G and C3, averaged equally over both lengths. The 512-pair plot has a different sample and scale. Do not use its percentages to draw the map.

The artwork uses Inter. [Font attribution and license](figures/Inter-OFL.txt).
