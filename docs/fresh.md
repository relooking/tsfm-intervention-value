# Reproduce the matched Chronos-2 comparison

**Does doubling the companion contributions help at both recurrence settings?** The [18,432 paired histories](fresh-results.md) compare the unmodified model with three changes to cross-series attention. Both lengths and both tasks use the same paired draws. The complete experiment produces 294,912 grouped forecasts. The initial 512 pairs and the exploratory study of earlier observations use other samples.

- With only the supplied summaries, [check the interaction arithmetic](#paired-context-interaction-on-cpu) or [run the historical aggregate calculations](../README.md).
- With a complete set of paired losses, [check the files and recompute the statistics on CPU](#recover-and-check-on-cpu). A bank here means the directory containing all scored draws, labels and source identities.
- To generate the larger study from scratch, begin below. The [fixed design](#frozen-choices) specifies histories, model interventions, tolerances and uncertainty. Exact replay of the initial 512 histories requires additional records.

Two full H100 SXM 80 GB devices each handled 9,216 roots. In three concurrent mixed windows the slower worker achieved at least 53.65, 188.06, 307.54 and 434.35 logical forecasts per second at batch sizes 1, 4, 8 and 16, respectively, rounded to two decimals. B4 beat B1, so the B2 fallback was unnecessary. B16 passed the numerical and grouping checks on both devices. The scientific phase took 337.15 seconds for 18,432 physical forwards across the pair, excluding setup, qualification and postchecks. These timings describe this run only.

## Start from a clean checkout

The [historical quick start](../README.md) runs offline on CPU. The steps here rebuild the larger experiment from generated histories and public weights. Use a fresh directory. If you already have the source archive, extract it and start at the environment step. Otherwise, with repository access, record the exact revision you checked out.

```sh
git clone -c core.autocrlf=false https://github.com/relooking/tsfm-intervention-value.git
cd tsfm-intervention-value
git rev-parse HEAD
git status --porcelain
```

The last command should print nothing. Use identical source bytes for generation and verification. Keep the weights, run directory and environment outside version control. The model host needs only the scientific package and its dependencies. Install the same pinned environment on the analysis machine before transferring outputs.

## Environment

Use CPython 3.12.10 and an isolated environment. The tested Linux run used PyTorch 2.8.0+cu126, CUDA runtime 12.6, driver 595.112.07, NumPy 2.4.2 and Chronos Forecasting 2.2.2. The [requirements](../experiments/chronos2_matched/requirements.txt) pin all eight direct scientific dependencies. From the repository root on Linux with compatible NVIDIA drivers run

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cu126
python -m pip install -r experiments/chronos2_matched/requirements.txt
python -m pip check
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -m unittest discover -s tests
python -m experiments.chronos2_matched --help
```

On Windows PowerShell use

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cu126
python -m pip install -r experiments/chronos2_matched/requirements.txt
python -m pip check
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
```

Use Linux for the dual-device controller, which reads /proc/meminfo. The input generator and analysis run on CPU. The model interface accepts a CPU device for portability but has no CPU inference validation. Leave the historical data and references aside. The commands below use the package, bootstrap.py and diagnostics.py.

## Checkpoint and execution

Only fetch needs network access after installation. Review the [upstream terms](https://huggingface.co/amazon/chronos-2/tree/29ec3766d36d6f73f0696f85560a422f50e8498c) before downloading. The loader uses the installed Chronos implementation and local safetensors. No model code is downloaded from the checkpoint.

```sh
python -m experiments.chronos2_matched fetch --model runs/model
python -m experiments.chronos2_matched check --model runs/model
```

Alternatively place only config.json and model.safetensors from amazon/chronos-2 revision `29ec3766d36d6f73f0696f85560a422f50e8498c` in runs/model, then run check. The required SHA-256 values are `ef1143bfdc9c0376d9a056eefca46cb4b1ec3d0ffacd541ff56feb40fb708031` and `ddcda3c7508bf2528087723e98a20707cc04b7f370ae275a9fd88078ddba4f42` respectively.

For a standalone hardware check only, use `python -m experiments.chronos2_matched smoke --model runs/model --run runs/technical`. Skip this when running the full experiment, which includes the same checks and timing.

### Full run on the model host

Use exactly two full H100 SXM 80 GB devices on one Linux host. The program does not provision hardware, set a provider deadline, monitor external charges or terminate a rental. Establish independent cleanup and accounting before running it. The controller reads the remaining time and money at entry. Update them after setup and prior liabilities. Account for the cleanup reserve once, within the remaining dollars.

On the model host, set the following environment variables to measured or budgeted values for the run. Use a fresh `runs/fresh` directory name that does not already exist. The script creates the limits file exclusively and rejects incomplete or invalid inputs.

| Variable | Meaning |
| --- | --- |
| `SECONDS_LEFT` | Remaining permitted operational seconds, at most 18,000 |
| `DOLLARS_LEFT` | Remaining all-inclusive budget in USD, at most 25 |
| `PAIR_HOURLY` | Protected USD/hour for the whole host including proportional fees |
| `OVERHEAD_SECONDS` | Time to allow for outstanding readback, verification and shutdown |
| `CLEANUP_USD` | Reserve within the remaining budget, at least USD 2 |

```sh
set -eu
python - <<'PY'
import json, math, os
from pathlib import Path

fields = dict(seconds="SECONDS_LEFT", dollars="DOLLARS_LEFT", hourly="PAIR_HOURLY",
              overhead="OVERHEAD_SECONDS", cleanup="CLEANUP_USD")
limits = {key: float(os.environ[name]) for key, name in fields.items()}
if (not all(math.isfinite(x) and x > 0 for x in limits.values())
        or not limits["overhead"] < limits["seconds"] <= 18000
        or not 2 <= limits["cleanup"] < limits["dollars"] <= 25):
    raise SystemExit("Check remaining time, cost and reserve")
with Path("runs/limits.json").open("x") as out:
    json.dump(limits, out)
PY
python -m experiments.chronos2_matched full --limits runs/limits.json --model runs/model --run runs/fresh
```

### Recover and check on CPU

After both postchecks pass, copy `qualification.json`, `forward.json`, the 72 `progress-*.json` records and `bank/` from `runs/fresh/` to the same relative location on the analysis machine. Preserve bytes, names and the two numbered bank directories. Use authenticated lossless transfer and compare file digests at both ends. Benchmark folders are unnecessary. Each of the 576 chunks binds 32 ordered roots to their history hashes and 16 labeled scores.

Check the copy before releasing the model host. From the analysis checkout run the following in a POSIX shell. The census rejects missing, duplicate or reordered units, rebuilds the input hashes and verifies all 294,912 scores.

```sh
python - <<'PY'
from pathlib import Path
from experiments.chronos2_matched import bank, protocol

path = Path("runs/fresh")
required = {"qualification.json", "forward.json", "bank"}
required.update(f"progress-{n:05}.json" for n in range(256, 18433, 256))
protocol.require(required <= {f.name for f in path.iterdir()}, "incomplete transfer")
_, manifest = bank.census(path / "bank", protocol.SCOPE, rebuild=True)
print(manifest["roots"], manifest["logical"], len(manifest["ordered"]))
PY
```

Expect `18432 294912 576`. Terminate any rental and verify removal. Run the remaining commands once on the verified local copy. Save the printed seal digest separately. Use the same shell for this sequence.

```sh
set -eu
seal=$(python -m experiments.chronos2_matched seal --run runs/fresh)
printf '%s\n' "$seal"
python -m experiments.chronos2_matched verify --run runs/fresh --digest "$seal"
python -m experiments.chronos2_matched analyze --run runs/fresh --digest "$seal"
python -m experiments.chronos2_matched plot --run runs/fresh --digest "$seal"
```

Read `runs/fresh/bank/inference.json` for both streams and `runs/fresh/bank/fresh.svg` for the paired component comparisons. Compare the estimates with the [reported results](fresh-results.md). A new run binds its own source, hardware and timing, so its file digests may differ.

### Optional paired checks on the sealed losses

To reproduce the extra descriptive rows in the results guide, keep the same `seal` variable from the preceding commands. This CPU calculation prints the signed estimates and paired 95% limits. It leaves the original files unchanged.

```sh
python - "$seal" <<'PY'
import json, sys
from pathlib import Path
import numpy as np
import bootstrap
from experiments.chronos2_matched import bank, protocol

path = Path("runs/fresh/bank")
loss, _ = bank.verified(path, protocol.SCOPE, sys.argv[1])
report = json.loads((path / "inference.json").read_bytes())
protocol.require(report["seal"] == sys.argv[1], "inference seal")
risks = loss.reshape(protocol.N, 2, 2, 4).mean(axis=2)
change = risks[:, 1] - risks[:, 0]
wg = risks[:, :, 1] - risks[:, :, 3]
matrix = np.column_stack((change[:, 1:], wg))
for draws, seed in bootstrap.STREAMS.values():
    point, samples, digest = bootstrap.expand(matrix, draws, seed, chunk=32)
    protocol.require(digest == report["streams"][str(draws)]["weights"], "weights")
    bounds = np.quantile(samples, [.025, .975], axis=0, method="linear")
    for i, key in enumerate(("delta.W", "delta.C3", "delta.G", "L.W-G", "O.W-G")):
        print(draws, key, float(point[i]), *map(float, bounds[:, i]))
PY
```

### Paired context interaction on CPU

Run `python comparisons.py` to print the [oracle-relative positions](fresh-results.md#where-do-the-forecasts-fall-between-the-two-oracles), paired interactions, SE and [mixture result](fresh-results.md#what-if-long-contexts-are-more-frequent). The calculation uses the covariance of the means directly, with rows and columns selected by `cov_order`. It leaves the eight historical outputs unchanged.

For the post hoc law × context × arm comparison, start with the [reported aggregates](threeway.json). With standard Python alone the following check reconstructs the three interactions from the task and length means and checks standard errors and the covariance identity.

```sh
python -m unittest discover -s tests -p test_threeway_summary.py
```

The file contains 23 signed estimates, root SDs (sample divisor n − 1), SEs and two sets of marginal 95% limits. In `stats`, `B.OL.512` is O minus L at 512, `B.DO` is long minus short in O and `B.J` is `B.DO` minus `B.DL`. See [the definitions and interpretation](fresh-results.md#how-does-recurrence-change-the-context-effect). Both matrices follow `cov_order`. Divide `cov_root` by 18,432 to get `cov_mean`. Exact linear dependencies make inversion inappropriate. The aggregates cannot regenerate the paired bootstrap intervals or verify individual histories.

**With your own complete sealed bank**, use CPython 3.12.10 and NumPy 2.4.2. No model, accelerator or credentials are needed. From the generation checkout, retain its exact `experiments/chronos2_matched` source bytes and the original seal digest. If needed, copy [threeway.py](../threeway.py) alongside the unchanged [bootstrap.py](../bootstrap.py) in a clean copy of that checkout. In a POSIX shell set `seal` to the digest saved at sealing, choose a new output file outside the bank and run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python threeway.py --bank runs/fresh/bank --digest "$seal" --out runs/threeway.json
```

[The bank reader](../experiments/chronos2_matched/bank.py) verifies the seal, ordered chunks and matched input. The script checks labels before reshaping all 294,912 float64 losses into root × law (L, O) × context (512, 2,048) × arm (N, W, C3, G). W stays in the coverage checks. It computes C3 − G directly and checks the difference of savings against the original forecast within each root and resample. The original inference file stays unchanged.

Each stream restarts PCG64, with seed 2026112709 for the main 10,000 draws and 2026113640 for the 100,000-draw Monte Carlo check. Each draw uses 18,432 independent uniform root indices with replacement, shared by every statistic. In batches of 32, `bootstrap.expand` counts int64 indices before normalization. It hashes one uniform row followed by the normalized little-endian float64 rows in C order. The uniform row contributes only to the hash. The code checks both digests, expands resampled means around the observed mean using the archived finite-sample factor and takes linear 0.025 and 0.975 quantiles. Compare `weights`, `stats`, `cov_root`, `cov_mean` and `length_averaged_B_gap` with the aggregate file. Your bank and input hashes identify your own run.

### Verifying a completed run

Use the SHA-256 of the original qualification file. Re-encoding JSON can change the order of integer batch sizes when they become string keys. For example, numeric order puts 4 before 16, while lexical order does the reverse. The command checks the original bytes directly, along with the batch size, source identity and both postchecks. A regression test rejects a one-byte alteration.

The seal binds the two ordered ranges [0,9216) and [9216,18432), each with 147,456 logical forecasts stored as compact losses. The physical call count equals 294,912 divided by the common batch size. Technical checks use separate inputs. Sealing regenerates input digests. A matching digest verifies file identity but cannot establish how the predictions were obtained.

Missing keys, changed source hashes, failed parity or a device mismatch invalidate the run. Preserve partial directories for diagnosis. The program does not retry an incomplete scientific run automatically.

## Frozen choices

- Take the unsigned big-endian first 128 SHA-256 bits of UTF-8 `TSFM-B/AV1-11/chronos2/public/18432/v1`, giving `285463845532787703177420026136744167610`. Use NumPy PCG64 with SeedSequence spawn key (zero-based root, component). Components 0–3 draw X, Z, e in standard units and the eight stationary predecessor normals. Components 4–7 dither L, O, X, Z. The technical domains are `TSFM-B/technical/check/v1` and `TSFM-B/technical/timing/v1`.
- Generate 2,048 times with 16 presample source ticks. L is .4 X at lag 8 plus .4 Z at lag 16 plus √.68 e. O adds .6 times its own lag 8, initialized with independent normals of SD 1.25. Round to the adjacent upper tick with probability equal to the fractional tick, on a 2⁻¹⁶ grid. Both laws share displayed sources. Slice the last 512 rows directly. This construction follows the historical coupling with a new stream and no irrelevant channels.
- Each group has target, X, Z in that order. Use FP32 eager evaluation with gradients, autocast and TF32 disabled. All past entries are observed. Preserve per-row normalization, asinh, time positions, the registration token and two future patches. In blocks 0–10 only, change the target row after group softmax and before projection at every head and token. See the [four operations](controls.md). The last group block is untouched. W adds log 2 to the two eligible logits. Check against the algebraic formula. Later blocks evolve separately.
- Restore all 32 leads through the upstream inverse. Select trained deciles 0.1 through 0.9 and sort within each lead. Use only leads 1–8. Plug the last eight displayed target and X values and Z at positions −16 through −9 into the corresponding law. With u = (q − μ)/σ evaluate σφ(u) + (q − μ)(Φ(u) − τ). Average equally over the 72 coordinates and both lengths within root.
- Compare unmodified and identity calls exactly on the same input. Require identical masks and unchanged companion rows locally. Allow absolute and relative 2×10⁻⁵ for W arithmetic. Compare all raw and restored values and ordered deciles across grouping, permutation and changed neighbors at absolute 5×10⁻⁵ plus relative 2×10⁻⁵. Allow 2×10⁻⁶ each for mean losses. These fixed FP32 reduction allowances are small compared with the historical differences. They do not promise bitwise agreement on different systems. B1 is mandatory. Compare B4 and try B2 if B4 fails or is slower. When B4 improves on B1, test B8, then B16 if B8 improves on B4. Skip a wider trial if its estimated cost would put a feasible full run at risk. Extend the B1 fixture to cover every neighbor before comparing. Require exact agreement between the compact production score and the corresponding full diagnostic score. Select the highest minimum worker rate over three synchronized mixed windows, then add a 20% forward-time cushion. No scientific prefix is analyzed.
- In `bank/matched.csv`, S = N − G, M = W − C3 and dC = Δ(N − C3), where Δ always means O minus L. The ordered manifest binds the five columns S_L,S_O,M_L,M_O,dC to the complete bank. The initial 512-pair study uses a different input file. `bank/inference.json` reports absolute risks by length and law, signed effects, marginal paired intervals, and the original eight tests. Use PCG64 seeds 2026112709 for 10,000 primary draws and 2026113640 for 100,000 sensitivity draws. Count occurrences from row-major int64 indices, then divide once by 18,432 in float64. Use the existing finite-sample expansion, inclusive tails, linear quantiles, Holm and Bonferroni .05/16 per tail. The descriptive dC/ΔS interval is withheld if the denominator becomes unstable.
- B in O is the planned secondary comparison with a marginal two-sided 95% interval. A positive lower limit favors G over C3, a negative upper limit favors C3 and touching zero is inconclusive. Compare both risks with the unmodified forecast and use its risk as the percentage denominator. ΔB = ΔS − dC is distinct from I within law. Compute changes in A, B and I from paired root differences before finding their marginal limits. These secondary contrasts do not change the eight planned tests. `bank/fresh.svg` displays A, B and I only. No historical and fresh draws are combined. This larger same-team comparison tests new histories at a single frozen checkpoint. It cannot establish transfer, training effects or unique mediation.
