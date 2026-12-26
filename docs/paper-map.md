# From the paper to the evidence

[Project overview](../README.md) · [Run offline](../README.md#run-offline) · [Study designs](studies.md) · [Rebuild the six displays](five-questions.md#rebuild-the-figures)

Start with **Figure 1** on page 2. Its arrows connect five questions across different studies. The locations below follow the 41-page manuscript. For the older numbering used by [claims.csv](../claims.csv), historical CSV page fields and the weather command, see the [archived index](evidence.md#archived-index).

## What can I reproduce?

- **Offline.** The [quick start](../README.md#run-offline) evaluates formulas and recalculates contrasts from summaries. Look up the exact `id` in `build/studies.csv` for synthetic and US results, `build/german.csv` for German results and `build/diagnostics-v1.csv` for extra controls. The new [comparison script](../comparisons.py) prints a separate report.
- **Fresh model run.** The [Chronos-2 procedure](fresh.md#start-from-a-clean-checkout) generates the 18,432 paired histories and 294,912 forecasts for the larger matched comparison. It cannot replay the initial 512 histories.
- **Paired records required.** Use a [complete scored run](fresh.md#recover-and-check-on-cpu) for the new bootstrap or [separate contrast files](bootstrap.md) for supported historical studies. The summaries alone cannot regenerate paired draws.
- **Reported only.** [Selected historical estimates](../reference/reported.csv) and the paper document results beyond the available records. A check of their arithmetic cannot validate the original forecasts.

## 1 · What information is available?

**Section 2 (p. 3), Figure 1 panel 1 and Equation (1).** A transformed copy changes the input layout while preserving the original observations. Compare `sensor/1/reverse`, `sensor/1/held` and `sensor/1/genuine` with their sample 2 counterparts. The [sensor summaries](../data/probes.json) are rounded. The six-state example in [theory.py](../intervention/theory.py) gives an exact offline check of how fitting can reverse the ranking. See `reader/N/issued` and `reader/G/adjusted`.

## 2 · How does the model respond?

**Section 3 (p. 4), Figure 1 panel 2 and Appendix B (pp. 23–24).** The [response guide](studies.md#distinct-response-experiments) separates a perturbation from a regression on unperturbed forecasts. Check `prefix/change` and `sign/half_difference` offline. The useful loading increased, but the error reduction did not clear the required margin.

**Table 8 (p. 23) and Appendix B.1 (p. 24).** Delay rotation, response size and the internal exchange controls have [limited replay coverage](evidence.md#reported-comparisons). The full 96-block comparisons and the failed noise control are reported only. The 32-block context comparison is a separate result, `native/longer_drop` in the historical estimates.

## 3 · Does the intervention improve the forecast?

| Paper location | Calculation and scope |
| --- | --- |
| Section 4 (p. 5), Equations (2) and (3), Figure 1 panel 3 | Check `oracle/own`, `oracle/full` and `oracle/gain` offline. [The Gaussian derivation](studies.md#matched-tasks-and-the-counterexample) uses continuous histories. The model score uses rounded inputs. |
| Section 4, four-operation diagram (p. 5) | [The four head reads](controls.md#four-ways-to-compute-the-same-heads-output) and `head_reads` in [theory.py](../intervention/theory.py) use one common input. The plotted self weight is illustrative. |
| Section 4.1, Figure 2 (p. 6), oracle comparison (p. 7) and Table 6 (p. 21) | [Initial risks](controls.md#paired-risks) come from [matched.json](../data/matched.json). Compare `matched.c3_ratio` with the fresh `ratio` in [the inference output](evidence.md#matched-comparisons). The ratios 95.50% and 91.72% use absolute savings. Check [oracle-relative positions](fresh-results.md#where-do-the-forecasts-fall-between-the-two-oracles) offline. |
| Section 4.2, Table 1 (p. 7), paired changes and mixture (p. 8) | In [threeway.json](threeway.json), compare `B.O.512` and `B.O.2048`. [The direct paired change](fresh-results.md#how-does-recurrence-change-the-context-effect) uses `B.J` and the covariance of `S.J` and `C.J`. The [mixture](fresh-results.md#what-if-long-contexts-are-more-frequent) uses the two observed endpoints. Both extensions are exploratory. |
| Appendix A, Table 5 (p. 20) | `matched/test1` through `matched/test8` use supplied historical probabilities. The [eight planned tests](fresh-results.md#eight-planned-comparisons-with-multiplicity-control) concern four contrasts. The recurrent G versus C3 average is secondary. Both resampling streams reuse the same observations. |
| Section 4.3 (pp. 8–9) and Appendix A.1 (p. 21) | Compare `matched/L/slope_change` with `matched/O/slope_change` and check `unit_variance/interaction`. The separate dose and length controls in [reported.csv](../reference/reported.csv) concern other samples. |
| Section 4.3 (p. 9), Appendix A.2 and Table 7 (p. 22) | The [historical checkpoint comparison](studies.md#checkpoint-scope) uses 256 shared test draws at length 512. The 20 estimates and three pooled comparisons are reported only. Interventions vary by checkpoint. |
| Section 4.4 and Table 2 (p. 10), Appendix C and Table 9 (p. 25) | Check `timing/16/reduction`, `timing/24/reduction` and the [18 margins](studies.md#timing-margins) from [timing summaries](../data/timing.json). Part of the narrowing comes from harm without recurrence. |

## 4 · Can older history change a decision?

**Section 5 (pp. 10–11), Table 3 (p. 11) and Appendix D (p. 26).** Compare `rescore/512/interaction` at fixed forecasts with `planning/0.6/G/interaction` at fixed future law. The [earlier-history display](studies.md#history-future-and-decision-memory) uses unrounded differences. Two of three predictions failed.

**Figure 1 panel 4, Equation (4) (p. 11) and Appendix D.1 (pp. 27–28).** The [history summaries](../data/history.json) separate `memory/switches` (998 conditional) from `memory/forced` (1,445 forced). Check `memory/lower` and `memory/increment_lower` offline. The [decision bound](controls.md#other-checks) assumes independent conditional redraws. The [full-precision calculation](redraw.md) starts from recovered side totals. Separate, controlled checks replayed 4,096 pairs and rescored archived predictions. The totals alone cannot verify the sampler. The level lower bound extends to raw gaps, while the clipped increment can be zero. The limits do not adjust for exploratory selection.

**Sections 5.1–5.2 (pp. 12–13) and Appendix G (pp. 33–41).** The [three-window study](decision-results.md) uses 18,432 independent roots. Read the [design](decision-methods.md), [paired tables](decision-tables.md) and [reproduction guide](decision-reproduction.md). The forecasts use all 2,048 rows in every comparison. The chooser sees 512, 1,024 or 2,048. Paired ridge is called the primary rule in the tables. Boosting+ uses the enriched features.

- **G.1–G.4.** Check [the 23 statements](decision-tables.md#the-23-numbered-statements), the [inference rules](decision-methods.md#which-uncertainty-statements-hold-together) and the [fold calculations](../experiments/history_choice/limits.py).
- **G.3.** Check the [post hoc capture limits](decision-tables.md#post-hoc-bound-on-full-history-capture) and the [sign of the paired numerator](decision-methods.md#post-hoc-bound-on-full-history-capture). Both use the same four-action opportunity at all windows.
- **G.5–G.6.** Compare [action use](decision-tables.md#action-use) and [opportunity given the visible rows](decision-tables.md#opportunity-at-each-visibility).
- **G.7–G.9.** Inspect [all five alternatives](decision-tables.md#learning-to-choose), [paired history changes](decision-tables.md#paired-gains-within-each-rule) and [the three transition matrices](decision-tables.md#primary-action-transitions).

The paper gives changes in millionths. Multiply a value in the detailed tables by 1,000 to convert thousandths to millionths. The paper rounds limits outward. The original repository tables round to nearest (−17.99% at 512 rows becomes −18.00% when rounded outward from full precision). The post hoc panel rounds limits outward as in the paper. Use the [unrounded calculations](decision-reproduction.md#1-check-the-summaries-offline) for decisions.

## 5 · Which forecast wins after adjustment?

Weather uses scaled **twice** pinball. The [sampling and fitting guide](records.md) explains the finite panels. The repository recalculates contrasts from supplied moments, without station observations or fitted forecasts.

| Paper location | Calculation and scope |
| --- | --- |
| Section 6 and Equation (5) (p. 14), Appendix E (p. 29) | Check `seasonal/alone_pct` and `seasonal/cost_pct` for the [83-site US study](studies.md#us-weather-and-resampling). Access helped, while the amplification interval allows either sign. `later/pinMean/G` belongs to the separate 85-site study. |
| Section 6.1, Figure 1 panel 5, Figure 3 (p. 15) and Appendix F (p. 30) | Compare `21/S/raw/G`, `19/S/raw/G` and `19/S/pinMean/G` with `refit/S/pinMean/G`. The [figure](evidence.md#german-analyses) keeps fits fixed with five paired design SE each way. After exclusion, the issued ranking is uncertain and the adjusted gain persists. |
| Equation (6) (p. 15), Section 6.2 and Table 4 (p. 16) | `original/H/pin/G` and `original/H/pin/C` compare recovery under smooth fitting. C denotes C3 here. C3 recovers more when the mean is added, yet G finishes ahead. The table uses three design SE. |
| Section 6.3 (p. 17), Appendix F.1 and Table 10 (p. 31) | Compare `21_degree/S/raw/G` with `21/S/raw/G` for dependence on scale. The [worked example](evidence.md#check-a-result-offline) distinguishes the 4.05% switch from the 4.13% matched comparison. |
| Appendix F.2 and Table 11 (p. 32) | `de.21.best.N` and `de.19.fixed.C` illustrate [retrospective minima](controls.md#retrospective-weather-checks) across nine rules. Choosing after evaluation gives no prospective guarantee. |

**Section 7 (p. 18) and Appendix F.3 (p. 32).** A useful input, a strong response and a better forecast are separate claims. [Evidence classes](evidence.md#evidence-classes) identify where the stored summaries stop and a new run or additional records would be needed.
