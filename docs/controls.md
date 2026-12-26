# Why the starting point matters

**What changes when only the total weight changes?** In the initial 512 pairs, doubling the odds assigned to the companions at a fixed weight total increased loss in both tasks. At the higher total, doubling those odds helped without recurrence (L). The difference with recurrence (O) was uncertain. The [larger study of 18,432 pairs](fresh-results.md) resolves a small difference in O in favor of scaling the entire output.

Run `python diagnostics.py` from the project root to regenerate `build/diagnostics-v1.csv` and both versions of the interval chart. Each paired draw includes both lengths. The reported limits come from the historical analysis.

## Four ways to compute the same head’s output

N keeps the original forecast. G doubles the companion contributions, C3 scales the entire attention output, and W doubles companion odds while normalizing the weights. For one target token and attention head, let α be the self probability, v the self value, c the sum of the two companions’ **already weighted** values and z = αv + c.

| Total coefficient | Original odds | Doubled companion odds |
| --- | --- | --- |
| 1 | N = z | W = (z + c)/(2 − α) |
| 2 − α | C3 = (2 − α)z | G = z + c |

At this state G − C3 = (2 − α)(W − N). Adding log(2) to each eligible companion logit multiplies its unnormalized weight by two. The denominator becomes α + 2(1−α) = 2−α. This accounts for the W formula and preserves the mask. The lower row changes the starting output and the size of the step. Equal totals need not give equal vector norms. Once the network continues, each operation supplies its own later states. The algebra cannot identify a unique pathway or imply an identity between forecasts.

At an illustrative α = 0.60, the target and combined companion weights are (0.60, 0.40) for N, (3/7, 4/7) for W, (0.84, 0.56) for C3 and (0.60, 0.80) for G. These weights describe a hypothetical input. The [diagram](figures/intervention-design.png) uses exact bar lengths and rounds the printed W values. The recurrence coefficient in the forecasting law controls a different quantity.

## Paired risks

The historical sample contains 512 independent pairs. Each pair supplies both laws and lengths. Lower absolute risk is better. The historical summaries give N, C3 and G directly. Recover W as N minus `key_saving` in [matched.json](../data/matched.json). The W risks below are calculations from those aggregates.

| Historical risk | L · no recurrence | O · recurrence |
| --- | ---: | ---: |
| N · unmodified | 0.2961935 | 0.2928407 |
| W · doubled companion odds | 0.2991322 | 0.2957930 |
| C3 · whole output | 0.2883078 | 0.2979843 |
| G · companion terms | 0.2875908 | 0.2978810 |

W increased loss by 0.99% in L and 1.01% in O relative to N. The uncertainty below comes from paired differences. Absolute W limits cannot be recovered from these summaries.

In single pinball units, A = N − W and B = C3 − G denote risk savings, I = B − A. Each entry gives the estimate and marginal 95% paired limits. Positive A or B favors doubled odds within that row.

| Law | Contrast | Estimate | Lower | Upper |
| --- | --- | ---: | ---: | ---: |
| L | A | −0.002939 | −0.003267 | −0.002614 |
| L | B | +0.000717 | +0.000413 | +0.001010 |
| L | I | +0.003656 | +0.003219 | +0.004086 |
| O | A | −0.002952 | −0.003365 | −0.002528 |
| O | B | +0.000103 | −0.000303 | +0.000507 |
| O | I | +0.003056 | +0.002687 | +0.003429 |

In `matched.json`, use `key_saving` and W limits for A, C minus G and direct limits for B. Negate and reverse `order_limits` for I. Only L supports opposite component signs. The positive interaction in O is compatible with a small loss or saving in the second row.

The main test uses S = N − G and Δ = O minus L. ΔS = −0.01364307. The eight protected tests keep their original nulls. The change in B is −0.00061376, equal to ΔS minus Δ(N − C3). The ratio Δ(N − C3)/ΔS = 0.95501 uses absolute loss differences. It does not measure mediation or test equivalence.

Restoring the original timing narrowed the gap by 36.3% and 34.8% in two further samples, partly by hurting performance without recurrence. [Timing controls and qualifications](studies.md)

## Retrospective weather checks

For 83 US stations and 3,984 origins, aligned N − G is −0.00018417047 and the 28-day shifted comparison is −0.00088708848. The post hoc difference is +0.00070291802, design SE 0.00005973003. The descriptive ±3 SE limits are [0.000523728, 0.000882108] in scaled twice pinball. The variance uses the entire joint covariance with coefficients +N − G − Ns + Gs, including the covariance between the two paired differences. Each station-season receives equal weight. Timeliness reduces the estimated cost. Benefit over the unmodified model with aligned inputs remains unresolved and there is no shifted C3. The 85-station comparison has a different design.

For Germany we compared each arm with the same nine procedures on the evaluation data. They are raw, ols, pin, olsMean, pinMean, olsDay, pinDay, joint and R. Each column uses the minimum risk of the named reference arm as denominator, with 100 × (1 − compared risk / reference risk). The observed minimum was R for every arm on both original-fit panels.

| Sites | Smooth G with mean vs best N | vs best C3 | Best G vs best N | vs best C3 |
| --- | ---: | ---: | ---: | ---: |
| 21 | 3.554% | 0.263% | 4.051% | 0.777% |
| 19 | 4.489% | 0.061% | 5.682% | 1.309% |

These evaluation-selected margins have no selected-winner intervals. They cannot establish equivalence or provide a deployable choice. US transfer, alternative weights and refits are excluded. Compare the matched smooth gains on 19 stations of 5.70% fixed and 6.17% refitted. The issued sign remains uncertain.

## Other checks

**Selector.** In the manuscript's checkpoint screen, average the savings from the selected interventions over all 20 task and model combinations. Keeping the original forecast contributes zero. Subtract the corresponding average for each comparator. The data are rounded, the estimates dependent and the pooled edge over the own-lag rule unresolved. The original paired inference remains reported only. `diagnostics.selection` accepts user-supplied values and choices.

**Memory.** For clipped saving D with |D| ≤ b, set M = E|D|. If M = 0 every regret and disagreement is zero. Otherwise weight observations by |D|/M. The Bayes sign error under this law given F is V(F)/M, since the smaller conditional positive or negative first moment is the regret. For Z refining F write those moments as a,d and set m = a+d, v = min(a,d).

For two conditionally independent draws given Z, K is half the smaller absolute gap on strict disagreement and zero otherwise. With p(t) and q(t) the two opposite conditional tails, integration gives E[K|Z] = ∫pq dt. Since p+q ≤ 1, pq ≤ pq/(p+q). The latter function is concave and homogeneous on the nonnegative quadrant, as follows also by writing it as p − p²/(p+q). Thus the integral is at most ad/(a+d) = v − v²/m, with zero at the origin. Cauchy–Schwarz gives E(v²/m) ≥ (Ev)²/M. Since Ev = V(Z) ≤ V(F) ≤ M/2, monotonicity yields

E K ≤ V(F)(1 − V(F)/M) ≤ V(F)(1 − V(F)/b).

Constant magnitude M and constant positive probability r ≤ 1/2 given Z attain the first bound over unrestricted bounded gaps. Forced opposite signs at equal odds give M/2 instead of M/4 and violate the sampling assumption. A sample estimate of M needs a simultaneous upper confidence bound alongside a lower limit for K, with selection accounted for. The reported moments do not establish that bound. The [recovered conditional moments](redraw.md) yield a lower limit of 0.0002625972 beyond 1,024 rows, with the same displayed rounding as the original. The increment from 512 to 1,024 can be zero. Conditional redraws with the suffix fixed and forced switches address different comparisons.

**Information.** The edited scalar median 0.5 occurs both for (f,d) = (0,1) and (1,−1). The permitted pair (median,d) recovers f. The six-state regression verifies representational sufficiency with that feature.

**Parent weights.** The exploratory continuous density ratio for eight own lags is 1.25⁸ exp(−0.18 Σ yᵢ²). For displayed values on a grid δ = 2⁻¹⁶, integrate each latent density against max(0, 1 − |x − yᵢ|/δ) before dividing the two integrals and multiplying across coordinates. A ratio of integrals lies between the extreme density ratios on each support. Since |x² − yᵢ²| ≤ 2δ|yᵢ| + δ², the absolute log-weight discrepancy is bounded by 0.18(2δ Σ|yᵢ| + 8δ²). This concerns weights alone. The paper describes continuous weighting. The historical implementation of that exploratory step was not rerun or independently established. The matched oracle and the displayed-parent scoring rule are separate.
