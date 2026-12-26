# Paired decision tables

[Interpretation](decision-results.md) · [Methods](decision-methods.md) · [Reproduce](decision-reproduction.md) · [Grouped inputs](../experiments/history_choice/moments.json)

All loss quantities below are **thousandths of one expected single-pinball loss**. Divide by 1,000 for the original units. Positive gains favor the first named rule. The bounded reward clips each saving versus native at ±0.010 before averaging. Raw columns keep the same decisions and omit clipping. Only the stated bounded limits share the 95% simultaneous guarantee. Endpoints are rounded for display. Decisions use the unrounded values.

## Always choosing one forecast

Risk is the absolute raw loss. The two savings columns use N as the baseline. Oracle regret compares each constant with the best bounded action on each display.

| Action | Risk | Raw saving | Bounded saving | Oracle regret | Regret interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| N | 286.99366 | 0.00000 | 0.00000 | 2.77526 | [2.63172, 2.92190] |
| G | 292.13609 | −5.14243 | −3.30867 | 6.08392 | [5.78852, 6.38480] |
| C3 | 295.10332 | −8.10967 | −4.63347 | 7.40872 | [7.09759, 7.72348] |
| W | 288.52019 | −1.52654 | −1.30075 | 4.07601 | [3.81910, 4.34121] |

Best observed bounded choice **N**. Best observed raw choice **N**. The bounded opportunity is **2.77526** [2.63172, 2.92190]. The descriptive raw opportunity is 3.24393. Raw oracle risk is 283.74973.

## Learning to choose

Gain compares each rule with the best observed constant on the indicated scale. The lower limit targets its advantage over the population-best constant. Capture divides bounded gain by the common opportunity. A negative fraction means harm.

### 512 observations

| Selector | Risk | Raw gain | Gain | Lower | Regret | Capture |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | 286.99607 | −0.00242 | −0.00295 | −0.02215 | 2.77821 | −0.11% |
| Direct ridge | 286.99607 | −0.00242 | −0.00295 | −0.02859 | 2.77821 | −0.11% |
| Matched boosting | 286.98869 | 0.00496 | 0.00351 | −0.02928 | 2.77175 | 0.13% |
| Enriched boosting | 286.98697 | 0.00668 | 0.00502 | −0.02769 | 2.77023 | 0.18% |
| Randomized trees | 286.99366 | 0.00000 | 0.00000 | −0.01844 | 2.77526 | 0.00% |
| Policy tree | 286.99366 | 0.00000 | 0.00000 | −0.01844 | 2.77526 | 0.00% |

Primary minus each alternative in bounded reward, with paired two-sided limits. A negative gap favors the alternative. The last row uses the minimum across five gaps.

| Alternative | Gap | Paired interval | Raw gap |
| --- | ---: | ---: | ---: |
| Direct ridge | 0.00000 | [−0.03689, 0.03689] | 0.00000 |
| Matched boosting | −0.00646 | [−0.05407, 0.04118] | −0.00738 |
| Enriched boosting | −0.00798 | [−0.05552, 0.03960] | −0.00910 |
| Randomized trees | −0.00295 | [−0.04352, 0.03763] | −0.00242 |
| Policy tree | −0.00295 | [−0.04352, 0.03763] | −0.00242 |
| Best of five | −0.00798 | [−0.05552, 0.03689] | −0.00910 |

Highest observed bounded reward among alternatives — Enriched boosting. Enriched minus matched boosting is 0.00152 [−0.09367, 0.09670], with raw difference 0.00172.

### 1,024 observations

| Selector | Risk | Raw gain | Gain | Lower | Regret | Capture |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | 286.87863 | 0.11503 | 0.14319 | 0.05723 | 2.63207 | 5.16% |
| Direct ridge | 286.95266 | 0.04100 | 0.08821 | −0.02213 | 2.68705 | 3.18% |
| Matched boosting | 286.77801 | 0.21565 | 0.23287 | 0.12524 | 2.54239 | 8.39% |
| Enriched boosting | 286.76745 | 0.22620 | 0.23771 | 0.12947 | 2.53754 | 8.57% |
| Randomized trees | 286.87898 | 0.11468 | 0.15820 | 0.04050 | 2.61706 | 5.70% |
| Policy tree | 286.95737 | 0.03628 | 0.07937 | −0.02063 | 2.69589 | 2.86% |

Primary minus each alternative in bounded reward, with paired two-sided limits. A negative gap favors the alternative. The last row uses the minimum across five gaps.

| Alternative | Gap | Paired interval | Raw gap |
| --- | ---: | ---: | ---: |
| Direct ridge | 0.05498 | [−0.03495, 0.14463] | 0.07403 |
| Matched boosting | −0.08968 | [−0.18368, 0.00476] | −0.10062 |
| Enriched boosting | −0.09452 | [−0.19054, 0.00196] | −0.11117 |
| Randomized trees | −0.01501 | [−0.10764, 0.07769] | 0.00035 |
| Policy tree | 0.06382 | [−0.04270, 0.17004] | 0.07875 |
| Best of five | −0.09452 | [−0.19054, 0.00196] | −0.11117 |

Highest observed bounded reward among alternatives — Enriched boosting. Enriched minus matched boosting is 0.00484 [−0.18564, 0.19530], with raw difference 0.01056.

### 2,048 observations

| Selector | Risk | Raw gain | Gain | Lower | Regret | Capture |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | 286.88858 | 0.10507 | 0.13570 | 0.05100 | 2.63956 | 4.89% |
| Direct ridge | 286.95612 | 0.03754 | 0.08248 | −0.02678 | 2.69278 | 2.97% |
| Matched boosting | 286.78855 | 0.20511 | 0.22539 | 0.11767 | 2.54986 | 8.12% |
| Enriched boosting | 286.77794 | 0.21572 | 0.23121 | 0.12259 | 2.54405 | 8.33% |
| Randomized trees | 286.89139 | 0.10227 | 0.14639 | 0.02871 | 2.62886 | 5.27% |
| Policy tree | 286.95598 | 0.03768 | 0.08735 | −0.01782 | 2.68791 | 3.15% |

Primary minus each alternative in bounded reward, with paired two-sided limits. A negative gap favors the alternative. The last row uses the minimum across five gaps.

| Alternative | Gap | Paired interval | Raw gap |
| --- | ---: | ---: | ---: |
| Direct ridge | 0.05322 | [−0.03876, 0.14494] | 0.06753 |
| Matched boosting | −0.08970 | [−0.18589, 0.00694] | −0.10003 |
| Enriched boosting | −0.09551 | [−0.19261, 0.00207] | −0.11065 |
| Randomized trees | −0.01070 | [−0.10638, 0.08504] | 0.00281 |
| Policy tree | 0.04835 | [−0.05778, 0.15425] | 0.06740 |
| Best of five | −0.09551 | [−0.19261, 0.00207] | −0.11065 |

Highest observed bounded reward among alternatives — Enriched boosting. Enriched minus matched boosting is 0.00581 [−0.18795, 0.19955], with raw difference 0.01061.

## Opportunity at each visibility

The oracle can choose separately for every display. The first interval measures how much of that full opportunity the primary rule captures. The last three columns instead use an ideal chooser restricted to the same visible rows as the rule. A zero lower denominator leaves the corresponding fraction unresolved.

| Rows | Capture interval | Regret interval | Visible opportunity | Remaining error | Visible capture |
| --- | ---: | ---: | ---: | ---: | ---: |
| 512 | [−17.99%, 15.42%] | [2.47136, 3.10527] | [0.00000, 1.79129] | [0.00000, 1.97466] | unresolved |
| 1024 | [−12.18%, 20.17%] | [2.33256, 2.95220] | [0.00000, 2.49237] | [0.00000, 2.52266] | unresolved |
| 2048 | [−12.48%, 19.93%] | [2.33967, 2.96005] | [2.63172, 2.92190] | [2.33967, 2.96005] | [−12.48%, 19.93%] |

## Post hoc bound on full-history capture

For paired ridge only, intersect the original capture interval above with the lower limit implied by the paired gain over the best constant. Both hold on the same simultaneous 95% event. The original table and point estimates round to nearest. In this panel lower limits round down and upper limits round up to 0.01 percentage point. The upper endpoint is unchanged before rounding. [Derivation and scope](decision-methods.md#post-hoc-bound-on-full-history-capture)

| Rows | Captured | Paired lower limit | Combined interval |
| --- | ---: | ---: | ---: |
| 512 | −0.11% | −0.85% | [−0.85%, 15.42%] |
| 1024 | 5.16% | 1.95% | [1.95%, 20.17%] |
| 2048 | 4.89% | 1.74% | [1.74%, 19.93%] |

## Paired gains within each rule

Each cell reports the bounded gain, its simultaneous lower limit and the raw gain, in that order. Positive values favor the longer history. The direct gain is the sum of the adjacent gains on the same roots. Its bound uses the paired net change.

| Selector | 512 → 1,024 | 1,024 → 2,048 | 512 → 2,048 |
| --- | ---: | ---: | ---: |
| Primary | 0.14614 / 0.05733 / 0.11744 | −0.00749 / −0.06191 / −0.00995 | 0.13865 / 0.05130 / 0.10749 |
| Direct ridge | 0.09116 / −0.02593 / 0.04342 | −0.00574 / −0.07668 / −0.00346 | 0.08543 / −0.03029 / 0.03996 |
| Matched boosting | 0.22936 / 0.11536 / 0.21068 | −0.00748 / −0.07557 / −0.01054 | 0.22189 / 0.10766 / 0.20014 |
| Enriched boosting | 0.23269 / 0.11791 / 0.21952 | −0.00650 / −0.07566 / −0.01048 | 0.22618 / 0.11080 / 0.20904 |
| Randomized trees | 0.15820 / 0.03192 / 0.11468 | −0.01181 / −0.07516 / −0.01241 | 0.14639 / 0.02015 / 0.10227 |
| Policy tree | 0.07937 / −0.02789 / 0.03628 | 0.00798 / −0.06683 / 0.00140 | 0.08735 / −0.02475 / 0.03768 |

Across all six rules the smallest adjacent lower limit is −0.07668 (uniform stepwise gain unresolved). The smallest direct lower limit is −0.03029 (uniform net gain unresolved).

## The 23 numbered statements

For witnesses, the mean and limit refer to the observable quantity, before converting to an ideal bound. Statements 21–23 use the minimum over four paired comparisons. Their raw columns take the minimum on the raw scale. See the [error allocation](decision-methods.md#which-uncertainty-statements-hold-together).

| Statement | Mean | Raw | Limit | Direction |
| --- | ---: | ---: | ---: | ---: |
| 1. Binary twin witness | 0.32800 | 0.33354 | 0.30169 | lower |
| 2. Binary first gain | 0.00342 | 0.00236 | −0.01750 | lower |
| 3. Three-action first gain | 0.00130 | 0.00077 | −0.03014 | lower |
| 4. Four-action first gain | 0.14614 | 0.11744 | 0.05733 | lower |
| 5. Binary first witness | −0.01649 | −0.02520 | −0.03655 | lower |
| 6. Three-action first witness | −0.03380 | −0.05106 | −0.06635 | lower |
| 7. Four-action first witness | −0.83962 | −1.09170 | −0.95226 | lower |
| 8. Add C3 at 1,024 | −0.00211 | −0.00159 | −0.03345 | lower |
| 9. Add W at 1,024 | 0.14476 | 0.11666 | 0.04788 | lower |
| 10. First gain with W minus without W | 0.14484 | 0.11668 | 0.04518 | lower |
| 11. Binary regret at 512 | 1.53330 | 1.85680 | 1.63986 | upper |
| 12. Three-action upper witness | 1.41732 | 1.82388 | 1.54910 | upper |
| 13. Four-action upper witness | 2.29600 | 2.73321 | 2.43685 | upper |
| 14. Four-action twin witness | 0.48221 | 0.51313 | 0.42954 | lower |
| 15. Four-action second gain | −0.00749 | −0.00995 | −0.06191 | lower |
| 16. Four-action regret at 1,024 | 2.63207 | 3.12890 | 2.77790 | upper |
| 17. Twin action exchange | 0.02093 | 0.02559 | −0.03693 | lower |
| 18. Direct lower witness | 1.21218 | 1.32771 | 1.13061 | lower |
| 19. Four-action direct gain | 0.13865 | 0.10749 | 0.05130 | lower |
| 20. Four-action regret at 512 | 2.77821 | 3.24635 | 2.91748 | upper |
| 21. Best constant gap at 512 | −0.00295 | −0.00242 | −0.02215 | lower |
| 22. Best constant gap at 1,024 | 0.14319 | 0.11503 | 0.05723 | lower |
| 23. Best constant gap at 2,048 | 0.13570 | 0.10507 | 0.05100 | lower |

The refined binary residual lower limit is 0.31139.

| Menu | More history | Ideal gain interval |
| --- | ---: | ---: |
| N, G | 512 → 1,024 | [0.00000, 1.32847] |
| N, G, C3 | 512 → 1,024 | [0.00000, 1.54910] |
| All four | 512 → 1,024 | [0.00000, 2.43685] |
| All four | 1,024 → 2,048 | [0.42954, 2.77790] |
| All four | 512 → 2,048 | [1.13061, 2.91748] |

### What changes when the menu grows?

Each row compares a fitted rule with its counterpart on a smaller menu. The interaction is the second gain minus the first. Only the W interaction has a dedicated simultaneous lower limit.

| Action added | Gain at 512 | Gain at 1,024 | Interaction | Raw interaction |
| --- | ---: | ---: | ---: | ---: |
| C3 | 0.00000 | −0.00211 | −0.00211 | −0.00159 |
| W | −0.00007 | 0.14476 | 0.14484 | 0.11668 |

## Action use

Each row gives shares in the order N, G, C3 and W. The two twins each carry weight ¼ and the third display carries ½. The final column is agreement with the primary rule.

| Rule | Rows | N | G | C3 | W | Agreement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | 512 | 99.63% | 0.29% | 0.00% | 0.09% | 100.00% |
| Direct ridge | 512 | 99.63% | 0.29% | 0.00% | 0.09% | 100.00% |
| Matched boosting | 512 | 98.78% | 0.15% | 0.01% | 1.05% | 98.50% |
| Enriched boosting | 512 | 98.83% | 0.15% | 0.02% | 1.00% | 98.54% |
| Randomized trees | 512 | 100.00% | 0.00% | 0.00% | 0.00% | 99.63% |
| Policy tree | 512 | 100.00% | 0.00% | 0.00% | 0.00% | 99.63% |
| Primary | 1024 | 70.85% | 0.11% | 0.49% | 28.56% | 100.00% |
| Direct ridge | 1024 | 69.38% | 0.39% | 0.00% | 30.23% | 85.13% |
| Matched boosting | 1024 | 74.71% | 0.08% | 0.44% | 24.77% | 83.50% |
| Enriched boosting | 1024 | 73.93% | 0.07% | 0.46% | 25.55% | 82.77% |
| Randomized trees | 1024 | 64.33% | 0.00% | 0.04% | 35.63% | 84.84% |
| Policy tree | 1024 | 76.45% | 0.00% | 0.00% | 23.55% | 77.28% |
| Primary | 2048 | 71.11% | 0.41% | 0.63% | 27.85% | 100.00% |
| Direct ridge | 2048 | 69.61% | 0.54% | 0.02% | 29.83% | 83.09% |
| Matched boosting | 2048 | 74.00% | 0.14% | 0.34% | 25.52% | 81.47% |
| Enriched boosting | 2048 | 72.74% | 0.09% | 0.45% | 26.72% | 81.21% |
| Randomized trees | 2048 | 64.35% | 0.00% | 0.05% | 35.60% | 82.23% |
| Policy tree | 2048 | 72.38% | 0.00% | 0.00% | 27.62% | 76.62% |

## Primary action transitions

Rows give the shorter-history action and columns the longer-history action. Each cell shows **root equivalents / bounded contribution / raw contribution**. Contributions use the whole sample as denominator, so the off-diagonal entries sum to the corresponding paired gain before rounding. A return means the 2,048 choice equals the 512 choice after a change at 1,024.

### 512 → 1,024

| From ↓ / to → | N | G | C3 | W |
| --- | ---: | ---: | ---: | ---: |
| N | 13,046.50 / 0.00000 / 0.00000 | 17.50 / 0.00042 / −0.00103 | 66.50 / 0.00156 / 0.00332 | 5,232.50 / 0.14187 / 0.11166 |
| G | 4.00 / 0.00012 / 0.00006 | 3.00 / 0.00000 / 0.00000 | 23.00 / 0.00094 / 0.00267 | 23.00 / 0.00088 / 0.00041 |
| C3 | 0.00 / 0.00000 / 0.00000 | 0.00 / 0.00000 / 0.00000 | 0.00 / 0.00000 / 0.00000 | 0.00 / 0.00000 / 0.00000 |
| W | 8.00 / 0.00035 / 0.00035 | 0.00 / 0.00000 / 0.00000 | 0.00 / 0.00000 / 0.00000 | 8.00 / 0.00000 / 0.00000 |

Changed displays by clipped reward, unweighted — 7,042 worse, 29 tied, 9,004 better.

Changed displays by raw reward, unweighted — 7,051 worse, 0 tied, 9,024 better.

### 1,024 → 2,048

| From ↓ / to → | N | G | C3 | W |
| --- | ---: | ---: | ---: | ---: |
| N | 12,200.00 / 0.00000 / 0.00000 | 52.25 / −0.00504 / −0.00814 | 51.00 / 0.00084 / 0.00021 | 755.25 / 0.00101 / −0.00788 |
| G | 3.75 / 0.00085 / 0.00254 | 14.25 / 0.00000 / 0.00000 | 2.25 / −0.00028 / −0.00014 | 0.25 / 0.00009 / 0.00021 |
| C3 | 23.00 / 0.00168 / 0.00311 | 4.00 / 0.00010 / 0.00013 | 62.50 / 0.00000 / 0.00000 | 0.00 / 0.00000 / 0.00000 |
| W | 880.00 / −0.00688 / −0.00034 | 5.00 / 0.00015 / 0.00034 | 0.00 / 0.00000 / 0.00000 | 4,378.50 / 0.00000 / 0.00000 |

Changed displays by clipped reward, unweighted — 2,679 worse, 6 tied, 2,657 better.

Changed displays by raw reward, unweighted — 2,680 worse, 0 tied, 2,662 better.

### 512 → 2,048

| From ↓ / to → | N | G | C3 | W |
| --- | ---: | ---: | ---: | ---: |
| N | 13,094.00 / 0.00000 / 0.00000 | 69.50 / −0.00372 / −0.00615 | 95.00 / 0.00362 / 0.00520 | 5,104.50 / 0.13626 / 0.10385 |
| G | 4.75 / 0.00032 / 0.00056 | 6.00 / 0.00000 / 0.00000 | 20.75 / 0.00075 / 0.00290 | 21.50 / 0.00102 / 0.00072 |
| C3 | 0.00 / 0.00000 / 0.00000 | 0.00 / 0.00000 / 0.00000 | 0.00 / 0.00000 / 0.00000 | 0.00 / 0.00000 / 0.00000 |
| W | 8.00 / 0.00040 / 0.00040 | 0.00 / 0.00000 / 0.00000 | 0.00 / 0.00000 / 0.00000 | 8.00 / 0.00000 / 0.00000 |

Changed displays by clipped reward, unweighted — 6,985 worse, 26 tied, 8,928 better.

Changed displays by raw reward, unweighted — 6,991 worse, 0 tied, 8,948 better.

Returns across all three windows — 2,716 displays.
