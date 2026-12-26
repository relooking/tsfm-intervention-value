# From the paper to the evidence

[Project overview](../README.md) · [Technical supplement (PDF)](technical-supplement.pdf) · [Source and build](build-supplement.md) · [Seven figures](five-questions.md#rebuild-the-figures)

**Figure 1** links five questions across different studies. Start with a question below, then follow the detailed numerical checks. The S numbers refer to the separate Technical Supplement.

| Question | Article | Supplement and evidence |
| --- | --- | --- |
| [Can the same observations help twice?](#information) | Section 2 | [Sensor comparisons](../data/probes.json) |
| [Does context affect response?](#response) | Section 3 and Appendix B | S2 · [Response experiments](studies.md#distinct-response-experiments) |
| [Does amplification improve accuracy?](#intervention) | Section 4, Figure 2 and Appendices A–B | S1 and S3 · [Four interventions](controls.md) and [matched results](fresh-results.md) |
| [Can a rule use more history?](#choice) | Section 5, Figure 3 and Appendices C and E | S5–S9 · [Decision results](decision-results.md) and [paired tables](decision-tables.md) |
| [Does the ranking survive adjustment?](#adjustment) | Section 6, Figure 4 and Appendix D | S4 · [Weather checks](evidence.md#german-analyses) |

## Information

The transformed channel is deterministic given the input. [The sensor summaries](../data/probes.json) retain the two exploratory samples and adverse control. A gain in this particular layout cannot establish that the copy adds information. See [theory.py](../intervention/theory.py) for the analytical checks.

## Response

[Prefix, delay and exchange controls](studies.md#distinct-response-experiments) use different receivers and perturbations. Table S2.1 gives the directional comparisons. Section S2.1 explains the exchange controls. The prefix coefficients measure response to an unchanged recent signal. They say nothing by themselves about risk. Preserve the failed noise check when reading the [reported comparisons](evidence.md#reported-comparisons).

## Intervention

The [Gaussian derivation](studies.md#matched-tasks-and-the-counterexample) gives optimal expected single-pinball loss before display rounding. The [four head operations](controls.md#four-ways-to-compute-the-same-heads-output) use illustrative weights. They match odds or total weight locally.

- **Matched pairs.** Figure 2 distinguishes [512 initial pairs](controls.md#paired-risks) and [18,432 fresh pairs](fresh-results.md#four-risks-on-the-same-histories). Use equal weights for both context lengths. Check the [eight planned tests](fresh-results.md#eight-planned-comparisons-with-multiplicity-control) separately from the [paired exploratory changes](fresh-results.md#how-does-recurrence-change-the-context-effect). Their uncertainty uses direct draws. Read [threeway.json](threeway.json) for the two resampling streams and [matched endpoints](../experiments/history_choice/matched_limits.json) for the common oracle scale.
- **Scope.** Tables S1.1–S1.2 give supplementary precision and the [checkpoint screen](studies.md#checkpoint-scope). Check [reported estimates](../reference/reported.csv) at their recorded precision. Changing the [context mixture](fresh-results.md#what-if-long-contexts-are-more-frequent) is a sensitivity calculation.
- **Timing.** Table S3.1 gives the timing grid. Section S3.1 separates changing the observed history from changing the future used to score a fixed forecast. Compare the [18 margins](studies.md#timing-margins), [timing inputs](../data/timing.json) and [earlier-history display](studies.md#history-future-and-decision-memory). Keep adverse effects on the favorable case.

## Choice

The [4,096 historical redraws](redraw.md) bound ideal decision value for a binary choice. The separate [three-window study](decision-results.md) evaluates selectors on 18,432 independent roots. All four forecasts use the full history. The primary evidence concerns clipped savings. Raw savings describe practical size.

| Supplement tables and figure | What to check |
| --- | --- |
| S5.1–S5.2 | [Fitting and sampling](decision-methods.md), [uncertainty allocation](decision-methods.md#which-uncertainty-statements-hold-together) and [23 statements](decision-tables.md#the-23-numbered-statements). |
| S6.1–S6.3 | [Menu frequencies](decision-detail.md#menu-and-history), [shares by twin law](decision-detail.md#action-shares-by-twin-law) and [switch diagnostics](decision-detail.md#conditional-twin-diagnostics). |
| S7.1–S7.2 | [Visible-history opportunities](decision-tables.md#opportunity-at-each-visibility), [fixed choices](decision-tables.md#always-choosing-one-forecast) and [fold limits](decision-detail.md#gains-over-fixed-actions). Withhold ratios when their denominators may vanish. Figure 3 uses the full-history denominator for every window. Compare [both capture intervals](decision-tables.md#post-hoc-bound-on-full-history-capture) and the [sign-dependent post hoc calculation](decision-methods.md#post-hoc-bound-on-full-history-capture). |
| Figure S1, S8.1–S8.2 | [All challenger estimates](decision-tables.md#learning-to-choose) and [paired history changes](decision-tables.md#paired-gains-within-each-rule) for six methods. |
| S9.1–S9.3 | [Three earlier-to-later matrices](decision-tables.md#primary-action-transitions) and [weighted contributions](decision-detail.md#reading-the-transition-tables). Use 18,432 root equivalents for weighted shares. |

Multiply thousandths in the main decision tables by 1,000 for millionths in Figure 3. Use the [unrounded calculations](decision-reproduction.md#1-check-the-summaries-offline) when comparing nearest and outward rounding. The [post hoc limits](decision-results.md#post-hoc-bound-on-full-history-capture) preserve the original simultaneous event.

## Adjustment

Check the [83-site US study](studies.md#us-weather-and-resampling) separately from [German joint risk inference](evidence.md#german-analyses). Figure 4 uses **scaled twice-pinball loss** and five design standard errors. Compare 21 stations with the fixed-map exclusion and the refitted 19-station analysis. Tables S4.1–S4.2 include unscaled and [retrospective comparisons](controls.md#retrospective-weather-checks). Use the [worked example](evidence.md#check-a-result-offline) to follow the covariance calculation and [records guide](records.md) for sampling and fitting.

## What can I reproduce?

- **Offline.** The [quick start](../README.md#run-offline) evaluates formulas and recalculates contrasts from summaries. Look up the exact `id` in `build/studies.csv` for synthetic and US results, `build/german.csv` for German results and `build/diagnostics-v1.csv` for extra controls. The [comparison script](../comparisons.py) prints a separate report.
- **Fresh model run.** The [Chronos-2 procedure](fresh.md#start-from-a-clean-checkout) generates the 18,432 paired histories and 294,912 forecasts for the larger matched comparison. It cannot replay the initial 512 histories.
- **Paired records required.** Use a [complete scored run](fresh.md#recover-and-check-on-cpu) for the new bootstrap or [separate contrast files](bootstrap.md) for supported historical studies. The summaries alone cannot regenerate paired draws.
- **Reported only.** [Selected historical estimates](../reference/reported.csv) and the paper document results beyond the available records. A check of their arithmetic cannot validate the original forecasts.

The [archived index](evidence.md#archived-index) explains older numbering in [claims.csv](../claims.csv), historical CSV page fields and the weather command.
