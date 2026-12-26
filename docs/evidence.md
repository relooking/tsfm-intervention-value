# Reading the evidence

[Project overview](../README.md) · [Current paper and evidence map](paper-map.md) · [Study designs](studies.md) · [Inputs and rights](../DATA_LICENSE.md)

## Where to find each result

The [Technical Supplement](technical-supplement.pdf) collects detailed results and uncertainty calculations. Use the [question index](paper-map.md) to find its tables, the [editable source and build guide](build-supplement.md) to rebuild it, and the [menu, twin and fold tables](decision-detail.md) to check action frequencies and units.

The [historical redraw table](redraw.md) reproduces the decision bounds from grouped observations. Use the [three-window results](decision-results.md) to compare fitted rules, fixed actions and a full-information oracle in a separate sample. The [offline calculation](decision-reproduction.md) uses grouped paired scores.

A model can benefit from seeing another series yet lose accuracy when that series gets more weight. To follow the comparison from inputs to forecast loss, use the [five-question map](five-questions.md) or go directly to a result below.

### Does the forecast improve?

- **Same observations, different presentation.** Compare [Toto’s two sensor samples and the Chronos-2 response tests](studies.md#distinct-response-experiments). The `reader/`, `sensor/`, `prefix/` and `sign/` rows in `studies.csv` use different outcomes. A larger response alone cannot establish a gain in accuracy.
- **Same opportunity, different outcome.** Derive the [optimal gain in the two Gaussian tasks](studies.md#matched-tasks-and-the-counterexample) and check `oracle/gain`. The model sees rounded observations. The ideal calculation uses continuous histories.
- **Which part of attention changed?** The [four operations](controls.md#four-ways-to-compute-the-same-heads-output) separate a change in relative weight from a change in total weight. The [model and intervention details](studies.md#chronos-2-and-the-controls) explain where the change occurs and how doubling was chosen.
- **Did the result repeat?** Compare the [initial 512 pairs](controls.md#paired-risks) with [18,432 new pairs](fresh-results.md#four-risks-on-the-same-histories). Use the [paired output keys](#matched-comparisons) for the controls, the scale ratio and the eight planned tests.
- **Did a longer history change the ranking?** Read the [exploratory interaction](fresh-results.md#how-does-recurrence-change-the-context-effect) alongside the [paired estimates and covariance](threeway.json). Both lengths belong to the same draw. Rebuild point comparisons and the paired SE from summaries. Replaying [bootstrap uncertainty](fresh.md#paired-context-interaction-on-cpu) needs linked losses.

### Can extra observations guide the choice?

- [Explore the original 4,096 conditional pairs](redraw.md). Check the four recovered moments, the switch counts and the distinction between an ideal bound and a trained decision.
- [Check the design of the three-window study](decision-methods.md). All four forecasters receive 2,048 rows. Only the observations available to the chooser vary.

### What else could explain the result?

- **Timing.** The [two timing experiments](studies.md#timing) show why a narrower gap between tasks can accompany damage in one of them. Use the [nine margins per delay](studies.md#timing-margins) with `timing/16/` and `timing/24/` in `studies.csv`.
- **Choice of forecast.** Compare [rescoring, earlier histories and conditional redraws](studies.md#history-future-and-decision-memory) with the [regret bound](controls.md#other-checks). In `studies.csv`, `memory/switches` counts changes of preference. `memory/lower` bounds the cost of missing the earliest 1,024 observations. `memory/increment_lower` and `memory/increment_upper` bound the benefit of extending a 512-step history to 1,024 steps.
- **Choice of model.** The [checkpoint comparison](studies.md#checkpoint-scope) uses model-specific interventions. The [gate and message exchange](studies.md#gate-and-message-exchange) examines a response inside Timestral. Both have [limits on independent replay](#reported-comparisons).

### What happened at weather stations?

- **United States.** Separate [seasonal access and the later fitting study](studies.md#us-weather-and-resampling). See the [paired alignment contrast](controls.md#retrospective-weather-checks) and [sampling rules](records.md#us-station-inputs). The two shifts use different lags.
- **Germany.** Compare [original, fixed and refitted panels](#german-analyses) under the [same fitting rules](records.md#matched-fitting). Check [station selection and scales](records.md#reconstructing-the-weather-inputs), [paired uncertainty](#inference-and-missing-information) and the [retrospective choice among nine adjustments](controls.md#retrospective-weather-checks).

## Check a result offline

From the repository root, follow the [offline quick start](../README.md#run-offline). The following commands need only Python 3.10 or later and its standard library. They read [summary inputs](../data/inputs.csv) and write the tables under `build/`.

```sh
python reproduce.py --all
python reproduce.py --verify
python comparisons.py
python diagnostics.py
python weather_summary.py
```

Read the [oracle scale and three denominators](fresh-results.md#where-do-the-forecasts-fall-between-the-two-oracles) alongside the separate console output from `comparisons.py`. The [mixture calculation](fresh-results.md#what-if-long-contexts-are-more-frequent) uses the recurrent estimates at the two observed lengths.

Open `studies.csv` for the synthetic and US studies, `german.csv` for the German evaluation, or `diagnostics-v1.csv` for additional paired contrasts and observed minima. Filter by `id`. For example, after the build, run this in Python to compare the two references for the same adjusted German forecast.

```python
from pathlib import Path
from weather_summary import index

rows = index(Path("build/german.csv"))
for key in ("21/issuedN/pinMean_G", "21/S/pinMean/G"):
    row = rows[key]
    print(key, row["reference"], row["den"], row["pct"])
```

The first comparison saves **4.05%** against the original forecast as issued. The second saves **4.13%** against the original forecast adjusted with the same objective and history mean. Both use the same 21 stations. The denominator changes. For paired ratio limits read `pct_low` and `pct_high` from the same row.

The [archived index](#archived-index) preserves the original numbering. In `weather_summary.py` the printed table labels refer to earlier papers. Use the output keys above to identify the comparison. A [calculation from a summary](#evidence-classes) cannot verify how the underlying forecasts were made.

## Matched comparisons

Chronos-2 predicts the same eight leads at nine deciles. Risk is mean expected **single pinball**. Each pair carries both tasks and both lengths with equal weights. L has no target recurrence and O has recurrence. N is the unmodified forecast, W doubles companion odds at unit total, C3 scales the whole output and G doubles the companion contributions.

**Initial 512 pairs.** In [matched.json](../data/matched.json) use `N`, `C` and `G` for risks. Subtract `key_saving` from N for W. In `studies.csv`, `matched/test1` through `matched/test8` preserve the original nulls. The aggregate calculation applies Holm to supplied probabilities. Reconstructing the intervals needs [draw-level contrasts](bootstrap.md#one-row-per-independent-draw).

In `diagnostics-v1.csv`, start with `matched.L.S` or `matched.O.S` for marginal limits on N − G. The suffixes `A`, `B` and `I` give N − W, C3 − G and B − A. The historical `order` contrast has the opposite sign to I. `matched.delta.B` gives O minus L. The scale ratio `matched.c3_ratio` divides the change in N − C3 by the change in N − G in absolute loss units. Dividing the percentages mixes denominators.

**New 18,432 pairs.** Read the [joint and marginal intervals](fresh-results.md) without running the model. Generating new forecasts requires the [pinned model and environment](fresh.md#environment) and the [fixed design](fresh.md#frozen-choices). A completed run produces `runs/fresh/bank/inference.json` under scope `fresh18432.rq024`. The primary stream `10000` and sensitivity stream `100000` resample the same pairs.

| Within each stream | Interpretation |
| --- | --- |
| `tests`, P1 through P8 | [Eight planned comparisons](fresh-results.md#eight-planned-comparisons-with-multiplicity-control) with multiplicity control |
| `ratio` | Cross-task ratio of absolute savings |
| `secondary` | `L.N`, `L.W`, `L.C3`, `L.G` and corresponding O risks. Here `C` means the saving against N. |
| `secondary`, `O.512.B` and `O.2048.B` | C3 minus G at each length in O. Replace O with L for the other task. `O.B` averages lengths and `delta.B` compares the two task averages. |

The [additional paired checks](fresh.md#optional-paired-checks-on-the-sealed-losses) include W minus G. Separately, [threeway.py](../threeway.py) compares the **changes** with length. Under `stats` in [the aggregate summary](threeway.json), `B.DL` and `B.DO` give long minus short within each task. `B.OL.512` and `B.OL.2048` compare tasks at each length. `B.J` is the difference of the length changes, equal to `S.J` minus `C.J`. The [data terms](../DATA_LICENSE.md#synthetic-analyses) apply to this review-only summary.

## Reported comparisons

The [historical estimates](../reference/reported.csv) include selected controls. The complete delay-response comparisons, checkpoint selection results and Timestral exchange table are unavailable here. See [the response definitions](studies.md#distinct-response-experiments) for the measurements. The [selection calculation](controls.md#other-checks) needs supplied values and choices. Replaying its [paired uncertainty](bootstrap.md#uncertainty) additionally requires the 23 linked contrasts for each test draw. Neither the aggregate checks nor a passing test on artificial inputs reconstruct those records.

## Archived index

Start with the exact ID in `build/studies.csv` or `build/german.csv`. Join its first slash-delimited component to `prefix` in [claims.csv](../claims.csv), within the matching table. For German panels strip the score suffix after the first underscore before joining. The original page, section and table numbers in claims.csv refer to the archived manuscript *When Amplifying a Useful Signal Hurts the Forecast*. The index supplies those pages, population, unit of analysis, inputs, formula or function, precision and uncertainty. The row supplies the full output key, units, signed estimate and applicable endpoints. The other files are views or decisions derived from these rows.

For example, `19/S/pinMean/G` uses the fixed fits and the reduced population. Look up `S/pinMean/G` in family `all` of [contrasts.csv](../data/contrasts.csv). The numerator weights are +1 on `pinMean_N` and −1 on `pinMean_G`. The denominator is `pinMean_N`. In panel `19` the full risks are 0.1000736693788538 and 0.09436822362970872. Their difference divided by the first, times 100, is 5.701245676868005%. Rounding first would lose information.

## Evidence classes

| Label | What a reader can establish |
|:--|:--|
| `analytic` | Population result under the stated assumptions. The affine adjustment uses exact fractions before export. |
| `summary` | A new calculation from numerical summaries, such as a difference, Holm adjustment or Fieller inversion. |
| `paired records` | Calculable from complete linked records. No historical observation-level result belongs to this class here. |
| `quoted` | Historical estimate, probability, moment or interval provided as evidence. Reformatting it adds no replication. |
| `demo` | Invented mathematical example or test data with no empirical claim. |
| `restricted` | The necessary input or specification is unavailable for independent replay. |

`point_class` concerns the estimate alone. For instance, `matched/test1` has a computed point, historical limits and raw `p`, and a recalculated `holm`. In `studies.csv` a blank endpoint means no interval is supplied for that row. The legacy `low90` and `high90` columns are empty because the Timestral mechanism results are excluded. In Germany the means in `R` rows are quoted, the linear combinations, standard errors and ratio limits are computed, and concentration shares are supplied. The separate [reported table](../reference/reported.csv) records additional historical controls and qualifications. Its displayed endpoints never enter the computations.

## German analyses


The [sampling record](records.md#reconstructing-the-weather-inputs) separates the 15,372 possible times from sampled occasions. The German study used hourly soil temperature at 10 cm with shallow soil temperature and solar radiation. The 21 sites contributed 672 forecast occasions for fitting in March–June 2026 and 3,353 for evaluation in August–November.

**The adjusted advantage survived station exclusion. The unadjusted ranking was sensitive to the two excluded stations.** On 21 sites, amplification lost 2.74% as issued and saved 4.13% after both forecasts received a smooth adjustment with the 512-hour target mean. Excluding two stations left the issued comparison inconclusive. The adjusted advantage remained with both fixed and refitted rules.

<picture>
  <source media="(max-width: 700px)" srcset="figures/german-sensitivity-mobile.png">
  <img src="figures/german-sensitivity.png" width="100%" alt="Paired absolute savings with the original fits. The issued G interval crosses zero on 19 stations. Both adjustments with the history mean favor the edit on both panels.">
</picture>

Both panels use the original fits. Open points omit the mean and filled points include it. Circles show G and squares show C3. Each interval spans five design standard errors on either side of the estimate. For issued G at 19 sites the point estimate is positive, but the interval spans zero. The plot uses **absolute** differences in scaled twice-pinball loss multiplied by 1,000. The table gives **percentages** relative to the risk of the unmodified model under each rule and panel. Positive values favor the edit. Stations and months have equal weight within their respective levels.

| Fit / evaluation sites | Output rule | Original risk | G saving | C3 saving |
|:--|:--|--:|--:|--:|
| 21 / 21 | Issued | 0.211547 | −2.74% | −3.46% |
| 21 / 21 | LS + mean | 0.218002 | +6.03% | +4.67% |
| 21 / 21 | Smooth + mean | 0.211736 | +4.13% | +3.31% |
| 21 / 19 | Issued | 0.098990 | +0.26% | −0.84% |
| 21 / 19 | Smooth + mean | 0.100074 | +5.70% | +4.29% |
| 19 / 19 | Smooth + mean | 0.100027 | +6.17% | +4.67% |

For issued G on 19 sites the paired saving is +0.000262 with limits [−0.002856, +0.003380]. Keeping the original fits, smooth G with the 512-hour history mean saves **5.70125%** [3.23%, 8.02%]. Removing two sites from fitting as well changes the comparison again. The two stations with winter temperature ranges of 0.2 and 0.5 °C account for 46.45% of the change in G’s relative performance after smooth adjustment. Reweighting the remaining stations reduces this change by 40.81%. On the full panel, access to the mean improves C3’s relative performance more than G’s, even though G finishes with lower loss. The reversal is sensitive to the station population. The data do not establish that both the initial disadvantage and the adjusted advantage exceed 2% each.

**The unmodified model already delivers most of the gain over calibrated persistence.** On 21 sites it saves 74.13% as issued, compared with 75.18% for smooth G with the mean. Switching from the unmodified forecast to that fitted G saves 4.05% of the former’s loss. This last comparison changes both the edit and the output rule. On the unscaled twice-pinball score it reduces loss from 0.4245 to 0.4080 °C. The original forecast supplies 98.86% of the gain over simple persistence. Three basic benchmarks cannot establish superiority over strong local forecasting systems.

In a retrospective check, joint adjustments fitted in the US gave G a 4.06% advantage over the original model with its own US adjustment on German observations. Overlapping dates limit interpretation as a test of future performance. These weather experiments use Chronos-2. The four-checkpoint comparisons use synthetic tasks.

### Reading the output keys

Chronos-2 predicts 10 cm soil temperature over eight hours. Each origin contributes nine deciles per lead. The main score divides twice pinball by the station’s winter interdecile range. [Joint means and covariance](../data/germany.json) and [contrast weights](../data/contrasts.csv) supply the inputs for `german.csv`. [Sampling weights](records.md#joint-sampling-calculation) determine the target population.

| Prefix | Population, fit and uncertainty |
|:--|:--|
| `original` | Historical 21-station analysis. Four H contrasts use three design SE. The other 111 rows use four. Original ratios retain their own denominators. |
| `21` | Same 3,353 later origins and 672 fitting origins, retrospective five-SE family. |
| `19` | Remove 666 observations in eight census cells from evaluation. Keep the 21-station fits. There are 2,687 later origins. |
| `refit` | Same 2,687 observations after removing 64 earlier fitting cases too. The new fits used 608 earlier origins. Issued forecasts and station-specific baselines stay fixed. |

The `21` and `19` panels also have `_degree` (twice pinball in °C), `_floor` (minimum evaluation scale of 1 °C), `_selected` (cell weight proportional to sampled size) and `_eligible` (weight proportional to frame size). The floor is inactive on 19 sites. Alternative targets retain the original fits. Equal cell weights are the default. These rows overlap and must never be treated as independent replications.

- `raw` means issued. `ols` and `pin` mean least squares and smooth pinball location. `Mean` adds the history mean and `Day` uses the 24-hour lag instead. `R` as a procedure is the pooled four-parameter correction, `joint` a separate joint fit, `US` the transferred fit. Arm `C` denotes C3.
- `R` as a metric gives risk. `S` is the loss of the unmodified forecast minus the edited loss under the same adjustment. `direct` is C3 minus G. `B` is a procedure's own risk without the mean minus its risk with the mean. `H` is the change in S from adding the mean, also B(edit) − B(native). `specific` is H(G) − H(C3). `day` compares S with mean to S with the day lag. `objective` compares smooth to LS at fixed feature access. `dominates` adds and subtracts that objective difference from H.
- `last`, `climate`, `cal` and `issuedN` subtract the candidate from measured persistence, fitting climatology, calibrated persistence and the unmodified forecast as issued. Their percentages divide by the named positive reference. Percentages in `central.csv` divide by the row’s risk for the unmodified forecast. `reference` and `den` give the actual column and number for every ratio in `german.csv`.
- `raw2` is issued cost above 2% of issued N. `S2` subtracts 2% of matched N from adjusted saving. `B2` uses each edit's own short risk. `H2` and `specific2` use issued N. `direct2` uses fitted C3. These are linear margins applied **before** computing variance. The historical descriptive B ratio divides by issued N, while retrospective B divides by the arm's own short risk. Read the coefficients for each metric directly in the contrast file.
- A reversal requires strictly negative issued S and strictly positive mean-adjusted S. A material reversal requires both corresponding 2% margins to be positive. The point and interval tests are distinct. An interval touching zero stays open. Positive H alone cannot certify either reversal.

### Follow a comparison across panels

In `german.csv`, compare `21/S/pinMean/G`, `19/S/pinMean/G` and `refit/S/pinMean/G`. Read `19/S/raw/G` alongside them. Its interval spans zero, so the issued ranking on 19 sites is uncertain. Use `21_degree/S/pinMean/G` for the unscaled difference and `21/cal/pinMean_G` for the saving against calibrated persistence.

In `diagnostics-v1.csv`, `de.21.min.N`, `de.21.min.C` and `de.21.min.G` identify observed minima. The `de.19` rows repeat the search on retained stations with fixed fits. These comparisons use evaluation outcomes to choose the procedure. They carry no prospective performance guarantee.

A useful check on the full panel is `H/pin/G` = 0.015475, whereas the change from issuance is 0.014544 and the final saving is 0.008754. Under smooth fitting the C3 disadvantage falls by 0.000905, leaving G ahead by 0.001739. The selective recovery claim fails. The smooth objective's effect without mean access exceeds the smooth H, so feature dominance fails as well. About 70.5% of G's LS own gain offsets the harm from short LS, measured against issuance.

## Inference and missing information

For a vector of mean risks μ and its paired covariance V, x = a′μ has variance a′Va. Use the same matrix for the denominator y and cross term Vxy. Fieller endpoints solve

```text
(x − r y)² = z² (Vxx − 2r Vxy + r² Vyy).
```

The code checks separation of y from zero and uses stable quadratic roots before converting to percentages. Precomputed maximum variance shares above 0.5 withhold direction. The supplied main contrasts have positive variance and pass the safeguard. Zero variance from insufficient noncensus information is grounds to withhold inference. These are approximate finite-frame calculations conditional on the fitted procedures. They do not measure transfer to other stations or years, refitting uncertainty or adjustment for deployment selection.

Removing census cells leaves every random component unchanged except for multiplication by 21/19. Thus V on the fixed 19-site panel is (21/19)² times the original V, and SE of the composition change is (21/19 − 1) times the corresponding full SE. This identity does not apply to refits or ratios. `change/pin/share_pct` is 100 × (1 − 19 H19 / (21 H21)), the removed sites' 46.45% contribution. The renormalized fall `drop_pct` uses 100 × (1 − H19 / H21), or 40.81%. Refitting changes LS H by −0.024887 and smooth H by +0.000057. Their reported intervals need between-fit covariance for independent reconstruction.

The aggregate files cannot recover origin joins, fitting coefficients, sampling keys, variance contributions by cell, or single-site and monthly diagnostics. They cannot establish that the historical forecasts used the intended checkpoints. Independent neural replication needs the exact model and runtime, preprocessing, intervention code, same inputs, draw coupling and forecasts. Reconstructing bootstrap inference also needs the paired draw-level statistics, nonlinear estimands and the historical resampling counts or an exact random stream. No restricted inputs are read.

## Precision and verification

[inputs.csv](../data/inputs.csv) lists eligible files and SHA-256 values with LF line endings. Expected values live separately in [checks.csv](../reference/checks.csv). The built-in comparison checks the five generated files byte for byte against a fresh computation on the same machine and checks selected numbers against those external targets. It never uses expected values to build an estimate. The paired method is separate. Its output identifiers and inputs are described in [the bootstrap guide](bootstrap.md). Numerical checks use **absolute** tolerances. Binary64 summary arithmetic uses 5 × 10⁻¹², German linear checks 10⁻¹² and percentage checks 3 × 10⁻⁸ percentage points. The timing critical value is published to six decimals, so limits allow 10⁻⁹. Exact counts require equality.

For displayed values allow half a unit in the last place plus floating rounding. For linear functions of rounded inputs, add the half-units multiplied by the absolute coefficients and include target rounding. The rounded long-history standardized interaction is −0.014103 versus −0.014102 in the earlier arithmetic check, within the four-cell bound. The bounded decision calculation uses the displayed moment and the companion's 1.1 × 10⁻⁸ endpoint check. Extra digits in an output are arithmetic precision only.
