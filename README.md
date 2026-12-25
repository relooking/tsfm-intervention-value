# From Predictive Information to Intervention Value in Time Series Foundation Models

**Lilian Xu<sup>*</sup> and Bertrand Hassani** · Quant AI Lab<br>
[lilian.xu@quant.global](mailto:lilian.xu@quant.global) · [bertrand.hassani@quant.global](mailto:bertrand.hassani@quant.global)<br>
\* Corresponding author: Lilian Xu

**If an input already helps a forecast, should the model give it more weight?** Doubling the contribution of two companion series inside Chronos-2 improved forecasts without target recurrence (L) and hurt them with recurrence (O). The companions were equally useful to an ideal forecaster in both tasks.

| Paired experiment | G vs native in L | G vs native in O |
| --- | ---: | ---: |
| [Historical · 512 roots](docs/controls.md) | 2.90% lower loss | 1.72% higher loss |
| [Fresh · 18,432 roots](docs/fresh-results.md) | 2.75% lower loss | 1.83% higher loss |

**[Run the historical analysis offline](#run-offline)** from supplied aggregates. The historical individual inputs are unavailable for exact replay. **[Reproduce the fresh experiment](docs/fresh.md)** from a clean checkout with the public checkpoint and two H100 SXM GPUs. The samples stay separate.

[Run offline](#run-offline) · [Historical experiment](#the-matched-experiment) · [Fresh reproduction](#fresh-matched-reproduction) · [History](#when-the-preferred-action-changes) · [US weather](#us-weather) · [German stations](#german-stations) · [Reproduction scope](#reproduction-scope)

<picture>
  <source media="(max-width: 700px)" srcset="docs/figures/five-questions-mobile.png">
  <img src="docs/figures/five-questions.png" width="100%" alt="A redundant input can help. Context changes the response to the same signal. These observations motivate a direct test of amplification. Its sign changes across two matched tasks, raising two further questions about choosing by history and adjusting both forecasts.">
</picture>

TSFM-A tests whether a model can gain from a different view of the same observations. TSFM-B tests whether changing its response improves the forecast. **Does the edit still help when the original forecast gets the same chance to improve?**

Arrows show why one result motivates another test. The central panel uses the historical 512 roots. The input strips are schematic. [Five questions in text](docs/five-questions.md) · [Vector figure](docs/figures/five-questions.svg) · [Phone layout](docs/figures/five-questions-mobile.png)

## Run offline

The aggregate analysis runs with **Python 3.10+** and the standard library. From the project root, run

```sh
python reproduce.py --all
python reproduce.py --verify
python diagnostics.py
python -m unittest discover -s tests
```

Run `python weather_summary.py` for the weather results and their denominators. No model download or GPU is required. The first command writes four CSV files and one SVG to `build/`. The second checks those files and 514 numerical references. A warning identifies rounded inputs.

The tests can also run before the first build. The diagnostics command adds a [control comparison](docs/controls.md), its CSV and two plots. Optional bootstrap and synthetic fixture tests need NumPy. The historical release was tested with CPython 3.12.10 on Windows 11 x64. Remove `build/` to start over.

## The matched experiment

In the **historical 512-root experiment**, access to the companion series reduces optimal expected pinball loss by **0.05413** in both tasks. We compare three edits with the native forecast N. G doubles companion contributions. C3 scales the whole attention read to match G’s coefficient total. W doubles the relative odds of attending to companions while keeping the weights normalized.

<picture>
  <source media="(max-width: 700px)" srcset="docs/figures/matched-effects-mobile.png">
  <img src="docs/figures/matched-effects.png" width="100%" alt="Without target recurrence G and C3 reduce loss, while with recurrence both raise loss. W raises loss in both tasks. The fitted median loading rises from 0.193 to 0.399 without recurrence and falls from 0.714 to 0.654 with recurrence.">
</picture>

In A, positive bars favor the edit. The scale is single-pinball loss multiplied by 1,000. In B, doubling the companion terms moves the fitted loading toward one in task L and away from one in task O. This regression differs from the earlier context probe.

**Why the control changes the answer.** In the historical sample, doubling companion odds at fixed total weight raises loss in both tasks (N to W). At the larger total, the same change lowers loss in L (C3 to G). In O the gain is small and uncertain. Both edits at the larger total still lose to native in O.

<picture>
  <source media="(max-width: 700px)" srcset="docs/figures/odds-mobile.svg">
  <img src="docs/figures/odds.svg" width="100%" alt="Historical paired contrasts. A is negative in L and O. B is positive in L and uncertain in O. Both interactions are positive. Only L supports opposite component signs.">
</picture>

[Read the six estimates, limits and four head operations](docs/controls.md). The interval plot shows marginal comparisons. The primary change in G savings from L to O is −0.01364307 in single pinball, with the original eight protected tests.

**What can we attribute to targeting?** Scaling the whole read reproduces **95.5%** of the change in unnormalized savings across tasks. This ratio describes two effects. It cannot establish mediation or equivalence. Restoring native timing narrows the gap by 36.3% and 34.8% in two further samples, partly by hurting the easier task.

### Fresh matched reproduction

Each of **18,432 new roots** supplies both laws, two nested context lengths and all four arms. The table shows changes in expected single-pinball loss relative to N, using each law’s native risk as denominator.

| Edit | L · no recurrence | O · recurrence |
| --- | ---: | ---: |
| W · companion odds | 1.06% higher | 1.04% higher |
| C3 · whole read | 2.43% lower | 1.77% higher |
| G · companion terms | 2.75% lower | 1.83% higher |

**In O, native beat all three edits.** The planned secondary comparison also favored C3 over G. The paired risk difference C3 − G was −0.000180 (marginal 95% interval −0.000246 to −0.000113), only 0.062% of native risk. This reverses the uncertain historical point estimate. In O, C3 won at 512 observations and G at 2,048. The average weights both lengths equally.

[Fresh results and exploratory context interaction](docs/fresh-results.md#how-does-recurrence-change-the-context-effect) · [Run the frozen model](docs/fresh.md) · [Compare historical controls](docs/controls.md)

## When the preferred action changes

**Can the winner change without changing the model output?** We kept 256 previously examined forecasts per history law fixed and changed only the future recurrence coefficient *p* in the scoring law. The entries are exploratory G savings in single-pinball units multiplied by 1,000 at length 512.

| History | *p* = 0 | *p* = 0.6 | Change |
|:--|--:|--:|--:|
| No recurrence (L) | +8.865 | +4.193 | −4.672 |
| Recurrence (O) | +16.168 | −4.209 | −20.377 |

On recurrent histories the ranking reversed even though the network issued the same forecasts. The change in ranking alone tells us little about where the network used information.

**What if we hold the future law fixed instead?** In a separate exploratory analysis, the preferred forecast changed in **998 of 4,096** conditional redraw pairs with identical last 1,024 observations. Switch counts measure frequency. The value of choosing correctly also depends on the loss gaps. [Decision bounds and limitations](docs/five-questions.md)

## US weather

**Useful companions do not guarantee useful amplification.** In 3,984 forecasts across 83 US Climate Reference Network stations, current surface temperature and solar radiation reduced native loss by 8.36% against target-only forecasts and 8.42% against companions shifted back 28 days. Amplification increased loss by an estimated 1.83% relative to native, with paired limits of −0.30% to +4.08%. Its sign remains uncertain. Restoring temporal allocation on top of amplification increased loss by 3.94% of native risk.

A post hoc check finds a smaller amplification cost with aligned companions than with the 28-day shift. The paired difference is +0.000703 [0.000524, 0.000882] in scaled twice pinball at ±3 design SE. The [weather checks](docs/controls.md) also compare nine adjustment procedures per arm in Germany.

A separate exploratory US comparison at 85 sites used 647 earlier origins, a seven-origin gap and 620 later origins. G lost 7.78% as issued and saved 4.35% with smooth adjustment and the history mean. Smooth adjustment without the mean already saved 0.41%. Its shifted subset used 364 days. These fits do not establish an adjusted result for the seasonal panel.

## German stations

The German study used hourly soil temperature at 10 cm with shallow soil temperature and solar radiation. The 21 sites contributed 672 fitting origins in March–June 2026 and 3,353 later origins in August–November.

**Amplification won after matched adjustment. The issued ranking depended on which stations we scored.** On 21 sites, amplification lost 2.74% as issued and saved 4.13% after both forecasts received a smooth adjustment with the 512-hour target mean. Excluding two stations left the issued comparison inconclusive. The adjusted advantage remained with both fixed and refitted rules.

<picture>
  <source media="(max-width: 700px)" srcset="docs/figures/german-sensitivity-mobile.png">
  <img src="docs/figures/german-sensitivity.png" width="100%" alt="Paired absolute savings with the original fits. The issued G interval crosses zero on 19 stations. Both adjustments with the history mean favor the edit on both panels.">
</picture>

Both panels use the original fits. Circles show G and squares show C3. Each interval spans five design standard errors on either side of the estimate. For issued G at 19 sites the point estimate is positive, but the interval spans zero. The plot uses **absolute** differences in scaled twice-pinball loss multiplied by 1,000. The table gives **percentages** relative to the native risk under each rule and panel. Positive values favor the edit. Stations and months have equal weight within their respective levels.

| Fit / evaluation sites | Output rule | Native risk | G saving | C3 saving |
|:--|:--|--:|--:|--:|
| 21 / 21 | Issued | 0.211547 | −2.74% | −3.46% |
| 21 / 21 | LS + mean | 0.218002 | +6.03% | +4.67% |
| 21 / 21 | Smooth + mean | 0.211736 | +4.13% | +3.31% |
| 21 / 19 | Issued | 0.098990 | +0.26% | −0.84% |
| 21 / 19 | Smooth + mean | 0.100074 | +5.70% | +4.29% |
| 19 / 19 | Smooth + mean | 0.100027 | +6.17% | +4.67% |

For issued G on 19 sites the paired saving is +0.000262 with limits [−0.002856, +0.003380]. Keeping the original fits, smooth G with the 512-hour history mean saves **5.70125%** [3.23%, 8.02%]. Removing two sites from fitting as well changes the comparison again. Two small-range stations contribute 46.45% of the smooth change in standing. Renormalizing the other stations reduces that change by 40.81%. On the full panel, C3 recovers more when given the mean under smooth fitting, while G finishes ahead. The stricter two-leg 2% reversal test remains open for G.

**Most of the gain over calibrated persistence already comes from native forecasts.** On 21 sites issued native saves 74.13% and smooth G with the mean saves 75.18%, both relative to calibrated persistence. Switching from issued native to that fitted G saves 4.05% of issued native risk. This last comparison changes both the edit and the output rule. On the unscaled twice-pinball score it reduces loss from 0.4245 to 0.4080 °C. Issued native supplies 98.86% of the gain over simple persistence. Three basic benchmarks cannot establish superiority over strong local forecasting systems.

In a retrospective check, joint adjustments fitted in the US gave G a 4.06% advantage over native with its own US adjustment on German observations. Overlapping dates limit interpretation as a test of future performance. These weather experiments use Chronos-2. The four-checkpoint comparisons use synthetic tasks.

## Reproduction scope

| File in `build/` | Question |
|:--|:--|
| `studies.csv` | How do oracle risks, matched signs, timing, probes, planning, decision bounds and US results fit together? |
| `central.csv` | What are the three baseline risks, N, G, C3 and paired savings under all five rules and three fitting/evaluation choices? |
| `german.csv` | Which joint means, linear contrasts, uncertainty limits, percentage denominators and sensitivity results support each conclusion? |
| `decisions.csv` | Which issued-to-adjusted reversals satisfy both interval requirements? |
| `german.svg` | What changes on removing two evaluation sites at fixed fits? |

The package recomputes 2,397 German rows, including 1,811 ratios, from **supplied joint means and covariances**. A reported risk remains an input. Conditional paired intervals can be reconstructed. This aggregate package excludes individual neural forecasts, individual weather records, original fitted coefficients and resampling draws. The historical statistical check used paired score contrasts recovered from stored test forecasts without rerunning the models.

### Paired synthetic inference

| Study | What the supplied files support |
|:--|:--|
| RQ-024 · 512 paired draws | Compute the matched contrasts, the descriptive C3 ratio and Holm adjustment from summaries. Raw probabilities and limits are historical inputs. |
| RQ-024 · 18,432 fresh paired roots | [Generate all 294,912 grouped forecasts](docs/fresh.md) and recompute the 10,000- and 100,000-draw paired analyses. [Read the four risks, direct contrasts and protected tests](docs/fresh-results.md). |
| RQ-025 · 512 paired draws | Compute the headroom-scaled interaction from four reported savings and fixed oracle gains. |
| RQ-028 · 256 test draws | Read the historical findings in the study guide. The cross-model cells and pooled selector tables are withheld. |

The [optional NumPy bootstrap](docs/bootstrap.md) works with separately supplied contrasts. None of the three historical samples ships here. The numerical references exclude the cross-model native response, checkpoint and Timestral gate checks. The gate, pilot and selector tables are also outside this distribution. The optional method needs all 23 checkpoint and selector contrasts together for RQ-028. The [current guide](docs/evidence.md) distinguishes new semantic locators from those in the archived manuscript identified in [attribution](ATTRIBUTION.md).

- [Project repository](https://github.com/relooking/tsfm-intervention-value) · [Evidence guide and output keys](docs/evidence.md) · [machine-readable claim index](claims.csv) · [input inventory](data/inputs.csv)
- [Study designs, controls and adverse findings](docs/studies.md) · [checks on user-supplied records](docs/records.md)
- [Reference comparisons](reference/checks.csv) · [reported-only results](reference/reported.csv) · [attribution and citation](ATTRIBUTION.md)

## Licensing and citation

These terms are proposed for author review. [Apache-2.0](LICENSE) covers the original software. [CC BY 4.0](LICENSES/CC-BY-4.0.txt) covers the original documentation, artwork and specifically listed contributions to research tables. The [file inventory](data/REUSE.csv) identifies exceptions. Read [data terms](DATA_LICENSE.md), [source credits](THIRD_PARTY.md) and the [licensing guide](LICENSING.md) before reuse. [Citation metadata](CITATION.cff) identifies the project. Please record the commit you used.
