# Reading the evidence

## Where to find each result

The [aggregate commands](../README.md#run-offline) recalculate historical contrasts and weather uncertainty from summary data. The [larger matched study](fresh.md) can generate new forecasts with a fixed model. It uses separate inputs and outputs. The table links the article to these two kinds of evidence. The [archived index](#archived-index) uses the earlier manuscript’s numbering.

| Article topic | Result IDs and location |
| --- | --- |
| Framework and response · §§3–5, Table 1, Appendix B | `reader`, `prefix`, `sensor` and reported controls in the study guide |
| Initial matched intervention · 512 pairs · §6, Table 13 | `oracle/gain`, `matched/test1` through `matched/test8` in studies.csv |
| Four attention operations and historical controls · §§6.2–6.3, Table 2, Figure 2 | `matched.L.A` through `matched.O.I` and `matched.delta.B` in diagnostics-v1.csv |
| Timing · §6.5, Tables 6 and 20 | `timing/16` and `timing/24` in studies.csv |
| Choice by history · §7, Tables 7–8, Appendix C | `rescore`, `planning` and `memory/lower` in studies.csv |
| US alignment and later fits · §8.1, Tables 21–22 | `seasonal` and `later` in studies.csv and `us.diff` in diagnostics-v1.csv |
| Station sensitivity and refits · §§8.2–8.7, Tables 9–12 and 23 | `original`, `21`, `19` and `refit` in german.csv. The original and retrospective comparisons have different interval multipliers. |
| Retrospective selection among nine procedures · Appendix F.3, Table 24 | `de.21` and `de.19` in diagnostics-v1.csv, original fits only |
| Checkpoint screen · §6.4 and Appendix G.1, Tables 5 and 25 | Reported only, user-supplied comparison in diagnostics.selection |
| Paired risks · §§6.2–6.3, Table 3 | [Initial 512 pairs](controls.md) from matched.json and [18,432 new pairs](fresh-results.md) in `secondary` under `L.N`, `L.W`, `L.C3`, `L.G` and their O counterparts |
| Context length and targeting · Table 4 | `L.512.B`, `L.2048.B`, `O.512.B`, `O.2048.B` and `delta.B` for the paired change across laws after averaging lengths |
| Fresh execution and precision · Appendices A.2–A.3, Tables 14–15 | [Full commands and seal check](fresh.md), `tests.P1` through `tests.P8` and [direct paired uncertainty](fresh-results.md) under `fresh18432.rq024` |
| Exploratory law × context × arm comparison · §6.3, Appendix A.4, Tables 4 and 16 | [Aggregate estimates and covariance](threeway.json) from [threeway.py](../threeway.py). See `stats` keys `B.J`, `S.J`, `C.J`, the respective `DL` and `DO` changes and `B.OL.512` and `B.OL.2048` for the two law gaps. [CPU procedure and limits](fresh.md#paired-context-interaction-on-cpu). |

For the fresh run, open `runs/fresh/bank/inference.json`. Its `scope` is `fresh18432.rq024`. Each stream (`10000` primary and `100000` sensitivity) has three groups of claims. The `tests` entries P1–P8 contain the eight planned comparisons, `ratio` gives ΔC/ΔS, and `secondary` contains absolute risks, savings and paired changes. Keys such as `O.B`, `O.512.B` and `delta.B` refer to the length average, short context and O minus L change respectively. In these keys `C3` denotes a risk and `C` denotes the saving against N. The fresh W risk is `O.W` or `L.W`. For the historical risk, subtract `key_saving` from N in `data/matched.json`. In either study A is N − W, B is C3 − G and I is B − A. The historical `order` key reverses the sign of I. Additional descriptive changes in W, C3 and G risks and the direct W − G comparisons come from the optional CPU calculation in the execution guide. They are separate from the frozen inference file.

The web plots split the initial comparison across two views. The first pairs three savings against the original forecast with a regression of the predicted median on the signal. Its slope measures a change in predictions. The second isolates the effects of doubling the companion odds at the two weight totals (A and B) and their interaction. Article Figure 2 also shows the larger sample. For the initial sample use `matched.L.S` or `matched.O.S` in diagnostics-v1.csv for marginal limits and `matched/test1` for the multiplicity-adjusted change across tasks.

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
