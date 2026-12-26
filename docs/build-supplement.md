# Rebuild the Technical Supplement

[Read the PDF](technical-supplement.pdf) · [Editable source](technical-supplement/main.tex) · [Table guide](paper-map.md) · [Offline results](../README.md#run-offline)

From the repository root, with Python 3.10 or later and pdfLaTeX on your path, run

```sh
python docs/build_supplement.py
```

The [script](build_supplement.py) copies the clean source to a temporary directory, runs pdfLaTeX three times with shell escape disabled and writes `build/technical-supplement.pdf`. It reports the SHA-256 and compares the bytes with the 20-page PDF in this checkout. Only the build copy is replaced. Normal numerical reproduction needs neither TeX nor the optional graphics renderer.

The reference build used Python 3.12.10 and MiKTeX 25.12 with pdfTeX 1.40.28. Install the article class and the packages listed in the [source notes](technical-supplement/README.md) in advance. The build fixes `SOURCE_DATE_EPOCH` to 1798156800 and disables the MiKTeX installer. Other distributions or font versions may change the bytes. Check the page count, extracted text, links and rendered pages before treating a different build as equivalent.

## Check the table inputs

All typeset cells are in the local section files. The [vector interval plot](technical-supplement/selector-intervals.tex) uses editable TeX coordinates. Building the PDF does not rerun an experiment or update the numbers. For the underlying calculations, run

```sh
python reproduce.py --all
python reproduce.py --verify
python comparisons.py
python -m experiments.history_choice.limits
python -m experiments.history_choice.report
python -m experiments.history_choice.companion
```

Follow the [evidence guide](evidence.md) for S1–S4, including historical estimates available only as reported. For S5–S9 use the [grouped scores](../experiments/history_choice/moments.json) and [assignment totals](../experiments/history_choice/assignment.csv). The [units and denominators](decision-detail.md) distinguish weighted frequencies from display counts. The [reproduction guide](decision-reproduction.md) identifies checks that require separate paired records. Compare unrounded calculations before applying each table’s display precision.
