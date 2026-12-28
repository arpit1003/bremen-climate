# Bremen climate

How has Bremen's climate changed since 1950? An analysis of daily measurements from the German Weather Service (DWD) with SQL, trend estimates and hypothesis tests.

![Yearly temperature, hot days and frost days in Bremen](results.png)

## Findings

| Indicator (yearly) | 1961–1990 | 1996–2025 | p-value | Trend per decade since 1950 (95% interval) |
|---|---:|---:|---:|---:|
| Mean temperature (°C) | 9.0 | 10.1 | < 0.001 | +0.26 (0.18 to 0.35) |
| Summer days (25 °C or more) | 23.4 | 33.8 | 0.006 | +2.5 (1.4 to 3.5) |
| Hot days (30 °C or more) | 3.5 | 6.7 | 0.006 | +0.9 (0.4 to 1.3) |
| Frost days (below 0 °C) | 73.0 | 62.5 | 0.10 | -2.9 (-5.1 to -0.6) |
| Rain (mm) | 694 | 667 | 0.10 | -13 (-23 to -2) |

- **Bremen has become warmer.** The later period is 1.1 °C warmer, and hot days have almost doubled.
- **Recent years dominate.** The eight warmest years since 1950 all fall between 2014 and 2025. 2024 was the warmest, at 11.4 °C.
- **Frost and rain are less certain.** Their trends since 1950 point downwards, but the difference between the two periods is not statistically significant after correction.

## Method

- **SQL:** the data is loaded into SQLite. [queries.sql](queries.sql) uses aggregation, common table expressions and window functions, including a search for the longest runs of hot days.
- **Period comparison:** two-sided Mann-Whitney U tests, with Holm correction because five indicators are tested.
- **Trends:** least-squares slopes. The intervals come from a bootstrap that resamples the residuals in blocks of five years, which allows for similarity between neighbouring years.

## Assumptions and limitations

- The Mann-Whitney test treats years as independent. Mean temperature is mildly related from year to year (correlation of the trend residuals 0.28), so its p-value is somewhat too small.
- The trends are straight lines, although warming was not constant over the period. The trend intervals are not corrected for testing five indicators.
- The station moved several times before settling at the airport in 1949. Trends therefore start in 1950, and earlier years are shown only as background.
- There were also small moves within the airport, and the data is not corrected for them or for changes in instruments and surroundings.
- This is one station. The analysis measures change and does not investigate its causes.
- Years with fewer than 360 days of data are left out.

## Run it

```bash
pip install -r requirements.txt
python run.py      # results and figure, using the included data
python -m pytest
python data.py     # optional: download the data again
```

Tested with Python 3.14 and pandas 3.1.

## Data and license

Data: [Deutscher Wetterdienst](https://opendata.dwd.de/climate_environment/CDC/), station 691 (Bremen), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Four variables were selected and renamed.

Code: [Apache 2.0](LICENSE)
