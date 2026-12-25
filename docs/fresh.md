# Fresh matched Chronos-2 experiment

**Completed on 18,432 new paired roots.** The run passed pretrained fixture checks and produced 294,912 grouped forecasts. [Results and uncertainty](fresh-results.md) cover the informative matched comparison at one checkpoint. The 512 historical roots and 4,096 remote-history planning draws are separate. Exact historical replay remains unavailable.

Two full H100 SXM 80 GB devices each handled 9,216 roots. In three concurrent mixed windows the slower worker achieved at least 53.65, 188.06, 307.54 and 434.35 logical forecasts per second at batch sizes 1, 4, 8 and 16, respectively, rounded to two decimals. B4 beat B1, so the B2 fallback was unnecessary. B16 passed the numerical and grouping checks on both devices. The scientific phase took 337.15 seconds for 18,432 physical forwards across the pair, excluding setup, qualification and postchecks. These timings describe this run only.

The original CPU seal command reserialized numeric batch keys in a different order after reading JSON. The corrected command hashes the exact qualification file bytes. Those bytes matched the original pre-generation plan. We ran the corrected seal against the frozen library and verified the complete bank. The model, generator, scoring, bootstrap and scientific records were unchanged. A regression test checks that even a one-byte alteration is rejected.

## Environment

Use CPython 3.12.10 and an isolated environment. The tested Linux run used PyTorch 2.8.0+cu126, CUDA runtime 12.6, driver 595.112.07, NumPy 2.4.2 and Chronos Forecasting 2.2.2. The [requirements](../experiments/chronos2_matched/requirements.txt) pin all eight direct scientific dependencies. From the repository root on Linux with compatible NVIDIA drivers run

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cu126
python -m pip install -r experiments/chronos2_matched/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
```

On Windows PowerShell use

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cu126
python -m pip install -r experiments/chronos2_matched/requirements.txt
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
```

Use Linux for the dual-device controller, which reads /proc/meminfo. The input generator and analysis run on CPU. The model reader accepts a CPU device for portability but has no CPU inference validation. Leave the historical data and references aside. The commands below use the package, bootstrap.py and diagnostics.py.

## Checkpoint and execution

Only fetch needs network access after installation. Review the [upstream terms](https://huggingface.co/amazon/chronos-2/tree/29ec3766d36d6f73f0696f85560a422f50e8498c) before downloading. The loader uses the installed Chronos implementation and local safetensors. No model code is downloaded from the checkpoint.

```sh
python -m experiments.chronos2_matched fetch --model runs/model
python -m experiments.chronos2_matched check --model runs/model
python -m experiments.chronos2_matched smoke --model runs/model --run runs/technical
```

Alternatively place only config.json and model.safetensors from amazon/chronos-2 revision `29ec3766d36d6f73f0696f85560a422f50e8498c` in runs/model, then run check. The required SHA-256 values are `ef1143bfdc9c0376d9a056eefca46cb4b1ec3d0ffacd541ff56feb40fb708031` and `ddcda3c7508bf2528087723e98a20707cc04b7f370ae275a9fd88078ddba4f42` respectively.

The full command includes smoke and timing on the same pair. Skip the separate smoke command when doing the full run. Use exactly two full H100 SXM 80 GB devices on one host. The program does not provision hardware, set a provider deadline, monitor external charges or terminate a rental. Establish independent cleanup and accounting before running it. Supply a local JSON file with positive numeric fields `seconds` and `dollars` remaining at entry after previous liabilities, `hourly` for the whole host including proportional fees, `overhead` in seconds for remaining audit, readback and shutdown, and `cleanup` in dollars for an additional reserve of at least two. Allow for setup and pending charges exactly once. Use a new run directory. Never use example or advertised speeds as measurements.

```sh
python -m experiments.chronos2_matched full --limits runs/limits.json --model runs/model --run runs/fresh
```

Verify a lossless local copy of qualification.json, forward.json, progress records and bank including plan.json, both numbered directories and all 576 chunk/digest pairs. Each chunk contains 32 ordered roots, each bound to a history hash and 16 labeled scores. Seal on CPU after checking complete transfer. Keep the printed SHA-256 separately and replace SEAL below with it. Run the analysis after rental termination. Keep the same source bytes across machines.

```sh
python -m experiments.chronos2_matched seal --run runs/fresh
python -m experiments.chronos2_matched verify --digest SEAL
python -m experiments.chronos2_matched analyze --digest SEAL
python -m experiments.chronos2_matched plot --digest SEAL
```

The qualified run writes 294,912 grouped forecasts as compact losses. The two ranges [0,9216) and [9216,18432) contain 147,456 logical forecasts each. Physical scientific calls equal 294,912 divided by the common batch size. Technical calls are separate. Missing keys, stale source hashes, failed parity, unknown stock, a device mismatch or an inadequate protected budget preclude credit. Preserve partial directories for diagnosis. There is no automatic new scientific attempt. Sealing regenerates input digests. The SHA binds bytes, not the truth of a claim about their origin.

## Frozen choices

- Take the unsigned big-endian first 128 SHA-256 bits of UTF-8 `TSFM-B/AV1-11/chronos2/public/18432/v1`, giving 285463845532787703177420026136744167610. Use NumPy PCG64 with SeedSequence spawn key (zero-based root, component). Components 0–3 draw X, Z, e in standard units and the eight stationary predecessor normals. Components 4–7 dither L, O, X, Z. The technical domains are `TSFM-B/technical/check/v1` and `TSFM-B/technical/timing/v1`.
- Generate 2,048 times with 16 presample source ticks. L is .4 X at lag 8 plus .4 Z at lag 16 plus √.68 e. O adds .6 times its own lag 8, initialized with independent normals of SD 1.25. Round to the adjacent upper tick with probability equal to the fractional tick, on a 2⁻¹⁶ grid. Both laws share displayed sources. Slice the last 512 rows directly. This construction follows the historical coupling with a new stream and no irrelevant channels.
- Each group has target, X, Z in that order. Use FP32 eager evaluation with gradients, autocast and TF32 disabled. All past entries are observed. Preserve per-row normalization, asinh, time positions, the registration token and two future patches. In blocks 0–10 only, change the target row after group softmax and before projection at every head and token. See the [four operations](controls.md). The last group block is untouched. W adds log 2 to the two eligible logits. Check against the algebraic formula. Later blocks evolve separately.
- Restore all 32 leads through the upstream inverse. Select trained deciles 0.1 through 0.9 and sort within each lead. Use only leads 1–8. Plug the last eight displayed target and X values and Z at positions −16 through −9 into the corresponding law. With u = (q − μ)/σ evaluate σφ(u) + (q − μ)(Φ(u) − τ). Average equally over the 72 coordinates and both lengths within root.
- Compare unmodified and identity calls exactly on the same input. Require identical masks and unchanged companion rows locally. Allow absolute and relative 2×10⁻⁵ for W arithmetic. Compare all raw and restored values and ordered deciles across grouping, permutation and changed neighbors at absolute 5×10⁻⁵ plus relative 2×10⁻⁵. Allow 2×10⁻⁶ each for mean losses. These fixed FP32 reduction allowances are small compared with the historical differences. They do not promise bitwise agreement on different systems. B1 is mandatory. Compare B4 and try B2 if B4 fails or is slower. When B4 improves on B1, test B8, then B16 if B8 improves on B4. Skip a wider trial if its estimated cost would put a feasible full run at risk. Extend the B1 fixture to cover every neighbor before comparing. Require exact agreement between the compact production score and the corresponding full diagnostic score. Select the highest minimum worker rate over three synchronized mixed windows, then add a 20% forward-time cushion. No scientific prefix is analyzed.
- In `bank/matched.csv`, S = N − G, M = W − C3 and dC = Δ(N − C3), where Δ always means O minus L. The ordered manifest binds the five columns S_L,S_O,M_L,M_O,dC to the complete bank. The historical 512-row reader stays separate. `bank/inference.json` reports absolute risks by length and law, signed effects, marginal paired intervals, and the original eight tests. Use PCG64 seeds 2026112709 for 10,000 primary draws and 2026113640 for 100,000 sensitivity draws. Count occurrences from row-major int64 indices, then divide once by 18,432 in float64. Use the existing finite-sample expansion, inclusive tails, linear quantiles, Holm and Bonferroni .05/16 per tail. The descriptive dC/ΔS interval is withheld if the denominator becomes unstable.
- B in O is the planned secondary comparison with a marginal two-sided 95% interval. A positive lower limit favors G over C3, a negative upper limit favors C3 and touching zero is inconclusive. Compare both risks with native and use the native risk as percentage denominator. ΔB = ΔS − dC is distinct from I within law. Compute changes in A, B and I from paired root differences before finding their marginal limits. These secondary contrasts do not change the eight protected tests. `bank/fresh.svg` displays A, B and I only. No historical and fresh draws are combined. This larger same-team comparison tests new histories at a single frozen checkpoint. It cannot establish transfer, training effects or unique mediation.
