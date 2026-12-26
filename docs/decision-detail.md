# Paired ridge by menu, assignment and evaluation fold

[Technical supplement](technical-supplement.pdf) · [Methods](decision-methods.md) · [Main tables](decision-tables.md) · [Rebuild](decision-reproduction.md)

These tables complement Sections S6–S9. Savings, changes and limits here are in **millionths** of expected single-pinball loss. Multiply the thousandths in the main tables by 1,000 to compare. Risks here are in original units. Raw summaries are descriptive. The bounded criterion clips each saving against N at ±0.010 before averaging.

## Menu and history

Savings are relative to native. Each of the 18,432 roots allocates ¼, ¼ and ½ to the three displays. A zero share can reflect an unavailable action. Use [grouped scores](../experiments/history_choice/moments.json) for the unrounded totals.

| Menu | Rows | Risk | Raw | Bounded | N | G | C3 | W |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| NG | 512 | 0.28699606 | −2.40 | −2.88 | 99.71% | 0.29% | 0.00% | 0.00% |
| NG | 1024 | 0.28699370 | −0.04 | 0.54 | 99.43% | 0.57% | 0.00% | 0.00% |
| NG | 2048 | 0.28700123 | −7.57 | −5.05 | 98.93% | 1.07% | 0.00% | 0.00% |
| NGC3 | 512 | 0.28699606 | −2.40 | −2.88 | 99.71% | 0.29% | 0.00% | 0.00% |
| NGC3 | 1024 | 0.28699529 | −1.64 | −1.58 | 99.18% | 0.34% | 0.49% | 0.00% |
| NGC3 | 2048 | 0.28699677 | −3.11 | −2.65 | 98.62% | 0.75% | 0.63% | 0.00% |
| NGC3W | 512 | 0.28699607 | −2.42 | −2.95 | 99.63% | 0.29% | 0.00% | 0.09% |
| NGC3W | 1024 | 0.28687863 | 115.03 | 143.19 | 70.85% | 0.11% | 0.49% | 28.56% |
| NGC3W | 2048 | 0.28688858 | 105.07 | 135.70 | 71.11% | 0.41% | 0.63% | 27.85% |

## Action shares by twin law

The law refers to the twins. Each row includes the third display too. The [reported counts](../experiments/history_choice/assignment.csv) use 36,864 quarter units per assignment (9,216 roots). The grouped data check both assignments combined. Recounting within each assignment requires stored decisions.

| Menu | Rows | Twin law | N | G | C3 | W |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| NG | 512 | L | 99.72% | 0.28% | 0.00% | 0.00% |
| NG | 512 | O | 99.71% | 0.29% | 0.00% | 0.00% |
| NG | 1024 | L | 99.46% | 0.54% | 0.00% | 0.00% |
| NG | 1024 | O | 99.40% | 0.60% | 0.00% | 0.00% |
| NG | 2048 | L | 98.94% | 1.06% | 0.00% | 0.00% |
| NG | 2048 | O | 98.91% | 1.09% | 0.00% | 0.00% |
| NGC3 | 512 | L | 99.72% | 0.28% | 0.00% | 0.00% |
| NGC3 | 512 | O | 99.71% | 0.29% | 0.00% | 0.00% |
| NGC3 | 1024 | L | 99.24% | 0.31% | 0.46% | 0.00% |
| NGC3 | 1024 | O | 99.12% | 0.36% | 0.52% | 0.00% |
| NGC3 | 2048 | L | 98.59% | 0.77% | 0.64% | 0.00% |
| NGC3 | 2048 | O | 98.65% | 0.73% | 0.62% | 0.00% |
| NGC3W | 512 | L | 99.61% | 0.28% | 0.00% | 0.11% |
| NGC3W | 512 | O | 99.64% | 0.29% | 0.00% | 0.07% |
| NGC3W | 1024 | L | 71.21% | 0.09% | 0.46% | 28.25% |
| NGC3W | 1024 | O | 70.49% | 0.14% | 0.52% | 28.86% |
| NGC3W | 2048 | L | 71.28% | 0.41% | 0.64% | 27.67% |
| NGC3W | 2048 | O | 70.94% | 0.41% | 0.62% | 28.04% |

## Conditional twin diagnostics

A switch means the raw saving versus N changed sign strictly. SE is the marginal standard error of its proportion, with equal fixed stratum weights for the mixture. Near counts use absolute raw savings below 0.001 on each twin. Changes are second minus first and their absolute values. K is half the smaller absolute bounded saving on switches and zero otherwise.

| Edit | Law | Switches | Rate | SE | Near 1 | Near 2 | Change | Absolute | K |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| G | L | 2139/9216 | 23.21% | 0.44% | 647 | 626 | 74.75 | 7115.82 | 312.52 |
| G | O | 2496/9216 | 27.08% | 0.46% | 765 | 780 | 122.94 | 6520.30 | 343.47 |
| G | Both | 4635/18432 | 25.15% | 0.32% | 1412 | 1406 | 98.85 | 6818.06 | 328.00 |
| C3 | L | 1530/9216 | 16.60% | 0.39% | 449 | 465 | 25.74 | 6732.78 | 236.34 |
| C3 | O | 2252/9216 | 24.44% | 0.45% | 665 | 631 | 56.16 | 6879.08 | 322.54 |
| C3 | Both | 3782/18432 | 20.52% | 0.30% | 1114 | 1096 | 40.95 | 6805.93 | 279.44 |
| W | L | 2851/9216 | 30.94% | 0.48% | 1659 | 1656 | 61.16 | 4166.39 | 243.66 |
| W | O | 2329/9216 | 25.27% | 0.45% | 1566 | 1579 | 51.49 | 3483.35 | 155.86 |
| W | Both | 5180/18432 | 28.10% | 0.33% | 3225 | 3235 | 56.32 | 3824.87 | 199.76 |

## Gains over fixed actions

Bounded and raw savings compare the primary rule with the indicated constant. Average the two held-out fold limits before rounding. The minimum across constants supplies the simultaneous lower limit against the best constant. Individual rows do not have joint coverage. These displays round to nearest. The supplement rounds limits outward.

| Rows | Fixed | Raw | Bounded | Lower 1 | Lower 2 | Average lower |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 512 | N | −2.42 | −2.95 | −26.18 | −18.11 | −22.15 |
| 512 | G | 5140.02 | 3305.71 | 3087.81 | 3023.23 | 3055.52 |
| 512 | C3 | 8107.25 | 4630.51 | 4400.49 | 4337.77 | 4369.13 |
| 512 | W | 1524.12 | 1297.80 | 1121.45 | 1149.24 | 1135.35 |
| 1024 | N | 115.03 | 143.19 | 46.78 | 67.67 | 57.23 |
| 1024 | G | 5257.46 | 3451.85 | 3213.13 | 3161.39 | 3187.26 |
| 1024 | C3 | 8224.69 | 4776.65 | 4515.49 | 4466.69 | 4491.09 |
| 1024 | W | 1641.57 | 1443.94 | 1281.76 | 1320.63 | 1301.20 |
| 2048 | N | 105.07 | 135.70 | 34.48 | 67.53 | 51.00 |
| 2048 | G | 5247.51 | 3444.36 | 3200.45 | 3162.28 | 3181.37 |
| 2048 | C3 | 8214.74 | 4769.16 | 4503.15 | 4467.48 | 4485.32 |
| 2048 | W | 1631.61 | 1436.45 | 1267.38 | 1318.60 | 1292.99 |

## Reading the transition tables

In the [three matrices](decision-tables.md#primary-action-transitions) read from rows to columns. For 512 → 2,048, N → W accounts for 5,104.50 / 18,432 = 27.7% of the weight. Its bounded contribution of 0.13626 thousandths equals 136.26 millionths. The denominator includes unchanged decisions. Gains include all offsets. The 2,716 returns among 55,296 displays carry 3,629 of 73,728 quarter units (4.92%). The weighted return count was reported separately from the grouped scores and requires linked decisions to recount.

Clipping introduced ties on 2,145 displays. At 512, 1,024 and 2,048 rows the rule picked W on 0, 601 and 597 of those displays. A narrower reported count requires W itself to move from strictly below the raw maximum to sharing the bounded maximum. This happened on 126 displays, with W selected on 0, 88 and 88 respectively. This count also requires paired records.
