# Five questions about forecast interventions

[Back to the project](../README.md) · [Large image](figures/five-questions.png) · [Vector image](figures/five-questions.svg)

TSFM-A asks how the presentation of an input affects forecasting. TSFM-B tests how a model responds to that input and how an edit changes its loss. The two questions meet when we decide whether to change the model or adjust the forecast it already produces. The connecting lines show how the questions motivate one another. Each comparison has its own sample and scoring rule. The curves in the first two panels are schematic.

### RQ1 · Can the same data help twice?

The drawing illustrates reversal. In the experiment the extra view at position t used X at |507−t| for t from 0 to 511. The held control used X at min(t,507) and increased loss in both banks. The model retained the original input in each comparison. In two exploratory synthetic banks of 256 histories each, adding this deterministic copy lowered Toto loss versus the original alone. There is no new observation in a reversed copy. The result gives no general ranking of copies and genuine additional sensors.

### RQ2 · Does context change the response?

A seasonal sequence and a permutation of the same earlier values precede an identical recent signal. The shaded segment marks shared recent evidence. In this 128-pair experiment, Chronos-2's measured response to a perturbation of that signal rose from 0.044 with shuffled context to 0.262 with seasonal context. These are probe loadings. A larger response alone cannot establish a proportionate improvement in accuracy.

### RQ3 · Does doubling the contribution of useful inputs improve forecasts?

The reduction in optimal expected single pinball loss from adding two companion series is about 0.05413 in both Gaussian tasks. In 512 paired draws, the same amplification saves 2.90% of native Chronos-2 loss without target recurrence and costs 1.72% with recurrence. Whole-read scaling reproduces 95.5% of the cross-task contrast in unnormalized loss savings. This descriptive ratio limits how confidently the effect can be attributed to selective weighting.

### RQ4 · Can older data change the choice?

The last 1,024 observations are held fixed within each pair. The earlier 1,024 are redrawn conditional on the suffix and the assigned side. The separate forced-law comparison has 1,445 switches. In this exploratory comparison, the preference between native and edited forecasts changes in 998 of 4,096 pairs and stays the same in 3,098. The count measures frequency. It does not give the loss avoided by a chooser or demonstrate a learned policy. The incremental value of observing 1,024 instead of 512 recent observations remains unresolved.

### RQ5 · Can adjustment change the winner?

On 21 German stations the edit increases scaled twice-pinball loss by 2.74% as issued. When native and edited forecasts each receive a matched smooth pinball adjustment with the 512-hour target mean, the edit saves 4.13% relative to adjusted native. With two stations removed, the initial ranking is inconclusive and the adjusted benefit remains with fixed and refitted rules. The two comparisons use different native denominators.

### How to read the graphics

Percent saving is 100 × (native loss − edited loss) / native loss. Bars to the right of zero favor the edit. The percentages in RQ3 and RQ5 have a common visual scale but come from different tasks and loss definitions. Color duplicates the signs and positions. The switch count in RQ4 is a separate quantity.

The artwork uses Inter. [Font attribution and license](figures/Inter-OFL.txt).
