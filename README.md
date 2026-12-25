# From Predictive Information to Intervention Value in Time Series Foundation Models

**Lilian Xu and Bertrand Hassani**

Should a model give more weight to an input that already improves its forecasts? In two tasks with identical gains for an ideal forecaster, doubling the contribution of the companion series in Chronos-2 **reduces loss by 2.90%** in one task and **increases it by 1.72%** in the other.

<picture>
  <source media="(max-width: 640px)" srcset="docs/figures/five-questions-mobile.png">
  <img src="docs/figures/five-questions.png" alt="Five questions connect TSFM-A on representation with TSFM-B on response. Amplification helps one matched task and hurts the other. Older history and output adjustment can change which forecast wins.">
</picture>

[Text version and study details](docs/five-questions.md) · [Large image](docs/figures/five-questions.png) · [Mobile layout](docs/figures/five-questions-mobile.png) · [Vector figure](docs/figures/five-questions.svg)

The traces illustrate the designs. The numbers summarize separate experiments. In the German study, adjustment includes the 512-hour target mean. On excluding two stations, the adjusted advantage remains and the issued ranking becomes uncertain.

## Run offline

Use **Python 3.10 or newer** with the standard library. There is nothing to install. From the extracted project directory, run

```sh
python reproduce.py --all
```

The command prints the main comparisons, checks the input inventory and writes four CSVs and a vector figure to `build/`. A warning identifies calculations that start from rounded summaries. To check the files against a fresh computation and 514 numerical references, then run the independent tests, use

```sh
python reproduce.py --verify
python -m unittest discover -s tests
```

The tests run without a previous build. Delete `build/` to start over. This version was tested with CPython 3.12.10 on Windows 11 x64. The optional paired tests skip when NumPy is absent.

## What changes inside the model?

In the recurrent task the fitted response of the median to the signal falls from 0.714 to 0.654 after amplification. Scaling the whole attention read (C3) reproduces 95.5% of the difference in loss savings across tasks. This descriptive ratio cannot establish mediation or equivalence. Restoring native timing narrows the gap by 36.3% and 34.8% in two further samples, partly by hurting the easier task.

## What did the weather experiments establish?

**Useful companions do not guarantee useful amplification.** In 3,984 forecasts across 83 US Climate Reference Network stations, current surface temperature and solar radiation reduced native loss by 8.36% against target-only forecasts and 8.42% against companions shifted back 28 days. Amplification increased loss by an estimated 1.83% relative to native, with paired limits of −0.30% to +4.08%. Its sign remains uncertain. Restoring temporal allocation on top of amplification increased loss by 3.94% of native risk.

A separate exploratory US comparison at 85 sites used 647 earlier origins, a seven-origin gap and 620 later origins. G lost 7.78% as issued and saved 4.35% with smooth adjustment and the history mean. Smooth adjustment without the mean already saved 0.41%. Its shifted subset used 364 days. These fits do not establish an adjusted result for the seasonal panel.

**What would change on a different network?** The German study used hourly soil temperature at 10 cm with shallow soil temperature and solar radiation. The 21 sites contributed 672 fitting origins in March–June 2026 and 3,353 later origins in August–November. In a retrospective check, joint adjustments fitted in the US gave G a 4.06% advantage over native with its own US adjustment on German observations. Overlapping dates limit interpretation as a test of future performance.

After building, run `python weather_summary.py` for the comparisons below, their denominators and source keys. These historical weather experiments use Chronos-2. The comparisons across four checkpoints use synthetic tasks.

## Which forecast wins in Germany?

**The adjusted advantage survives the omissions. The issued comparison on 19 stations is inconclusive.** The full-panel reversal cannot be generalized to the reduced panel. Scores below are scaled twice pinball, averaging stations and months equally. Positive savings favor the edit. Every percentage here divides by native risk **under the same rule and on the same panel**.

| Fit / evaluation sites | Output rule | Native risk | G saving | C3 saving |
|:--|:--|--:|--:|--:|
| 21 / 21 | Issued | 0.211547 | −2.74% | −3.46% |
| 21 / 21 | LS + mean | 0.218002 | +6.03% | +4.67% |
| 21 / 21 | Smooth + mean | 0.211736 | +4.13% | +3.31% |
| 21 / 19 | Issued | 0.098990 | +0.26% | −0.84% |
| 21 / 19 | Smooth + mean | 0.100074 | +5.70% | +4.29% |
| 19 / 19 | Smooth + mean | 0.100027 | +6.17% | +4.67% |

For issued G on 19 sites the paired saving is +0.000262 with limits [−0.002856, +0.003380]. Keeping the original fits, smooth G with the 512-hour history mean saves **5.70125%** [3.23%, 8.02%]. Removing two sites from fitting as well changes the comparison again. Two small-range stations contribute 46.45% of the smooth change in standing. Renormalizing the other stations reduces that change by 40.81%. On the full panel, C3 recovers more when given the mean under smooth fitting, while G finishes ahead. The stricter two-leg 2% reversal test remains open for G.

**Most of the gain over calibrated persistence already comes from native forecasts.** On 21 sites issued native saves 74.13% and smooth G with the mean saves 75.18%, both relative to calibrated persistence. Switching from issued native to that fitted G saves 4.05% of issued native risk. This last comparison changes both the edit and the output rule. On the unscaled twice-pinball score it reduces loss from 0.4245 to 0.4080 ?C. Issued native supplies 98.86% of the gain over simple persistence. Three basic benchmarks cannot establish superiority over strong local forecasting systems.

## What can I verify?

| File in `build/` | Question |
|:--|:--|
| `studies.csv` | How do oracle risks, matched signs, timing, probes, planning, decision bounds and US results fit together? |
| `central.csv` | What are the three baseline risks, N, G, C3 and paired savings under all five rules and three fitting/evaluation choices? |
| `german.csv` | Which joint means, linear contrasts, uncertainty limits, percentage denominators and sensitivity results support each conclusion? |
| `decisions.csv` | Which issued-to-adjusted reversals satisfy both interval requirements? |
| `german.svg` | What changes on removing two evaluation sites at fixed fits? |

The package recomputes 2,397 German rows, including 1,811 ratios, from **supplied joint means and covariances**. A reported risk remains an input. Conditional paired intervals can be reconstructed. This aggregate package excludes individual neural forecasts, individual weather records, original fitted coefficients and resampling draws. The private statistical check used paired score contrasts recovered from stored test forecasts. No model was run.

### Paired synthetic inference

| Study | What the supplied files support |
|:--|:--|
| RQ-024 · 512 paired draws | Compute the matched contrasts, the descriptive C3 ratio and Holm adjustment from summaries. Raw probabilities and limits are historical inputs. |
| RQ-025 · 512 paired draws | Compute the headroom-scaled interaction from four reported savings and fixed oracle gains. |
| RQ-028 · 256 test draws | Read the historical findings in the study guide. The cross-model cells and pooled selector tables are withheld. |

The [optional NumPy bootstrap](docs/bootstrap.md) works with separately supplied contrasts. None of the three historical samples ships here. The numerical references exclude the cross-model native response, checkpoint and Timestral gate checks. The gate, pilot and selector tables are also outside this distribution. The optional method needs all 23 checkpoint and selector contrasts together for RQ-028. All paper locators refer to the archived manuscript identified in [attribution](ATTRIBUTION.md).

- [Project repository](https://github.com/relooking/tsfm-intervention-value) · [Evidence guide and output keys](docs/evidence.md) · [machine-readable claim index](claims.csv) · [input inventory](data/inputs.csv)
- [Study designs, controls and adverse findings](docs/studies.md) · [checks on user-supplied records](docs/records.md)
- [Reference comparisons](reference/checks.csv) · [reported-only results](reference/reported.csv) · [attribution and citation](ATTRIBUTION.md)

## Licensing and citation

These terms are proposed for author review. [Apache-2.0](LICENSE) covers the original software. [CC BY 4.0](LICENSES/CC-BY-4.0.txt) covers the original documentation, artwork and specifically listed contributions to research tables. The [file inventory](data/REUSE.csv) identifies exceptions. Read [data terms](DATA_LICENSE.md), [source credits](THIRD_PARTY.md) and the [licensing guide](LICENSING.md) before reuse. [Citation metadata](CITATION.cff) identifies the project. Please record the commit you used.
