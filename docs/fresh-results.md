# What changed on 18,432 fresh paired histories?

**Doubling companion contributions helped without target recurrence and hurt with recurrence.** Compared with the unmodified Chronos-2 forecast (N), the intervention (G) lowered expected loss by 2.75% in the task without recurrence (L) and raised it by 1.83% with recurrence (O). Both directions agree with the [initial 512 pairs](controls.md). The ranking against a second intervention changed in O.

C3 scales the entire cross-series attention output at the same coefficient total as G. **C3 beat G in O by 0.0001795 single-pinball units**, just 0.062% of the original forecast’s loss. The marginal interval excludes zero. The unmodified forecast still beat both alternatives at each length. A fourth forecast (W) doubles the companion odds and keeps the total weight at one.

[Paper and evidence map](paper-map.md) · [Run the experiment](fresh.md) · [Study design](studies.md) · [Historical evidence](controls.md)

<picture>
  <source media="(max-width: 760px)" srcset="figures/matched-effects-mobile.png">
  <img src="figures/matched-effects.png" width="100%" alt="In both samples G and C3 help in L and hurt in O. W hurts in both. G beats C3 in L. In O the new paired average favors C3, with opposite rankings at the two lengths.">
</picture>

Open points show 512 initial pairs and filled points show the 18,432 new pairs. Panels A and B give marginal paired 95% intervals, some narrower than the markers. In B, positive values within a task favor G. O − L compares the two advantages. The lines in C connect only the two observed lengths. All three panels use thousandths of single-pinball loss. [Historical and new estimates](#what-carried-over-from-the-historical-experiment) · [Phone layout](figures/matched-effects-mobile.png)

## Four risks on the same histories

Each of 18,432 independent pairs includes both tasks, both context lengths and all four forecasts. Loss is conditional expected single pinball, averaged over leads 1–8 and nine deciles. Average lengths within a pair before averaging pairs. L has recurrence 0 and O has recurrence 0.6. Lower risk is better.

The tables below give estimates and marginal paired 95% intervals from the primary 10,000 resamples unless marked otherwise. Each resample keeps all observations from a pair together. A positive saving favors the second arm in each subtraction. Percentages divide the saving by the risk of the original forecast for that law.

| Absolute risk | L | O |
| --- | ---: | ---: |
| N · unmodified | +0.2948049 [+0.2945156, +0.2951011] | +0.2915097 [+0.2912758, +0.2917451] |
| W · doubled companion odds | +0.2979286 [+0.2976205, +0.2982435] | +0.2945439 [+0.2942956, +0.2947942] |
| C3 · whole output | +0.2876420 [+0.2874206, +0.2878686] | +0.2966570 [+0.2963896, +0.2969333] |
| G · companions | +0.2867109 [+0.2864953, +0.2869304] | +0.2968366 [+0.2965615, +0.2971170] |

| Saving or interaction | L | O |
| --- | ---: | ---: |
| S = N − G | +0.0080940 [+0.0079307, +0.0082619] | −0.0053269 [−0.0054806, −0.0051765] |
| C = N − C3 | +0.0071629 [+0.0070063, +0.0073235] | −0.0051474 [−0.0053092, −0.0049905] |
| M = W − C3 | +0.0102866 [+0.0101116, +0.0104669] | −0.0021132 [−0.0022916, −0.0019403] |
| A = N − W | −0.0031237 [−0.0031810, −0.0030669] | −0.0030342 [−0.0031043, −0.0029654] |
| B = C3 − G | +0.0009311 [+0.0008837, +0.0009788] | −0.0001795 [−0.0002457, −0.0001133] |
| I = B − A | +0.0040548 [+0.0039814, +0.0041285] | +0.0028547 [+0.0027944, +0.0029141] |

Relative to the original forecast, C3 reduced loss by 2.43% in L and increased loss by 1.77% in O. W raised loss by 1.06% in L and 1.04% in O. These percentages are point estimates. The intervals in the table come from resampling the paired within-pair differences directly. Subtracting separate risk limits would discard the pairing.

In L the switch from N to W hurt while the switch from C3 to G helped. In O both switches hurt on average. A positive I in O means that the second penalty was smaller. As a percentage of the original forecast’s loss, G’s advantage over C3 was 0.316% in L and −0.062% in O.

[Additional paired chart of A, B and I in thousandths](figures/fresh.svg) · [Phone layout](figures/fresh-mobile.svg)

## Where do the forecasts fall between the two oracles?

The continuous Gaussian reference has optimal expected single-pinball loss **R₀* = 0.30865923** with the target alone and **R₁* = 0.25452692** with both companions. Their difference **Vpred = 0.05413231** is common to both tasks. R₀* is the target-only optimum. No target-only Chronos-2 run enters this calculation. The model risks use a plug-in score on rounded histories.

For forecast f, define η(f) = (R₀* − R(f)) / Vpred = 1 − (R(f) − R₁*) / Vpred. The target-only optimum sets zero and the full optimum sets one. This descriptive comparison can fall outside [0, 1]. It measures relative position in loss units and cannot measure the fraction of information used or identify a causal pathway.

| Task | Native 100η(N) | Amplified 100η(G) | Change in percentage points | Saving relative to N |
| --- | ---: | ---: | ---: | ---: |
| L · no recurrence | 25.59% | 40.55% | +14.95 | +2.75% |
| O · recurrence | 31.68% | 21.84% | −9.84 | −1.83% |

Both native risks lie below R₀*. Native performance on this scale is stronger with recurrence, where amplification hurts. These are averages across histories and two equally weighted lengths. A native risk by itself says nothing about the direction of the forecast change or its cost on a new history.

**Three denominators.** Write S = R(N) − R(G). The change above is 100 S / Vpred, computed before rounding the two levels. Native-relative saving is 100 S / R(N). The initial study’s percentage of the remaining gap closed uses 100 S / (R(N) − R₁*). Each answers a different question.

Run `python comparisons.py` from the repository root. The [calculation](../comparisons.py) reads the [risk levels above](#four-risks-on-the-same-histories) at seven decimal places. Each can differ from its unrounded value by up to 0.00000005, or less than 0.0001 percentage points on this scale. The change uses the mean of the two length-specific S estimates in [the paired summary](threeway.json). Their average must agree with the difference of the printed risks within 0.0000001, allowing for floating-point arithmetic. The table gives descriptive points only.

## Why the context length matters

The prespecified secondary comparison was B in O, averaged equally across the nested lengths. The shorter context is the suffix of the longer one. The two estimates come from the same histories. They describe the average without adding tests to the original eight.

| Context and contrast | L | O |
| --- | ---: | ---: |
| 512 · N − G | +0.0080739 [+0.0078502, +0.0083090] | −0.0053092 [−0.0055213, −0.0051029] |
| 2,048 · N − G | +0.0081141 [+0.0079339, +0.0082938] | −0.0053446 [−0.0055007, −0.0051866] |
| 512 · C3 − G | +0.0001368 [+0.0000674, +0.0002070] | −0.0017018 [−0.0017988, −0.0016054] |
| 2,048 · C3 − G | +0.0017254 [+0.0016730, +0.0017772] | +0.0013428 [+0.0012734, +0.0014128] |

G lost to the unmodified model at both lengths in O. Against C3 it lost at 512 and won at 2,048. Their average favors C3. This comparison does not establish a rule for choosing a context length.

### How does recurrence change the context effect?

**Longer context shifted the comparison toward G more under recurrence.** We chose this question after inspecting the four B estimates above. This exploratory analysis uses the same 18,432 pairs and leaves the eight planned tests unchanged.

For each pair, B = C3 − G compares losses. S = N − G and C = N − C3 measure savings against the original forecast. Within each law, D is the change from 512 to 2,048 observations. J is the change in O minus the change in L. All entries use single-pinball units with no factorial divisor. The intervals are marginal paired 95% limits, without adjustment for choosing this question.

| Quantity | Estimate | 10,000 draws | 100,000 draws |
| --- | ---: | ---: | ---: |
| B · D in L | +0.00158857 | [+0.00150889, +0.00166556] | [+0.00150981, +0.00166785] |
| B · D in O | +0.00304461 | [+0.00294230, +0.00314701] | [+0.00294290, +0.00314697] |
| B · J | +0.00145604 | [+0.00133812, +0.00157710] | [+0.00133571, +0.00157546] |
| S · D in L | +0.00004018 | [−0.00021075, +0.00028744] | [−0.00020530, +0.00028403] |
| S · D in O | −0.00003536 | [−0.00024060, +0.00017010] | [−0.00023853, +0.00016797] |
| S · J | −0.00007553 | [−0.00038554, +0.00023679] | [−0.00038563, +0.00023565] |
| C · D in L | −0.00154840 | [−0.00179267, −0.00130066] | [−0.00179063, −0.00130614] |
| C · D in O | −0.00307997 | [−0.00327374, −0.00288863] | [−0.00327379, −0.00288683] |
| C · J | −0.00153157 | [−0.00183621, −0.00122439] | [−0.00183799, −0.00122565] |

<picture>
  <source media="(max-width: 760px)" srcset="figures/paired-changes-mobile.png">
  <img src="figures/paired-changes.png" width="100%" alt="In thousandths, the paired interactions are −0.07553 for G, −1.53157 for C3 and +1.45604 for G relative to C3. Only the G interval crosses zero.">
</picture>

The plot uses **thousandths** and the 10,000-draw limits in the table. The interval for J_B comes from paired draws of J_S − J_C. Subtracting separate interval endpoints would discard their covariance.

C3 lost more ground against the original forecast in O than in L. Its signed contribution to J for B is −J_C = +0.00153157. The estimate for G, J_S = −0.00007553, offsets that slightly. Its interval spans zero, leaving both signs possible. These contributions add to J_B = +0.00145604 (SD across pairs 0.00830295, SE 0.00006116). They describe a loss difference, without attributing causal shares. G still lost to the unmodified model at both lengths in O.

The O minus L gap in B narrowed from −0.00183869 to −0.00038265. Subtracting these gaps gives J_B. **Averaging** them gives the previously reported ΔB of −0.00111067. The within-law comparison I and the ratio ΔC/ΔS below address separate questions. The sign reversal in O comes from the separate estimates at the two lengths. J_B alone cannot establish a reversal, useful memory, extra predictive information or a mechanism.

[Inspect all 23 estimates and the covariance matrices](threeway.json) · [Check the arithmetic or rerun on a sealed bank](fresh.md#paired-context-interaction-on-cpu)

### What if long contexts are more frequent?

For a fixed share w of long contexts under recurrence, the average advantage of G over C3 is B(w) = (1 − w) B(O, 512) + w B(O, 2048). The equal mixture gives **−0.00017954**, favoring C3. Setting this line to zero gives w* = −B(O, 512) / (B(O, 2048) − B(O, 512)) = 0.55897. The break-even share is about **55.9%**. Larger shares favor G in this point comparison.

This exploratory calculation mixes only the two observed lengths in externally fixed proportions. It provides no threshold for an intermediate length, adaptive selection rule or new test. N has lower estimated loss at both endpoints and throughout the mixture.

## What carried over from the historical experiment?

The historical O estimate for B was positive and uncertain. On the fresh histories its sign reversed. The fresh estimate lies within the earlier interval. The table compares separate estimates, with no pooling or test of the difference between samples.

| Law and contrast | Historical · 512 roots | Fresh · 18,432 roots |
| --- | ---: | ---: |
| L.S | +0.0086028 [+0.0076647, +0.0095917] | +0.0080940 [+0.0079307, +0.0082619] |
| O.S | −0.0050403 [−0.0059897, −0.0040845] | −0.0053269 [−0.0054806, −0.0051765] |
| L.A | −0.0029387 [−0.0032666, −0.0026136] | −0.0031237 [−0.0031810, −0.0030669] |
| O.A | −0.0029523 [−0.0033646, −0.0025284] | −0.0030342 [−0.0031043, −0.0029654] |
| L.B | +0.0007170 [+0.0004135, +0.0010096] | +0.0009311 [+0.0008837, +0.0009788] |
| O.B | +0.0001033 [−0.0003031, +0.0005071] | −0.0001795 [−0.0002457, −0.0001133] |
| L.I | +0.0036557 [+0.0032189, +0.0040857] | +0.0040548 [+0.0039814, +0.0041285] |
| O.I | +0.0030555 [+0.0026869, +0.0034288] | +0.0028547 [+0.0027944, +0.0029141] |

The change in generic amplification savings, ΔC, divided by the change in G savings, ΔS, is **91.72%** on the fresh draws (marginal interval 91.17% to 92.27%). Historically it was 95.50%. Both contrasts are negative. Their ratio describes co-movement across tasks. It cannot identify a causal pathway or establish equivalence.

## Changes between laws

Δ means O minus L, computed within root. ΔB = ΔS − ΔC measures the change in G’s advantage over C3. I compares two effects within a law. Intervals use the paired change in each draw. The 100,000-draw stream measures sensitivity to resampling noise on the same roots.

| Difference | 10,000 draws | 100,000 draws |
| --- | ---: | ---: |
| A | +0.0000894 [−0.0000019, +0.0001811] | +0.0000894 [−0.0000005, +0.0001805] |
| B | −0.0011107 [−0.0011849, −0.0010374] | −0.0011107 [−0.0011839, −0.0010367] |
| I | −0.0012001 [−0.0012909, −0.0011098] | −0.0012001 [−0.0012911, −0.0011092] |
| S | −0.0134210 [−0.0136516, −0.0131990] | −0.0134210 [−0.0136450, −0.0131951] |
| M | −0.0123997 [−0.0126637, −0.0121439] | −0.0123997 [−0.0126594, −0.0121401] |
| N | −0.0032953 [−0.0036207, −0.0029837] | −0.0032953 [−0.0036147, −0.0029763] |
| C | −0.0123103 [−0.0125446, −0.0120874] | −0.0123103 [−0.0125396, −0.0120821] |
| B in O alone | −0.0001795 [−0.0002457, −0.0001133] | −0.0001795 [−0.0002460, −0.0001124] |

B in O is a planned secondary comparison with a two-sided marginal interval. The root-level standard deviation is 0.00463945 and the standard error is 0.00003417. Its sign is unchanged in the sensitivity stream. It is outside the eight planned tests.

### Additional paired checks

These descriptive comparisons use the same paired resamples and marginal 95% limits. They complete the comparison of the four forecasts and remain separate from the eight planned tests.

| Quantity | 10,000 draws | 100,000 draws |
| --- | ---: | ---: |
| W risk · O − L | −0.0033847 [−0.0037452, −0.0030365] | −0.0033847 [−0.0037405, −0.0030321] |
| C3 risk · O − L | +0.0090150 [+0.0087405, +0.0092854] | +0.0090150 [+0.0087426, +0.0092849] |
| G risk · O − L | +0.0101257 [+0.0098388, +0.0104057] | +0.0101257 [+0.0098472, +0.0104018] |
| W − G in L | +0.0112177 [+0.0110353, +0.0114042] | +0.0112177 [+0.0110343, +0.0114010] |
| W − G in O | −0.0022927 [−0.0024463, −0.0021429] | −0.0022927 [−0.0024466, −0.0021384] |

W has lower absolute risk in O than in L, yet loses to the unmodified model within both laws. In O, W also beats G. The relevant comparison depends on which forecast the edit would replace. The [execution guide](fresh.md) shows how to derive these extra rows on CPU.

## Eight planned comparisons with multiplicity control

The eight tests concern **four contrasts**. Each difference across tasks has three nulls, zero and two signed margins. Each recurrent saving has a single zero null. P1–P3 test ΔS, P4–P6 test ΔM, P7 tests S in O and P8 tests M in O. The original thresholds and the two-sided family of eight are fixed. Multiple thresholds and extra resampling draws provide no independent replications. The displayed intervals use Bonferroni tails of 0.05/16. Each estimate is below its specified null in both streams. All eight inclusive two-sided probabilities reach the simulation floor, 2/10,001 or 2/100,001. Holm-adjusted values are 0.00159984 and 0.00016000, respectively.

| Test | Null | Estimate | Protected · 10,000 | Protected · 100,000 |
| --- | ---: | ---: | ---: | ---: |
| P1 | 0 | −0.0134210 | [−0.0137382, −0.0131056] | [−0.0137352, −0.0131063] |
| P2 | −0.003785 | −0.0134210 | [−0.0137382, −0.0131056] | [−0.0137352, −0.0131063] |
| P3 | +0.003785 | −0.0134210 | [−0.0137382, −0.0131056] | [−0.0137352, −0.0131063] |
| P4 | 0 | −0.0123997 | [−0.0127580, −0.0120430] | [−0.0127608, −0.0120392] |
| P5 | −0.0049635 | −0.0123997 | [−0.0127580, −0.0120430] | [−0.0127608, −0.0120392] |
| P6 | +0.0049635 | −0.0123997 | [−0.0127580, −0.0120430] | [−0.0127608, −0.0120392] |
| P7 | 0 | −0.0053269 | [−0.0055445, −0.0051149] | [−0.0055423, −0.0051097] |
| P8 | 0 | −0.0021132 | [−0.0023595, −0.0018627] | [−0.0023586, −0.0018651] |

### What can we infer without recurrence?

Write S = N loss − G loss and ΔS = S in O − S in L. The two **jointly covered** intervals [a,b] for S in O and [c,d] for ΔS imply [a−d,b−c] for S in L. This is a conservative projection of the two planned contrasts within each study. No ninth test is needed.

| Matched pairs | Resamples | Implied nonrecurrent saving in thousandths |
| --- | ---: | ---: |
| 512 | 10,000 | [5.37, 11.76] |
| 18,432 | 10,000 | [7.56, 8.63] |
| 18,432 | 100,000 | [7.56, 8.63] |

The table rounds outward after subtraction. For the larger sample at 10,000 draws the recurrent interval in the same units reads [−5.545, −5.115] to the nearest 0.001. Use the [full-precision endpoints](../experiments/history_choice/matched_limits.json) in calculations. Run `python -m experiments.history_choice.evidence` to reproduce the projection and the ratios of C3 to G changes across tasks (95.50% initially, 91.72% in the larger study). The ratios compare absolute savings between laws. They cannot identify causal shares. W lost to native in both laws in each study.

This same-team reproduction tests stability to new synthetic histories at one frozen Chronos-2 checkpoint. It provides no evidence of transfer to another checkpoint or to weather, and no independent laboratory replication. The [execution guide](fresh.md) gives the checkpoint, generation, numerical controls, output keys and scope.
