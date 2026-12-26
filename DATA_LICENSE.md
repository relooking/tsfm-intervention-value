# Research data and results

Use the [file inventory](data/REUSE.csv) for the version you obtained. Its paths are relative to the repository root. Read each record with [source attribution](ATTRIBUTION.md) and [third-party terms](THIRD_PARTY.md). The [licensing guide](LICENSING.md) explains the distinction between private review and an approved public version.

**CC-BY-4.0** applies to the project's original contributions to expressly listed tables, including protected selection, organization and database rights, if any, that the licensors can grant. See [the full text](LICENSES/CC-BY-4.0.txt) and [the license summary](https://creativecommons.org/licenses/by/4.0/). The grant does not assert exclusive rights in bare facts, public-domain material or someone else's inputs.

**SEPARATE** identifies an item with separate terms or exceptions described in its source note. No blanket CC license is offered for that item. An omitted or withheld file carries no grant from this project. Rights in rerun outputs depend on the material they contain.

## Synthetic analyses

A paired contrast is a difference of scores. Only a table explicitly listed for a study is included. Check the README for exact replay, reseeded checks and calculations that use aggregate summaries. The availability of a resampling method does not imply access to all historical inputs. No grant extends to the original model, individual predictions, per-arm losses, histories, activation tensors, labels, or private sample links.

The [three-way summary](docs/threeway.json) contains aggregate statistics for review only. The same applies to the [historical redraw totals](experiments/history_choice/planning.json), [matched endpoints](experiments/history_choice/matched_limits.json) and [decision summaries](experiments/history_choice/moments.json) with their [assignment counts](experiments/history_choice/assignment.csv). No license grant applies to these additional tables.

## Weather analyses

Reported quantities are evaluation summaries such as joint risk means, covariance estimates, score differences and sensitivity comparisons. The inventory covers original contributions to those summaries. The German source has its own CC BY 4.0 terms. NOAA and any identified third parties retain their original status. When reusing those results, retain relevant provenance and describe processing. No ownership claim is made over the source observations.

## Suggested credit

Lilian Xu and Bertrand Hassani, *From Predictive Information to Intervention Value in Time Series Foundation Models*, [reproduction project](https://github.com/relooking/tsfm-intervention-value), with the file name, commit used, license and modifications. Credit the relevant data providers separately.
