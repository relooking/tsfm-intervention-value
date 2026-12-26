# Attribution and citation

For attribution to the research, use the title and author order below.

> Lilian Xu and Bertrand Hassani. *From Predictive Information to Intervention Value in Time Series Foundation Models*.

[Project repository](https://github.com/relooking/tsfm-intervention-value)

The archived manuscript underlying these aggregate checks was titled *When Amplifying a Useful Signal Hurts the Forecast*.

No publication venue, persistent identifier or release date has been assigned here. See [licensing and exceptions](LICENSING.md) and [source credits](THIRD_PARTY.md).

## Material represented

The input tables are curated numerical summaries from the paper's aggregate companion. The analysis code, artificial fixtures and generated plot are independent implementations. The seven research diagrams use [IBM Plex Sans](docs/figures/fonts/OFL.txt). The [additional selector plot](docs/figures/selector-intervals.tex) uses the paper’s text font and native LaTeX rules. Earlier artwork uses Inter under [OFL-1.1](docs/figures/Inter-OFL.txt). Model code, checkpoints and individual forecasts are excluded.

- **Deutscher Wetterdienst, Climate Data Center.** Recent [hourly soil temperatures](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/soil_temperature/) and [ten-minute solar observations](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/solar/), retrieved 20 December 2026. The supplied record identifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Processing included station selection, filtering, temporal alignment, unit conversion, sampling, forecast fitting, scaling and aggregation. Only aggregate derivatives appear here.
- **NOAA National Centers for Environmental Information.** US Climate Reference Network, [Hourly02 product](https://www.ncei.noaa.gov/pub/data/uscrn/products/hourly02/README.txt), archive vintage 11 December 2026. US results are filtered, aligned and aggregated summaries. No observation arrays are supplied.
- The historical experiments refer to Amazon Chronos-2, Mistral AI Timestral-209M, Google Research TimesFM 3.0 and Datadog Toto 2.0-313M. The [study guide](docs/studies.md) identifies the recorded revisions. All model names describe historical comparisons.

The article discusses consistent quantile scores, conditional information and decision regret. For the two-action correction see M. B. Giles and T. Goda, [Decision-making under uncertainty](https://doi.org/10.1007/s11222-018-9835-1). The companion implements the bounded calculation described in the article. Its evidence inventory does not substitute for the article's bibliography.

The authors retain responsibility for scientific interpretation, credit and distribution decisions.
