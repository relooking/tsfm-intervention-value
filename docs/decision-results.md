# How much is a longer history worth when choosing a forecast?

[Overview](../README.md) · [Paired tables](decision-tables.md) · [Menus, twins and folds](decision-detail.md) · [Supplement S5–S9](technical-supplement.pdf) · [Mathematics](decision-methods.md) · [Run the calculations](decision-reproduction.md)

**A longer history helped paired ridge choose among forecasts. Even the strongest alternative captured less than a tenth of the estimated opportunity.** At 1,024 rows the primary rule saved 0.00011503 in raw expected loss, about 0.04% of the native forecast’s loss. Giving the rule a further 1,024 rows yielded no clear additional benefit.

Each of **18,432 independent roots** supplied three related displays. Chronos-2 saw 2,048 rows in every display and produced four forecasts, giving **221,184 forecasts** in total. The rule choosing a forecast saw 512, 1,024 or 2,048 rows and no forecasts. Two folds kept the training histories separate from the histories used to evaluate a rule. The full-history rule learned a correction from differences between training twins.

These are new conditional redraws. The [4,096 earlier pairs](redraw.md) informed the design and remain exploratory. The [18,432 matched pairs](fresh-results.md) compare changes to the forecaster itself. No samples are pooled.

## Which comparison answers the question?

One unit is one expected single-pinball loss averaged over eight leads and nine deciles. Positive gains favor the change. To limit the influence of extremes, clip each saving over native at ±0.010 before averaging. All simultaneous limits below refer to that bounded reward. The [paired tables](decision-tables.md) use thousandths to keep small differences legible.

| Rows available to the rule | Bounded gain over best constant | Simultaneous lower limit | Raw risk | Raw saving over N |
| ---: | ---: | ---: | ---: | ---: |
| 512 | −0.00000295 | −0.00002215 | 0.28699607 | −0.00000242 |
| 1,024 | +0.00014319 | +0.00005723 | 0.28687863 | +0.00011503 |
| 2,048 | +0.00013570 | +0.00005100 | 0.28688858 | +0.00010507 |

**Is adapting worthwhile?** Native (N) led the four constants outright on both scales, with raw risk 0.28699366. The raw and bounded gains agree in sign at each window. The two longer rules clear the best constant. At 512 the evidence is inconclusive. The [test against a fixed choice](decision-methods.md) requires all four paired lower limits to clear zero, protecting against an unknown best constant.

**Is more history worthwhile for the same procedure?** The direct gain from 512 to 2,048 was **0.00013865** with paired lower limit **0.00005130**. The first 512 extra rows gained 0.00014614 (lower 0.00005733). The next 1,024 gained −0.00000749 (lower −0.00006191). The changes sum to the direct estimate on the same roots. Its uncertainty uses the paired net change. The raw direct saving was 0.00010749.

**Which option mattered?** At 1,024 rows adding C3 to N and G changed reward by −0.00000211 (lower −0.00003345). Adding W to those three gained 0.00014476 (lower 0.00004788 to nearest, or 47.87 millionths rounded down). W increased the fitted benefit of going from 512 to 1,024 by 0.00014484 (lower 0.00004518). The corresponding raw interaction was 0.00011668. Always choosing W increased raw loss by 0.00152654. Choosing W selectively can pay even when always choosing it hurts.

## Where did the gains come from?

Of 55,296 displays, 15,939 changed action between the shortest and longest windows. On the bounded scale 8,928 improved, 6,985 worsened and 26 tied. The change from N to W alone contributed +0.00013626 to the direct average. These are descriptive contributions. [All three transition tables](decision-tables.md#primary-action-transitions) use the study weights for contributions, with unweighted counts for direction.

The native forecast changed in all 18,432 twin pairs. Compared with N, the raw preference reversed in 4,635 pairs for G, 3,782 for C3 and 5,180 for W. None tied against N. Clipping created 2,145 ties for the best action across the 55,296 displays. The primary rule chose W in 0, 601 and 597 of those ties as visibility grew. Exchanging the full-history choices between twins gave an estimated advantage of 0.00002093 for the original alignment (lower −0.00003693). That leaves the alignment effect unresolved.

## What could an ideal rule do?

An oracle knowing each display’s conditional losses would save **0.00277526** [0.00263172, 0.00292190] over the best fixed choice. It can select only among the four forecasts. This differs from constructing an optimal forecast from the underlying Gaussian law.

| Visible rows | Fraction captured (simultaneous interval) | Bounded regret | Raw regret |
| ---: | ---: | ---: | ---: |
| 512 | −0.11% [−17.99%, 15.42%] | 0.00277821 | 0.00324635 |
| 1,024 | 5.16% [−12.18%, 20.17%] | 0.00263207 | 0.00312890 |
| 2,048 | 4.89% [−12.48%, 19.93%] | 0.00263956 | 0.00313886 |

The percentage intervals above round to nearest and combine separate limits on regret and opportunity. They include zero even when the direct paired lower limit on the gain is positive. At the two shorter windows, some loss may be unavoidable given the visible rows. Their [visible opportunity](decision-tables.md#opportunity-at-each-visibility) has a zero lower bound, leaving capture relative to equal visibility unresolved. At 2,048 the remaining regret is selector error.

The ideal gain from seeing 1,024 instead of 512 rows lies in [0, 0.00243685]. A fitted rule can improve even when the first ideal gain is unresolved. From 1,024 to 2,048 the ideal interval is [0.00042954, 0.00277790]. Directly from 512 to 2,048 it is [0.00113061, 0.00291748]. In the two-action comparison the refined lower bound on remaining ideal value after 1,024 rows is 0.00031139. See [all three menus](decision-tables.md#the-23-numbered-statements).

### Post hoc bound on full-history capture

The original intervals allow a small opportunity and a large regret to occur together. The paired comparisons rule out that combination for both longer windows. [Combining the two bounds](decision-methods.md#post-hoc-bound-on-full-history-capture) gives these simultaneous 95% intervals for the fraction of the full-history opportunity captured by paired ridge.

| Visible rows | Estimated capture | Combined interval |
| ---: | ---: | ---: |
| 512 | −0.11% | [−0.85%, 15.42%] |
| 1,024 | 5.16% | [1.95%, 20.17%] |
| 2,048 | 4.89% | [1.74%, 19.93%] |

**Reading Figure 3.** In panel B the dots give estimated incremental gains in millionths and the triangles mark simultaneous one-sided lower limits. Panel C uses dashed lines for the prespecified intervals and solid lines for the post hoc refinement. The original 512-row lower endpoint is −17.993573979…%. It appears as −17.99% to nearest in the tables here and −18.00% rounded down in the figure and paper. Both displays use the same estimate.

The [new limits](decision-tables.md#post-hoc-bound-on-full-history-capture) round outward to 0.01 percentage point. Only the lower endpoints change before rounding. The two longer rules capture a positive but imprecisely estimated share. At 512 rows harm remains possible. The original decisions stand. These percentages do not establish which window is best or give a guarantee for raw loss.

## Can another method do better?

Both boosting rules and randomized trees also cleared the best fixed action at both longer windows. Direct ridge and the policy tree never cleared it. At 512 none did. Boosting with extra features had the largest observed bounded reward among alternatives at every window. All 15 paired intervals comparing the primary rule to an alternative include zero. The data also leave the incremental benefit of enriching the boosting features unresolved. At both longer windows the primary rule had slightly lower raw risk than randomized trees but lower bounded reward.

The [six history profiles](decision-tables.md#paired-gains-within-each-rule) support both the first and direct gains for the primary rule, both boosting rules and randomized trees. The other two direct gains remain unresolved. No method clears the second step. Neither uniform stepwise improvement nor uniform net improvement follows. These comparisons concern one checkpoint and one synthetic design. They give no guarantee on weather data or on another model.

## Computational cost

All methods reused the same scores. Across two training directions and all windows, the CPU stage for features and fits took 467.48 seconds of process time, with 46.06 seconds of elapsed time for features and 527.40 for fitting and evaluation. The full fit command took 587.02 seconds including validation and file handling. Peak memory was about 2.02 GB.

| Selector | CPU seconds including prediction | Prediction CPU seconds |
| --- | ---: | ---: |
| Primary | 0.72 | Included |
| Direct ridge | 1.97 | 0.34 |
| Matched boosting | 63.28 | 16.91 |
| Enriched boosting | 84.64 | 19.80 |
| Randomized trees | 275.56 | 4.08 |
| Policy tree | 8.33 | Below timer resolution |

The paper reports a separate implementation of the same analysis, with 1.19 CPU seconds for paired ridge and 437.38 for the alternatives. The table above measures the repository implementation. Per-method measurements exclude common feature construction and include model serialization where applicable. These are single-run timings. [Reproduction instructions](decision-reproduction.md) distinguish the offline checks from training or new forecasts.
