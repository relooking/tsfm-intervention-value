# Study designs and limits

An input can help when first supplied and still hurt when its influence increases. At 83 US stations, using two aligned companion series reduced soil-temperature loss by 8.36% against target-only forecasts. Increasing their influence had an uncertain effect. The [seasonal study](#us-weather-and-resampling) and the controlled Gaussian tasks below measure different quantities.

In the matched tasks, doubling the companion contributions improved Chronos-2 forecasts without target recurrence and hurt them with recurrence. The [initial study](controls.md) used 512 pairs. The [repeat study](fresh-results.md) used 18,432 new pairs and found a small advantage for scaling the whole output over doubling only the companion contributions under recurrence. Both changes increased loss there.

Use the [execution guide](fresh.md) to generate the larger sample. Use the [evidence guide](evidence.md) to find output keys and the [archived index](../claims.csv) for provenance. The [separate inventory](../reference/reported.csv) lists results requiring further inputs.

## Matched tasks and the counterexample

X and Z are independent standard Gaussian white noises, independent of ε with variance 0.68. In stationary chains let

```text
Y(t) = a Y(t−8) + 0.4 X(t−8) + 0.4 Z(t−b) + ε(t)
L uses a = 0, O uses a = 0.6, and b = 16 in the matched experiment.
```

At issue T the own-history oracle observes Y through T. At leads 1–8 it knows the recurrence term. The two predictive source values have not entered any observed Y, so the remaining variance is 0.68 + 2(0.4)² = 1. The full oracle also observes X and Z through T. Both source values are already visible, leaving variance 0.68. Unconditional target variance 1/(1−a²) is a different quantity.

For z = (q−μ)/σ, integrating the normal tail gives expected single pinball σφ(z) + (q−μ)(Φ(z)−τ). The derivative Φ(z)−τ vanishes at the true quantile. The optimum over nine equally weighted deciles is kσ with k the average of φ(Φ⁻¹(τ)). The common gain is k(1−√0.68), approximately 0.05413231. This holds for continuous histories and the specified reference scales. The displayed completion plugs rounded parents into the mean. Adjacent-tick rounding at 2⁻¹⁶ gives a Lipschitz bound (|a|+0.8)2⁻¹⁶ on the per-score change under coupled noise. A posterior mixture over latent parents or longer horizons would require a new derivation.

`illustration` gives an illustrative forecasting rule with exact recurrence, center loading b′ on the true companion signal and fixed ideal offsets. Its residual variance is 0.68 + 0.32(1−b′)². Doubling a loading of 0.5 helps and doubling 1 hurts. The input opportunity is identical. `reader` solves the paper's separate six-state example. With f uniform on {−1,0,1}, d an independent fair sign, history (f,−f,4d,0) and outcome f, medians f+|f|/4 and f+d/2 both encode f given d. The edited median 0.5 alone collides at (0, 1) and (1, −1). Affine least squares reverses the absolute-loss ordering from 1/6 versus 1/2 to 16/147 versus zero. Neither calculation purports to model a neural forward pass.

## Chronos-2 and the controls

The four forecasts keep the model unmodified (N), double the contributions of the two companions (G), scale the entire attention output to the same coefficient total as G (C3), or double the odds of attending to the companions while keeping the total at one (W). The factor of two came from earlier development comparisons of 1, 1.1, 1.5 and 2 on another delay problem. A separate 96-draw diagnostic illustrates the risk of extrapolating from small steps. Raising the multiplier by 1/64 gave a saving of 0.0037 per unit increase, while doubling increased loss by 0.0018 on the same draws.

The [exact model and software pins](fresh.md#environment) accompany the larger study. The recorded revision of `amazon/chronos-2` is `29ec3766d36d`, weight digest prefix `ddcda3c7508b`. Keep per-series standardization, inverse hyperbolic sine transform, masking, projections and inverse transformations. Group the target with two past-only companions. Weather used singleton FP32. The following is method pseudocode. `head_reads` and `restore_past` implement only the local arithmetic.

```text
for each group block 0 through 10, each target token and head
    from the live attention weights take self mass α and self value v
    c = sum of the two attention-weighted companion values
    z = αv + c
    choose N = z, G = z + c, C3 = (2 − α)z, or W = (z + c)/(2 − α)
    replace only the target output before projection and continue the live pass
leave block 11 without a group edit
invert the output transform and sort the target deciles within lead
```

W doubles relative odds at unit total, equivalent to adding log 2 to companion logits. C3 preserves relative weights while matching G's total at a common state. G − C3 equals α[c − (1−α)v]. Subsequent states need not match. An earlier calibrated key bias covered all rows and twelve sites, so it is a separate control.

Each of 512 independent draws couples L and O through common drivers and innovations. The last 512 rows nest within 2,048. Average nine levels, eight leads and both lengths within draw. `matched` uses positive savings S = R(N) − R(edit), Δ = O − L and M = S(C3) − S(W). The 95.501% ratio is 100 ΔS(C3)/ΔS(G) in loss units. G beats C3 by 0.000717 in L but its 0.000103 advantage in O has marginal limits crossing zero. W hurts both laws. `order` evaluates S(W) − [S(G) − S(C3)]. `native_pct` divides by R(N), `excess_pct` by R(N) minus full oracle risk. With irrelevant channels G also hurts. The median slopes control for intercept and own lag. A lag placebo is included in L. The slope change is the partial covariance of median displacement with residualized signal divided by that signal's residual variance.

Tests 1–3 concern ΔS(G), 4–6 concern ΔM, 7 concerns S(G) in O and 8 concerns M in O. The signed magnitude nulls halve pilot effects on other draws. `matched/test1` uses the protected interval [−0.015514, −0.011802]. `matched/delta/G` uses marginal limits. The integral check in the tests adds the derivative term to the displacement squared times the weighted normal density integral.

`subset` uses a retrospective four-coefficient fit on the first half, evaluated on the other half. In O the advantage over C3 changes from +0.000047 to −0.001290. G still loses to N. `unit_variance` crosses recurrence and loadings 0.40 and 0.32 on separate draws. Own and full variances are 1−a² and 1−a²−2β². The four task means are supplied. Divide each saving by k times the difference of the two standard deviations. The interaction subtracts O32 minus L32 from O40 minus L40 on that scale. Equal oracle gains are no longer implied. The alternate nonrecurrent length comparison in the reported table also cautions against predicting the sign from recurrence alone.

## Timing

Restoring the original temporal allocation during amplification narrowed the difference in harm between tasks by 36.3% and 34.8% in separate samples. It hurt the task without recurrence and left amplification worse than the unmodified forecast under recurrence in both comparisons.

For each delay setting, (8,16) and (8,24), the study used 256 pairs. Each pair links two independent draws across laws and lengths. For a given lead retain its residue chain modulo eight and exchange the other seven at the same positions across all channels. Average recipients within each pair. The longer delay also changes patch membership.

```text
record the unmodified donor's past weights u in each temporal block 1 through 11
during a G pass at the first target forecast query in every head
    replace past weights w by sum(w) times u divided by sum(u)
    preserve receiver values, other weights and projection
    continue from the resulting state
```

Call this procedure T. `timing/{delay}/change_L` and `change_O` give G risk minus T risk. They are −0.003091 and +0.001762 for delay 16, −0.001958 and +0.001854 for delay 24. The reduction A is the second minus the first. `closed_pct` divides A by Δ(RG−RN) **in that sample** and `damage_pct` divides the negative of the L change by A. T still loses to N in O. In the margin table `A` means A − 0.001364 and `reduction` gives A itself. `0` marks original histories. Both samples contribute to a single 18-margin family.

For each arm J is average view risk less risk of the midpoint forecast. K = Δ(JG−JT) accounts for 32.2% and 34.1% of A. `material` is K − A/4 and is negative at 512 alone. `common` substitutes the common oracle midpoint, `response` contrasts twice the mean squared half-differences. With the unmodified forecast as reference Δ(JG−JN) is negative. The decomposition depends on views and reference. The reverse timing and movement-transfer checks reuse the matched 512 draws. Transfer missed the 15% ceiling in L. The two 256-pair studies are separate from those checks.

### Timing margins

The [timing summaries](../data/timing.json) supply the original and exchanged risks, midpoint scores and paired standard errors. In `build/studies.csv`, prefix each row below with `timing/16/` or `timing/24/`. The [calculation](../intervention/synthetic.py) uses the same nine margins in each experiment.

| Output suffix | What a positive value means |
| --- | --- |
| `L0`, `minus_O0` | On original histories G helps in L and hurts in O, respectively. |
| `A0` | Restoration narrows the gap on original histories. |
| `L`, `minus_O` | The corresponding benefit in L and cost in O average over both views. |
| `A` | The reduction over both views exceeds 0.001364. |
| `material` | The midpoint contribution K exceeds one quarter of the reduction. |
| `common` | The difference in the two averaging effects increases from L to O when both use the same oracle midpoint. |
| `response` | The corresponding difference in twice the mean squared half-displacement increases from L to O. |

The `response` row uses squared target units. All other margins use expected single pinball. The simultaneous limits add and subtract 3.020754 times the paired standard error (pair SD divided by 16, 255 degrees of freedom, Bonferroni across 18 margins). Adding 0.001364 to both limits for `A` gives the limits for `reduction`. The two rows test the same data against different thresholds.

## History, future and decision memory

Use [history summaries](../data/history.json) with `build/studies.csv`. For Chronos-2, positive savings mean lower expected single pinball than the unmodified forecast. Read `rescore/512/interaction` for changing the future, `planning/0.6/G/recent_O` for OO minus LO and `memory/lower` for the decision bound.

Three exploratory comparisons distinguish a change in how a fixed forecast is scored, a forced change in earlier history and a conditional redraw of earlier observations. A switch in ranking can cost almost nothing. The final calculation bounds how much an ideal chooser could save.

In `rescore`, the interaction is the change on O histories minus the change on L. At length 512 it is −0.015705 (reported paired SE 0.001560). Weighting O by the L/O density ratio of displayed predictive parents gives −0.008063. The effective sample size was 135.83. The histories had already been examined.

**Can the winner change without changing the model output?** We kept the last 256 matched forecasts per task fixed and changed only future recurrence *p* in the scoring law. The entries are exploratory G savings in single-pinball units multiplied by 1,000 at length 512.

| History | *p* = 0 | *p* = 0.6 | Change |
|:--|--:|--:|--:|
| No recurrence (L) | +8.865 | +4.193 | −4.672 |
| Recurrence (O) | +16.168 | −4.209 | −20.377 |

On recurrent histories the ranking reversed even though the network issued the same forecasts. A change in the outcome distribution alone can reverse the ranking.

`planning` uses 4,096 separate draws. In the output key LO, the first letter selects the law of the older 1,536 rows U and the second the recent 512 rows C. Share predictive parents D and hold C fixed at given recent law. The joint construction is fL(D) fs(C | D) fr(U | C). Some joins can be atypical. At p = 0.6 G loses in both LO and OO. OO − LO is **positive**, contrary to the planned decrease below −0.001. Only the predicted OO harm held. The interaction OO − LO − OL + LL was discovered afterwards and is larger for C3. At p = 0 all four G savings are positive. These results are exploratory.

<picture>
  <source media="(max-width: 760px)" srcset="figures/earlier-history-mobile.png">
  <img src="figures/earlier-history.png" width="100%" alt="With recent L fixed, replacing older L by O decreases saving in all three rows. With recent O fixed, it increases saving. The three interactions are positive.">
</picture>

Arrows run from older L to older O. The vertical line marks zero. Entries below are savings × 1,000 in single-pinball units. Each interaction uses the unrounded risks. Rounding the four displayed cells first can change the final digit.

| Edit and future p | LL | OL | LO | OO | Interaction |
| --- | ---: | ---: | ---: | ---: | ---: |
| G, 0.6 | +4.713 | −8.033 | −6.805 | −4.112 | +15.439 |
| C3, 0.6 | +3.263 | −10.829 | −11.073 | −5.489 | +19.676 |
| G, 0 | +7.887 | +3.973 | +0.990 | +12.923 | +15.848 |

In `history.json` the risk order is N, G, C3. I denotes issuance, * a shared last-512 normalization, and @ the donor of normalization statistics. The two orders in `paths` replace baseline then displacement, or displacement then baseline. They use unsorted hybrids that need not be attainable forecasts. A short center x+b+c(m−x) and free center j+km+lx use 96 disjoint calibration pairs and shared widths within arm. Freeing the last-value coefficient reverses the small change in saving while both forecasts still lose.

`memory` concerns the information a chooser sees. Both algorithms still consume complete histories. For integrable conditional saving D, regret is the expectation of the smaller of the conditional positive and negative first moments. With equally likely ±ε the disagreement probability under independent redraw is 1/2 for every ε, but regret is ε/2. For the reported redraw, keep the latest 1,024 rows, redraw the earlier 1,024 independently conditional on suffix and side, and hide side and forecasts from the chooser. There were 465 + 533 switches. The forced opposite-side comparison has 1,445 switches and 1,122 clear 0.001 in both directions. It cannot supply the conditional independence needed by the bound.

For clipping b = 0.010, the two-copy correction K₁ is half the smaller absolute gap on opposite signs and zero otherwise. Conditional independence gives the integral of the product of the two sign tails. Concavity bounds its expectation by V(1−V/b). For the third bounded moment 0.00030822, solve 4096 kl(x/0.005 ‖ l) = log(80) on the lower branch, then invert that quadratic. The lower limit is 0.00026260. The four reported moment estimates use alternating lower and upper KL inversions with scales 0.005 and 0.010. The clipped increment from seeing 1,024 instead of 512 rows has limits 0 to about 0.0047374. Only the level lower bound extends to raw gaps. Coverage concerns the four bounded moments and does not adjust for choosing the exploratory question. Two independent implementations checked that the sampler conditions on the full displayed suffix and side. Both replayed all 4,096 pairs and rescored the archived predictions. [Check the recovered moments and derivation](redraw.md). The grouped records allow readers to verify the arithmetic. Replaying individual histories requires separate access.

## Distinct response experiments

In two exploratory samples of 256 histories, a transformed copy helped Toto. Replacing recent values of the copy by a constant hurt. Both versions keep all 512 readings of the first sensor. For t from 0 to 511 the added series is X[|507 − t|] in the reversed view or X[min(t, 507)] in the held view. For Chronos-2, changing earlier history increased the response to a recent signal from 0.044 to 0.262 in 128 paired histories. A change in sensitivity alone says little about accuracy. The measures below use different outputs and perturbations.

### Reading the response summaries

The [probe summaries](../data/probes.json) record rounded quantities. In `studies.csv`, `sensor/1/` and `sensor/2/` give first-sensor-only loss minus loss after adding the other measurement (`genuine`), reversing the view (`reverse`) or holding the endpoint (`held`). These are scaled twice-pinball savings over 32 leads under the two-sensor conditional law. The scale is the interdecile range of the first 508 readings. Multiply by one million for millionths. The supplied paired standard error applies only to `reverse`.

`prefix/change` measures a loading difference. `sign/half_difference` uses the signed median projections from a separate 2,048-history experiment. Their reported limits refer to different test families. The [additional controls](../reference/reported.csv) include squared errors and sign observability.

### Delay response

For independent Gaussian white noises A and η with variances 1 and 1/2 set C(t) = [A(t+d)+A(t+d−3)]/2 + η(t) and B = A−C. On the first d leads the oracle multiplies C(T+h−d) − A(T+h−3)/2 by 2/3 with residual variance 2/3. Eight-lead reference sensitivities are (0,1)/12 and (1,1)/12. A 480-step record and its reversal precede a common 32-step query. Two centers use the normalized geometric mean of the patch densities. Four corners move the last two C values by ±6554 × 2⁻¹⁶, holding A and rebuilding B. Average parallel edge slopes on the mean forecast. The response uses all eight leads.

Geometric length exponentiates the average log length with a floor of 10⁻¹². Average unit vectors on the circle to measure rotation toward the earlier value. Relative distance divides the error vector’s length by the reference length. Skill on leads 1–2 divides the improvement over marginal deciles by the improvement available at the optimum. Discrimination compares the same forecast’s expected single pinball under the other and presenting laws, in that order.

The full geometry and eight paired tests are reported only. The delay reference follows from 0.5/(0.25+0.5) = 2/3 and averaging over eight leads. The historical comparison used 96 independent blocks. Toto lacked a complete test and Timestral contributed its first pass. Its 32 exploratory blocks add no precision. The separate Chronos-2 context-length analysis used 32 independent blocks, each with two queries. The [reported](../reference/reported.csv) positive `native/longer_drop` is the 512-step value minus the 4,096-step value.

### Recent signals and sign

Keep both companions, the first 16 targets and the latest 512 in a length-1,024 history. Swap a seasonal middle block (lag eight, coefficient 0.6, 512 burn-in) for a permutation preserving its values. Perturb the last eight X, preceding eight Z and irrelevant last eight Z by ±0.25 times sign codes. Project the median difference divided by 0.5 on the first two codes, dividing the summed response by 16β. Seasonal minus permuted rises by 0.218 at β = 0.4. The squared-error magnitude requirement remains open. The stronger coefficient is √0.34 and noise SD √0.32. A selected layer-one shift beating a random direction does not show necessity.

**Signed control.** The sign-sensitive half difference is about 0.092664 but falls to 0.000149 under disrupted alignment. That control still carries some sign cues. Both vector observability rates miss the required 75%. No widespread rotation or material orientation-policy gain is established.

### Gate and message exchange

In Timestral, perturbing an irrelevant window affected the probe. The exchange study instead measured the regression loading of unperturbed medians on conditional means after centering within lead. It varied the receiving history, the source of the sigmoid gate and the source of attention probabilities and companion values. The receiver kept its own value. For each factor, code seasonal as +1 and permuted as −1. A factorial effect is twice the mean of the eight loadings weighted by the product of the relevant signs. The gate–message product has the same sign at both unmodified endpoints, so its interaction contributes zero directly to their difference.

The earlier 64 pairs and the subsequent 768-pair factorial experiment remain distinct. The Gaussian control failed the stated equivalence requirement. A generic perturbation remains plausible. No reserved prediction was tested. The mechanism and delay-probe tables are excluded.

### Checkpoint scope

Chronos-2 uses the group intervention above. Timestral-209M (`9874d252ab0a`) changes the variate read before the gate in both passes. TimesFM-3 (`43046b85ec22`) changes updates 0–18 before post-normalization. Toto 2.0-313M (`a7bab288f5e9`) uses one variate operation. At length 512, 128 screening draws fixed the actions before testing on 256 separate draws paired across all models and tasks. Savings use expected single pinball, averaging the linked delay histories before comparing models. In checkpoint IDs `OL` means the legacy delay task, distinct from planning OL. L40 through O32 use standardized loadings in hundredths.

Thresholds came from an earlier gap in response strength. The selector used G when the upper limit on the original loading was at most 0.35. It kept the original forecast when the lower limit reached 0.50 or the case was ambiguous. The test family includes 20 task and model combinations and three pooled selector contrasts. Superiority to the structural selector is unresolved. This historical short-context comparison uses different tasks and draws from the larger matched study. Chronos-2 lost under both recurrent conditions. Timestral lost on the delay task and its recurrent effects remained unresolved. Toto lost on all four standardized tasks, with an uncertain delay result. TimesFM-3 had five positive estimates and only two Holm rejections. Sixteen of the 23 tests rejected, including two pooled comparisons. These checkpoint-specific interventions cannot isolate an architecture effect or establish a deployable selector. The full panel is reported only.

The [selection function](../diagnostics.py) takes aligned arrays of 20 savings and two sets of Boolean choices. True applies G. For each comparator multiply each saving by the difference in choices (response rule minus comparator) and average over all 20 positions. The three comparators never amplify, always amplify or amplify only on the two nonrecurrent tasks and the delay task. This calculates point differences only. The [paired bootstrap](bootstrap.md#one-row-per-independent-draw) requires the linked test draws.

## US weather and resampling

Chronos-2 predicts eight hours at nine deciles. The [US summaries](../data/us.json) give scaled twice-pinball risks. See [eligibility and timing](records.md#us-station-inputs) and [paired differences](controls.md#retrospective-weather-checks). Use `studies.csv` unless indicated otherwise.

`seasonal` uses 83 stations, four seasons and 12 forecast origins per station and season without replacement. U is target alone, Ns and Gs shift companions by 28 days, P and PC restore timing on G and C3. The 10 cm target uses surface temperature and solar companions. Aligned N improves by 8.36% of U and 8.42% of Ns. G cost is 1.833% of N with limits [−0.301%, 4.081%]. The limits leave both the sign and the proposed 1% harm threshold unresolved. Restoration costs 3.944% of N beyond G. The restoration ratios are descriptive paired calculations from supplied joint moments.

`later` uses 85 stations with 647 earlier observations, a seven-origin purge and 620 later origins equally weighted. The earlier held-out tests left all nine Holm comparisons unresolved and do not provide intervals for these later fits. Smooth G already leads slightly without the mean. Swapping centers retains more saving than swapping offsets. The path feature is (sum of eight medians − 8 times the current median)/(7s). The paired replacement uses (mG−mN)/s and needs two calls. Reported path savings compare complete fits. The shifted subset here uses **8,736 hours (364 days)**, distinct from the seasonal shift. Positive H coexists with negative final savings. The overlapping calendars and different sensors preclude a country effect interpretation.

### Reading the US tables

- For seasonal risks start at `seasonal/risk/N`. Compare `seasonal/alone_pct` with `seasonal/cost_pct`. The former reports a saving against U and the latter a cost against N. The `_margin` rows subtract the proposed thresholds in absolute loss units, 2% of the comparator for access and 1% of N for harm. Paired limits use three design standard errors. `us.diff` in `diagnostics-v1.csv` compares N minus G across alignment conditions.
- For later fits, `later/pinMean/risk/N` and `later/pinMean/risk/G` give the two risks and `later/pinMean/G` their difference. Substitute `raw`, `ols`, `olsMean` or `pin` for the other rules. Use C for whole-output scaling. Multiply by one million for millionths.
- `center/pin/G_center` substitutes the edited center. `shifted/pin/stale` gives the saving after the 364-day shift on 591 common evaluation origins. The [path comparisons](../reference/reported.csv) are reported only.

## Resampling by study

For the historical bootstrap, each independent unit keeps all linked conditions together across 10,000 resamples. The unmodified-model delay comparison uses ordinary percentiles. Matched, standardized, checkpoint, prefix and gate studies expand replicate deviations by √(n/(n−1)) times the ratio of a Cornish–Fisher t critical value to the normal critical value at 0.975. With inclusive tail counts l and u, two-sided p is min(1, 2 × (1 + min(l,u)) / 10001). `holm` sorts raw p, multiplies by remaining family size, takes the running maximum and caps at one. The aggregate command recalculates Holm for the eight matched tests from reported raw probabilities. The [paired method](bootstrap.md) needs separate inputs. Planning and timing use paired t limits, sign orientation uses a separate 24-comparison family and weather uses design covariance.
