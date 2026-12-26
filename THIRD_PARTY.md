# Source acknowledgments and separate rights

## Meteorological data

**Deutscher Wetterdienst (DWD), Climate Data Center.** [Hourly soil temperature](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/soil_temperature/) and [ten-minute solar observations](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/solar/) from the historical analysis. The [CDC terms](https://opendata.dwd.de/climate_environment/CDC/Terms_of_use.pdf) specify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Modifications include site and period selection, screening, unit conversion, timestamp alignment, limited interpolation, aggregation, sampling, normalization, forecast fitting and evaluation. See [the source record](ATTRIBUTION.md) for vintage details.

**NOAA National Centers for Environmental Information (NCEI), U.S. Climate Reference Network (USCRN).** [Hourly02 documentation](https://www.ncei.noaa.gov/pub/data/uscrn/products/hourly02/README.txt) and [products and citation guidance](https://www.ncei.noaa.gov/access/crn/products.html). Study processing includes filtering, station and issue selection, time alignment, shifted companion comparisons, scoring and aggregation. Preserve source-specific notices and exceptions. No endorsement by NOAA, DWD or the model providers is implied.

* Diamond et al. (2013). U.S. Climate Reference Network after one decade of operations. Bulletin of the American Meteorological Society, 94, 489–498. [DOI](https://doi.org/10.1175/BAMS-D-12-00170.1).
* Bell et al. (2013). U.S. Climate Reference Network soil moisture and temperature observations. Journal of Hydrometeorology, 14, 977–988. [DOI](https://doi.org/10.1175/JHM-D-12-0146.1).

## Forecasting systems

The [study guide](docs/studies.md) describes the historical checkpoint comparisons. The links below identify upstream sources. Current upstream pages can change. They do not replace the terms in effect for the versions and methods of access used.

* [Amazon Chronos-2](https://huggingface.co/amazon/chronos-2)
* [Datadog Toto-2.0-313m](https://huggingface.co/Datadog/Toto-2.0-313m)
* [Mistral AI Timestral-209M model terms](https://huggingface.co/mistralai/Timestral-209M/blob/main/LICENSE)
* [Google TimesFM 3.0 PyTorch model terms](https://huggingface.co/google/timesfm-3.0-pytorch/blob/main/LICENSE)

Model names identify experimental systems. The software license here grants no rights in provider models, weights, implementations or restricted outputs. Google’s published TimesFM terms address commercial and production use of outputs and data. The published Timestral terms also specify an eligibility condition based on preceding-month consolidated revenue. The mixed native, gate, checkpoint and pooled selector tables are withheld. Consult the terms for the actual versions and access route before reuse. No right to repurpose restricted material follows from inclusion of a scientific comparison.

## Typography

IBM Plex Sans Regular and Bold, Copyright © 2017 IBM Corp. The seven research diagrams use these [included font files and notice](docs/figures/fonts/OFL.txt). The additional [LaTeX interval plot](docs/figures/selector-intervals.tex) uses the surrounding document font.

Inter, Copyright 2020 The Inter Project Authors, [upstream](https://github.com/rsms/inter). The font software retains the [SIL Open Font License 1.1](docs/figures/Inter-OFL.txt). The license of the font software does not determine the license of the research or figure design.
