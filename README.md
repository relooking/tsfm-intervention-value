# From Predictive Information to Intervention Value in Time Series Foundation Models

**Lilian Xu<sup>1&#42;</sup> and Bertrand Hassani<sup>2,3,4,5</sup>**<br>
[lilian.xu@quant.global](mailto:lilian.xu@quant.global) · [bertrand.hassani@quant.global](mailto:bertrand.hassani@quant.global)<br>
\* Corresponding author: Lilian Xu

<details>
<summary>Affiliations</summary>

1. Quant AI Lab, Paris, France
2. QUANT AI Lab, C. de Arturo Soria, 122, 28043 Madrid, Spain
3. Department of Computer Science, University College London, Gower Street, London WC1E 6EA, UK
4. Centre d’Économie de la Sorbonne (CES), Maison des Sciences Économiques (MSE), Université Paris 1 Panthéon-Sorbonne, 106-112 Boulevard de l’Hôpital, 75013 Paris, France
5. Institut Louis Bachelier, Palais Brongniart, 28 Place de la Bourse, 75002 Paris, France

</details>

**If a forecaster benefits from observing another time series, should it give that series more weight?**

In two tasks, observing two companion series reduced an ideal forecaster’s expected loss by exactly the same amount. We then doubled their contributions inside Chronos-2. On **18,432 paired histories**, forecast loss fell **2.75%** when the target had no dependence on its own past and rose **1.83%** when it did.

Scaling the whole attention output preserved the relative weights and reproduced **91.72%** of the difference in absolute savings between tasks. A benefit from amplification alone tells us little about whether the model needed to focus more selectively on companions.

[Run offline](#run-offline) · [Reproduce with Chronos-2](docs/fresh.md) · [Compare results](docs/fresh-results.md) · [Technical supplement](docs/evidence.md)

<picture>
  <source media="(max-width: 760px)" srcset="docs/figures/five-questions-mobile.png">
  <img src="docs/figures/five-questions.png" width="100%" alt="Five studies connect useful information to action. Both tasks have the same optimal gain, but amplification has opposite effects. Earlier history can change the preferred forecast, and adjustment can reverse the ranking.">
</picture>

[Read the five questions in text](docs/five-questions.md) · [Enlarge the map](docs/figures/five-questions.svg)

The traces are schematic. The curves show prediction errors around the ideal conditional means. In the continuous Gaussian model, observing the companions reduces optimal quantile loss by 0.05413231 in both tasks. The bars measure what Chronos-2 actually saved relative to its original forecast on rounded inputs. The arrows connect questions across separate studies.

## Run offline

From a clean checkout, run these commands at the project root with Python 3.10 or later. The aggregate analysis uses the standard library.

```sh
python reproduce.py --all
python reproduce.py --verify
python diagnostics.py
python weather_summary.py
python -m unittest discover -s tests
```

The first two commands build the tables and German plot, then check the files and **514 numerical references**. A warning identifies rounded inputs. Diagnostics adds paired comparisons and two charts. The weather summary prints the reference risks used for percentages. [Check a result by hand](docs/evidence.md#check-a-result-offline).

## Four ways to use the same observations

**N** keeps the original forecast. **G** doubles the companions’ contributions. **C3** scales the entire attention output to match G’s total while keeping the original proportions. **W** doubles companion odds at the original total.

<picture>
  <source media="(max-width: 760px)" srcset="docs/figures/intervention-design-mobile.png">
  <img src="docs/figures/intervention-design.png" width="100%" alt="At an illustrative self weight of 0.60, target and companion weights are N 0.60 and 0.40, W 3/7 and 4/7, C3 0.84 and 0.56, G 0.60 and 0.80.">
</picture>

Each bar starts with the target weight, followed by the combined companion weight. The example uses **one hypothetical input**. Compare G with C3 to hold the total fixed, or with W to hold the relative odds fixed. These matches apply at that input. Later states can differ. [Formulas and exact weights](docs/controls.md#four-ways-to-compute-the-same-heads-output)

## What changes the decision?

| Amplification compared with the original | No recurrence | Recurrence |
| --- | ---: | ---: |
| [Initial 512 pairs](docs/controls.md) | 2.90% lower loss | 1.72% higher loss |
| [18,432 new pairs](docs/fresh-results.md) | 2.75% lower loss | 1.83% higher loss |

**Context length.** With recurrence, C3 beat G by just 0.062% of original loss on average. Their ordering reversed between 512 and 2,048 observations, yet the original forecast beat both at each length. [Paired uncertainty and exploratory interaction](docs/fresh-results.md#how-does-recurrence-change-the-context-effect)

**Earlier history.** A conditional redraw of the older half changed the preferred forecast in 998 of 4,096 pairs. How much the choice matters depends on the costs of getting it wrong. [Decision bounds and separate history comparisons](docs/studies.md#history-future-and-decision-memory)

**Adjustment.** At 21 German stations, amplification raised loss by 2.74% as issued and lowered it by 4.13% when both forecasts received smooth adjustments using the target history mean. Removing two stations preserved the adjusted gain and left the issued ranking uncertain. [German sensitivity](docs/evidence.md#german-analyses) · [US weather comparisons](docs/studies.md#us-weather-and-resampling)

## Reproduction scope

| Starting point | What you can check |
| --- | --- |
| [Included summaries](docs/evidence.md) | Gaussian optimum, historical effects, timing, decision bounds and paired weather inference. The [context calculations](docs/fresh.md#paired-context-interaction-on-cpu) also run offline. |
| [Paired records supplied separately](docs/bootstrap.md) | Historical resampling requires the original linked records. NumPy enables these calculations and the optional fixture tests. |
| [Fresh model run](docs/fresh.md#start-from-a-clean-checkout) | Generate 294,912 forecasts and recompute the eight protected tests and paired contrasts with 10,000 and 100,000 resamples. This study uses one frozen checkpoint and two nested lengths. |
| [Reported results](reference/reported.csv) | Some historical findings, including the cross-model screen, remain available only as summaries. Individual forecasts and station observations are excluded. |

[Study designs and mathematics](docs/studies.md) · [Checks on input records](docs/records.md) · [Claim index](claims.csv) · [Rebuild the six figures](docs/five-questions.md#rebuild-the-figures)

## Licensing and citation

These terms are proposed for author review. [Apache-2.0](LICENSE) covers the original software. [CC BY 4.0](LICENSES/CC-BY-4.0.txt) covers the original documentation, artwork and specifically listed contributions to research tables. The [file inventory](data/REUSE.csv) identifies exceptions. Read [data terms](DATA_LICENSE.md), [source credits](THIRD_PARTY.md) and the [licensing guide](LICENSING.md) before reuse. [Citation metadata](CITATION.cff) identifies the project. Please record the commit you used.
