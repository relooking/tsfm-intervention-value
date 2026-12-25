# Five questions about forecast interventions

[Back to the project](../README.md) · [Large image](figures/five-questions.png) · [Vector image](figures/five-questions.svg)

TSFM-A asks how the presentation of an input affects forecasting. TSFM-B tests how a model responds to that input and how an edit changes its loss. The first two studies motivate a direct intervention. Its opposite effects suggest two ways forward. We can ask whether history helps us choose between existing forecasts, or we can adjust both forecasts and compare them again. The arrows express this reasoning across separate studies. They do not identify a causal pathway. The input strips are schematic, and the numbers come from the studies described below.

### RQ1 · Can the same data help twice?

The RQ1 pair of strips illustrates a reversed view. In the experiment the extra view at position t used X at |507−t| for t from 0 to 511. The held control used X at min(t,507) and increased loss in both banks. The model retained the original input in each comparison. In two exploratory synthetic banks of 256 histories each, adding this deterministic copy lowered Toto loss versus the original alone. There is no new observation in a reversed copy. The result gives no general ranking of copies and genuine additional sensors.

### RQ2 · Does context change the response?

A seasonal sequence and a permutation of the same earlier values precede an identical recent signal. The shaded strips show identical recent evidence. In this 128-pair experiment, Chronos-2's measured response to a perturbation of that signal rose from 0.044 with shuffled context to 0.262 with seasonal context. These are probe loadings. A larger response alone cannot establish a proportionate improvement in accuracy.

### RQ3 · Does doubling the contribution of useful inputs improve forecasts?

The reduction in optimal expected single pinball loss from adding two companion series is about 0.05413 in both Gaussian tasks. In 512 paired draws, the same amplification saves 2.90% of native Chronos-2 loss without target recurrence and costs 1.72% with recurrence. Whole-read scaling reproduces 95.5% of the cross-task contrast in unnormalized loss savings. This descriptive ratio limits how confidently the effect can be attributed to selective weighting.

### RQ4 · Can older data change the choice?

The last 1,024 observations are held fixed within each pair. The earlier 1,024 are redrawn conditional on the suffix and the assigned side. The separate forced-law comparison has 1,445 switches. In this exploratory comparison, the preference between native and edited forecasts changes in 998 of 4,096 pairs and stays the same in 3,098. The count measures frequency. It does not give the loss avoided by a chooser or demonstrate a learned policy. The incremental value of observing 1,024 instead of 512 recent observations remains unresolved.

### RQ5 · Can adjustment change the winner?

On 21 German stations the edit increases scaled twice-pinball loss by 2.74% as issued. When native and edited forecasts each receive a matched smooth pinball adjustment with the 512-hour target mean, the edit saves 4.13% relative to adjusted native. With two stations removed, the initial ranking is inconclusive and the adjusted benefit remains with fixed and refitted rules. The two comparisons use different native denominators.

### How to read the graphics

Percent saving is 100 × (native loss − edited loss) / native loss. The dark panel shows savings against native Chronos-2 in two matched Gaussian tasks. Positive savings favor amplification. The percentage comparison in RQ5 uses a different task, a different loss definition and the native reference under each fitted rule. RQ4 counts pairs. The share of switches is not a percentage of loss saved.

### Supporting plots

- The history table holds the forecasts fixed. Compare the two columns using the rows `rescore/512/{L,O}/{0.0,0.6}` in `build/studies.csv` multiplied by 1,000. These previously examined draws are separate from the conditional redraw experiment. These two designs answer different questions.

- [Matched experiment](figures/matched-effects.png). In panel A, multiply unrounded mean savings in `build/studies.csv` by 1,000. Use `matched/{L,O}/{G,C3,W}`. Panel B uses `matched/{L,O}/{native,gain}`. L has no target recurrence and O has recurrence. These are fitted regression coefficients, distinct from the perturbation loading in RQ2.
- [German station sensitivity](figures/german-sensitivity.png). For the ten arm and rule combinations per panel, use `{21,19}/S/{raw,ols,olsMean,pin,pinMean}/{G,C}` in `build/german.csv`. C means C3. The marks show scaled twice-pinball savings multiplied by 1,000. Whiskers use the estimate plus or minus five design standard errors. The figure keeps the fits fixed. The refitted comparison in the README is separate.

The German data source is Deutscher Wetterdienst, Climate Data Center. [Source credits and modifications](../THIRD_PARTY.md) · [Full study guide](studies.md)

The artwork uses Inter. [Font attribution and license](figures/Inter-OFL.txt).
