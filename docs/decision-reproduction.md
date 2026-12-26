# Reproducing the history comparison

[Study design](decision-methods.md) · [Earlier redraws](redraw.md) · [Separate matched study](fresh.md)

**[Results for 18,432 roots](decision-results.md).** Check the calculations from grouped data with Python alone. To audit how a decision was made, you need the underlying histories, fitted decisions and paired scores. To rerun the model, use a separate numerical environment and the explicit commands in step 4.

Run from the checkout root. The first route checks both the earlier redraws and the separate four-action study. Use fresh private output directories for any work with individual histories. No command here provisions computing resources.

## 1. Check the summaries offline

Python 3.10 or later suffices. No weights, data downloads, model execution or fitted rules are needed.

~~~sh
python -m experiments.history_choice.planning
python -m experiments.history_choice.evidence
python -m experiments.history_choice.report
python -m experiments.history_choice.companion
python -m experiments.history_choice.limits > ../decision-limits.json
python -m unittest discover -s tests
~~~

The [companion command](../experiments/history_choice/companion.py) prints [menu, twin and fold results](decision-detail.md). It checks the axes and both margins of each transition matrix, bounded and raw gain totals, and the pooled frequencies from the [reported assignments](../experiments/history_choice/assignment.csv). Verifying the split within the two assignments, the finer W tie counts and the return weights from scratch requires the original paired records. Use the [evidence guide](paper-map.md#choice) to compare the outputs with Appendices E and F. The JSON report gives unrounded paired estimates and limits for [Figure 5](five-questions.md#rebuild-the-figures).

The [report](../experiments/history_choice/report.py) reads the [grouped scores](../experiments/history_choice/moments.json) and prints the three-window comparison, the 23 numbered statements, the opportunity and the six history profiles. Add `--write` to the report command to rebuild the detailed Markdown tables in place. The limits command exports all fold endpoints and benchmark comparisons as JSON. [Detailed tables](decision-tables.md) also show how often choices changed. See [the main reproduction commands](../README.md#run-offline) for the other studies.

For each window under `selectors`, look in `primary` for `post_hoc_full_capture`. Its `paired_lower` and `intersection` use fractions. The [new panel](decision-tables.md#post-hoc-bound-on-full-history-capture) multiplies by 100 and rounds limits outward to two decimal places. The calculation uses the unrounded `lower`, `oracle.band` and `group24.band`. It retains the original `capture_band` and success flag. A zero opportunity makes capture undefined. If the opportunity could be zero, the interval remains unresolved. Both cases give null limits.

A fold score stores the evaluation count, sum and squared sum of the **paired normalized** score, signed scale in single-pinball loss units and unnormalized raw total. Multiply the normalized mean by the scale. A negative scale encodes an upper endpoint. The joint scores include the covariance contribution automatically. For example, the normalized net sum of squares is the sum of the two normalized step sums of squares plus twice their product sum. The stored products use a common divisor of 0.020 per factor. Raw products have squared loss units. Side summaries contain unnormalized bounded and raw sums. Action order is N, G, C3, W. Mass is measured in root equivalents. The arrays aggregate over roots and cannot verify individual pairings, recover training decisions or establish how the inputs were generated.

See the [definitions](decision-methods.md#which-uncertainty-statements-hold-together) and [implementation](../experiments/history_choice/moments.py). The standard-library calculator in step 1 evaluates all 18 paired within-rule changes and 15 comparisons against alternative selectors without fitting any models.

## 2. Test the sampler and rules without a model

Use Python 3.12.10 and an isolated CPU environment with the [numerical dependencies](../experiments/history_choice/requirements.txt). The installation step needs local packages or network access. The remaining commands run offline. The last uses a new directory and times a manufactured fit.

~~~sh
python -m pip install -r experiments/history_choice/requirements.txt
python -m experiments.history_choice.diagnostics
python -m experiments.history_choice.challenge -v
python -m experiments.history_choice.example ../toy.json
python -m experiments.history_choice.limits ../toy.json
python -m experiments.history_choice.rescore fixture ../toy-fit
~~~

The [arithmetic example](../experiments/history_choice/example.py) repeats four invented payoff patterns. One rule improves at both steps, one loses at the middle window and a third always chooses native. The example creates a labeled file for the next command. All numbers printed by that command refer only to this illustration. Pass the toy file explicitly. Without an argument the calculator reads the study summaries. The final command times the separate 1,024-root fitting fixture.

The diagnostics test the conditional Gaussian law and display rounding. The challenges exercise the generator, forecast transport and decision path, including training isolation. Artificial tests are independent of the study. They cannot establish accuracy on unseen observations. See the [earlier paired CSV route](redraw.md#checking-the-calculation) for archived historical rescoring from authorized gaps.

## 3. Rescore or benchmark an existing complete run

This CPU route takes a complete set of separately provided outputs, or the result of step 4. It does not need the model. The simulation key is private. No individual forecasts or paired losses are distributed. Use the same numerical environment as in step 2.

* The bank contains `histories.npy` (18,432 × 3 × 2,048 × 3, float32, target then companions), `allocation.npy` (assigned law, evaluation fold and device for each root) and `roots.jsonl` (ordered root bindings).
* The forecast directory must contain the qualification and completion records and 48 pairs of binary and JSON files in the [specified layout](../experiments/history_choice/wire.py). Each binary block has 384 roots, three members, four actions, three channels, 21 model quantiles and 32 positions in little-endian float32. Each rank processes its roots in increasing ordinal order within fold 0 then fold 1. Verify the input and output manifests against the custodian's approved copies first.

~~~sh
python -m experiments.history_choice.rescore rescore ../scored --bank ../bank --outputs ../outputs
python -m experiments.history_choice.rescore fit ../scored --bank ../bank
python -m experiments.history_choice.rescore analyze ../scored --bank ../bank
python -m experiments.history_choice.limits ../scored/moments.json
~~~

The first command checks the order, shapes, hashes and coverage, then creates the score directory and saves all four losses. The optional second command benchmarks the primary rule and five alternatives with one CPU thread from these files. If given a complete compatible score directory **including sealed predictions**, skip fitting. Analysis checks prediction and fold bindings, reuses the saved decisions and produces the grouped inputs and estimates. Start with a new directory for each run. Keep all intermediate files private.

## 4. Explicit opt-in for a new neural run

This route requires your own machines and may be expensive. A new simulation seed gives a **distributional reproduction**. Exact input replay would require the original 32-byte key and generation environment. Do not mix outputs from different draws. The original implementation generated disjoint ranges on CPU, joined them in ordinal order and replayed every row. The serial commands below use the same per-root generator. For an independent draw run the key creation command once, then retain it privately.

~~~sh
python -c "import secrets; open('../draw.key','xb').write(secrets.token_bytes(32))"
python -m experiments.history_choice.generate ../bank --seed-file ../draw.key
python -m experiments.history_choice.generate ../bank --seed-file ../draw.key --replay
python -c "from pathlib import Path; from experiments.history_choice.wire import prepare; prepare(Path('../bank'),Path('../inputs'))"
~~~

The last step packs displayed values losslessly on the 2⁻¹⁶ grid and checks round trips. The standalone model worker needs the packed inputs and layout file. Keep the key and allocation on the CPU host.

On an already provisioned Linux system with two full H100 SXM 80 GB devices, use a separate Python 3.12.10 environment. Obtain the public [Chronos-2 checkpoint](https://huggingface.co/amazon/chronos-2/tree/29ec3766d36d6f73f0696f85560a422f50e8498c) subject to its terms. The fetch below checks both files against [the pinned hashes](../experiments/chronos2_matched/protocol.py). Omit that command if the exact files already exist locally.

~~~sh
python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cu126
python -m pip install -r experiments/chronos2_matched/requirements.txt
python -m pip check
python -c "from pathlib import Path; from experiments.chronos2_matched.protocol import fetch; fetch(Path('../model'))"
~~~

Place `../inputs` next to the checkout. The following **launches inference** on both visible GPUs. Set `CUTOFF_UTC` to an absolute Unix time in seconds within your own authorized window. Use an external job timeout as well. This command checks the deadline between steps and cannot release rented resources.

~~~sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m experiments.history_choice.issue ../model ../inputs ../outputs --cutoff-utc "${CUTOFF_UTC:?set a Unix deadline first}" --run-full
~~~

The [worker](../experiments/history_choice/issue.py) checks loaded state, physical devices, FP32 settings, grouping, forward and inverse normalization, all four edits, singleton agreement, batch independence and throughput before issuing scientific predictions. It tries 16, 8, 4, 2 and 1 in order. Predictions use eager attention, one replica per device and deterministic operations. A different driver, device, batch shape or numerical stack can alter the last bits and near ties. The study protocol also required a separate host acknowledgment after verification of the technical outputs. The standalone command runs locally without that external controller. Never analyze a partial bank. Transfer verified complete output files back to the CPU system, then use step 3.

## 5. What was checked in the study

The original transfer stopped before any scientific prediction. To recover the same bank, the CPU generator reconstructed it from the previously committed study key. Two independent readers compared the ordered histories, common normalization inputs and 48 blocks against the host originals. All matched exactly. The generator exited before model execution. An independent draw in step 4 will have different hashes.

Two interruptions during return left some completed work unavailable. A dated operational amendment allowed deterministic recovery of missing outputs only, before any scientific readout. Each recovery rechecked the complete inputs and repeated qualification on two H100 SXM 80 GB devices. We used the same batch size of 16, checkpoint, numerical libraries, action order and assignment. Host driver patch versions differed. Four technical arrays and the digests of all six timed fixture runs agreed exactly. This is evidence of numerical continuity on those fixtures. The unavailable scientific bytes cannot all be compared.

We retained 46,080 forecasts from the first productive run and 35,328 from the next. The final run supplied 139,776. For one block we retained the first 256 roots and computed only the last 128 on the original batch boundary. The reassembled block matched its original full SHA-256. The host verified the disjoint union before scoring. Each of the 221,184 keys contributes once. Physical attempts exceeded the 13,824 forward calls represented by that union. The precise number is unknown. The qualification calls are separate.

The original study used a private delivery and verification process. The public commands implement the scientific procedure for an uninterrupted run. They do not operate rented resources, retrieve previous outputs or grant access to restricted records. Two CPU implementations checked the same forecast bank. They share numerical libraries, so agreement cannot independently validate the library algorithms.
