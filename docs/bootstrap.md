# Replaying paired inference

Use this program when you have the original paired loss contrasts for one of three historical studies. The CSV files are separate inputs. To repeat the larger 18,432-pair study, follow [the Chronos-2 procedure](fresh.md) instead. To work from summaries alone, use the [aggregate quick start](../README.md).

The optional program reads one file and writes JSON to standard output. It does not read estimates or inference targets. With CPython 3.12.10 and NumPy 2.4.2 (tested on Windows 11 x64), run from the project root with an authorized file in place of `contrasts.csv`.

```sh
python bootstrap.py contrasts.csv
python bootstrap.py contrasts.csv --stream independent
```

Without NumPy, the command stops before calculation. The [aggregate quick start](../README.md) remains available. Run `python -m unittest discover -s tests` for the [artificial examples](../tests/test_bootstrap.py). Their exact expectations test arithmetic, never empirical provenance.

## One row per independent draw

L denotes no target recurrence and O denotes recurrence. N is the original forecast, G doubles companion contributions, C3 scales the whole attention output and W doubles companion odds at fixed total weight. The [operation definitions](controls.md) give the formulas.

Use UTF-8 CSV without an index, preserving float64 precision and the original draw order. Do not mix studies. Check source identities, order, and pairing before export. The reader rejects missing or nonfinite values, unexpected headers, wrong counts and repeated complete rows. Resolve any real ties in entire rows against the original records. A file alone cannot prove independence, pairing or sign. Changing order changes the mapping from the historical random stream to cases.

For each decile τ, conditional mean m, standard deviation s and forecast q, the expected single pinball loss is (q−m)[Φ(z)−τ] + s φ(z), with z = (q−m)/s. Use the displayed parents of the scored law. Average over nine deciles, eight leads and linked contexts within each unit before resampling. Savings equal original loss minus edited loss. Common oracle terms cancel.

* **Initial matched study** uses 512 rows, `S_L,S_O,M_L,M_O` and optionally `,dC`. Keep the informative condition and average lengths 512 and 2,048 equally. S = N−G and M = W−C3 in loss units. W changes proportions at fixed total. C3 changes the total at original proportions. Δ denotes O minus L. P1–P3 test ΔS at 0, −0.003785, +0.003785. P4–P6 test ΔM at 0, −0.0049635, +0.0049635. P7 and P8 test S_O and M_O at zero. Earlier margin-setting draws stay outside the sample. The optional dC is Δ(N−C3). Its mean divided by mean ΔS gives a descriptive ratio. Divide the jointly expanded contrasts replicate by replicate for marginal limits. The program withholds the interval if the observed or any resampled denominator has absolute value at most `1e-12` or changes sign. This is no mediation estimate. Percent savings need separate aggregate original risks.
* **Standardized comparison** uses 512 rows and `L40,O32,L32,O40`. The four columns are S, averaging both lengths. For recurrence a = 0 or 0.6 and loading b = 0.40 or 0.32 divide by the fixed oracle gain k[√(1−a²)−√(1−a²−2b²)], where k is mean standard normal density at the nine deciles. The fifth statistic is (O40−L40)−(O32−L32) after scaling. All five nulls are zero.
* **Comparison across models** uses 256 test rows and all 23 columns in `PANEL` order in [bootstrap.py](../bootstrap.py). For each model, use five `T/model/condition` savings in order OL (Legacy), L40, O32, L32, O40 at length 512. Average both linked Legacy histories first. Append `P1,P2,P3`, the losses under always keeping the original forecast, always G and the structural rule respectively minus the loss under the frozen loading selector. Weight the 20 model and task combinations equally. Fix actions from the separate 128-draw screen. Do not reselect or treat checkpoints as independent samples. All 23 nulls are zero. No model-specific table or action file is included.

## Uncertainty

PCG64 generates n indices with replacement for each of 10,000 replicates at seed 2026112709, or 100,000 at 2026113640. Every column uses the same counts divided by n. The SHA-256 covers C-order little-endian float64 weights including an initial uniform row used only for the digest. For 512 units the historical digest is `e2d91e3a54cf8aa8f9291497c7c08adbe88e5f7653b27bc61844c0fa43859517`.

Expand deviations from the observed mean using the finite-sample factor in `expand`. Linear quantiles use .025 in each marginal tail and .025 divided by the full test count in each protected tail. With inclusive tail counts l and u, two-sided p is min(1, 2 × (1 + min(l,u)) / (B+1)). Holm uses the running maximum of sorted p times remaining family size, capped at one. A Holm rejection at .05 can accompany a protected interval spanning the null. The simulation floor falls from 2/10001 to 2/100001 on the second stream. This adds no independent units.

The procedures do not reconstruct projection refits, absolute risks, other controls, forecasts or the separate timing t intervals. See [study designs](studies.md) and [data terms](../DATA_LICENSE.md).
