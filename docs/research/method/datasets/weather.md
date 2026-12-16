# Weather

**In one sentence:** one year (2020) of a weather station in Jena, Germany, every 10 minutes, a [forecasting](../../knowledge/time-series/tasks/forecasting.md#the-task) benchmark whose target `OT` is the CO2 (carbon dioxide) concentration, and whose [missing values](../../knowledge/time-series/time-series.md#real-series-are-messy) are coded as −9999, which the standard loader reads as real numbers.

| | |
|---|---|
| Task | forecasting; the target is the last column, `OT`, the CO2 concentration in ppm (parts per million) |
| What | a weather station: pressure, temperatures, humidity, wind, rain, sunlight and CO2 |
| Where and when | Jena, Germany; 2020-01-01 00:10 to 2021-01-01 00:00 |
| Size | 52,696 rows × 21 [channels](../../knowledge/time-series/time-series.md#univariate-and-multivariate), every 10 minutes |
| Source | brought into the long-horizon forecasting benchmark by Autoformer ([wu2021autoformer](../../literature/wu2021autoformer.md)); the data come from the weather station of the Max Planck Institute for Biogeochemistry (MPI-BGC), [published by the institute](https://www.bgc-jena.mpg.de/wetter/) |
| License | CC-BY-4.0 (Creative Commons Attribution 4.0), from the institute's [download page](https://www.bgc-jena.mpg.de/wetter/weather_data.html) |
| In the TSLib (Time-Series-Library) copy | `weather/weather.csv`; the same values as the original files, with the target column renamed `OT` ([details](#the-tslib-copy-compared-with-the-original)) |

## What it records

A weather station measures the state of the air around it, over and over, at a fixed step. This one belongs to the MPI-BGC in Jena: the files are the institute's roof-station files for 2020 (`mpi_roof_2020a.csv` and `mpi_roof_2020b.csv`).

Every 10 minutes it writes one row with 21 numbers. Autoformer describes it as "recorded every 10 minutes for 2020 whole year, which contains 21 meteorological indicators, such as air temperature, humidity, etc." (wu2021autoformer, p. 7). The only source Autoformer gives is the institute's URL (footnote 3, p. 7).

The channels fall into a few families:

- **pressure and density** of the air;
- **temperatures:** the air temperature, the potential temperature (the temperature the air would have at a reference pressure), the dew point (the temperature at which the air's water vapor would condense), and the temperature of the logger, the device that records the data;
- **humidity:** several ways of saying how much water the air holds, and how far it is from saturation;
- **wind:** speed, its maximum, and direction;
- **rain:** how much fell, and for how many seconds of the interval it rained;
- **sunlight:** the incoming radiation, total and in the band plants use;
- **CO2:** the concentration of carbon dioxide, the channel benchmarks forecast.

| Column | Meaning (from the column names of the original files) |
|---|---|
| `p (mbar)` | air pressure |
| `T (degC)`, `Tpot (K)`, `Tdew (degC)` | air temperature, potential temperature, dew point |
| `rh (%)` | relative humidity |
| `VPmax`, `VPact`, `VPdef (mbar)` | saturation, actual and deficit vapor pressure |
| `sh (g/kg)`, `H2OC (mmol/mol)` | specific humidity, water vapor concentration |
| `rho (g/m**3)` | air density |
| `wv`, `max. wv (m/s)`, `wd (deg)` | wind speed, its maximum, wind direction |
| `rain (mm)`, `raining (s)` | rain amount, seconds of rain in the interval |
| `SWDR (W/m²)` | shortwave downward radiation |
| `PAR`, `max. PAR (µmol/m²/s)` | photosynthetically active radiation, its maximum |
| `Tlog (degC)` | logger temperature |
| `OT` | **CO2 (ppm)**, renamed: **the target** |

## What the data look like

How to read the figures: [how we measured](how-we-measured.md#the-figures).

![CO2 concentration over 2020, every 10 minutes with its daily mean, and TSLib's split: training until mid-September, test from late October](assets/weather-target.png)

**The target, CO2:**

- A steady level around 420 to 440 ppm, with frequent short peaks, larger in the warm months.
- TSLib's [training part](../../knowledge/time-series/data-preparation/splitting.md#the-rule-not-to-break) ends on 2020-09-13, and its test part starts on 2020-10-19: the test part is autumn and winter, which training saw only in January to March.
- The test part holds the highest daily means of the year ([finding 3](#what-we-found)).
- The −9999 codes are removed in this figure.

![The 20 input channels over 2020, every 10 minutes with their daily means and TSLib's split: temperatures and humidity measures rise in summer, air density falls, radiation grows with the days, rain comes in rare bursts](assets/weather-features.png)

**The features, the 20 input channels:** the [seasons](../../knowledge/time-series/structure/patterns.md#seasonality) drive most of them.

- Temperatures, vapor pressures and humidity measures peak in summer; air density does the opposite.
- Radiation follows the length of the day.
- Rain is rare bursts on a flat zero; wind direction jumps across its whole range.
- The near-copies (specific humidity, water vapor concentration, actual vapor pressure) draw the same line.

## What we found

How each measure is defined: [how we measured](how-we-measured.md#the-measurements). The full tables are in [Measurements](#measurements).

1. **Missing values are coded as −9999, the target included, and TSLib's loader reads them as real values.**
   - 81 cells in 80 rows: `OT` (CO2) 50, `max. PAR` 30, `wv` 1. There are no empty cells, so nothing is read as NaN (not a number).
   - A −9999 in the target is about 558 standard deviations below the CO2 mean.
   - TSLib's loader doesn't handle the code (`Dataset_Custom`, lines 223–300 at commit `4e938a17`), so it ends up in the scaled data.
   - **Why it matters:** a value that extreme dominates a [squared-error loss](../../knowledge/evaluation/regression-errors.md#mae-or-rmse) and the [error metrics](../../knowledge/evaluation/regression-errors.md#errors-and-their-averages) wherever it falls, and a code inside the training part also [shifts the mean and standard deviation the scaler learns](../../knowledge/data-preparation/normalization.md#what-they-do-to-the-data). The codes must be replaced before anything else ([For the protocol](#for-the-protocol)).

2. **The year is one full cycle of seasons: the clearest real [drift](../../knowledge/time-series/drift/drift-in-time-series.md#the-idea) among the forecasting datasets, but each season appears only once.**
   - Across the five blocks of about 73 days, air temperature shifts by −0.80, −0.19, +0.97, +0.68 and −0.66 standard deviations, relative humidity by +0.17, −0.62, −0.41, +0.14, +0.72.
   - The winter blocks are narrow (spread ratio 0.52 and 0.65): less variation inside a winter block than over the year.
   - CO2 rises in late autumn and winter (block 5, +0.51 standard deviations).
   - **Why it matters:** consecutive periods differ in level and spread for known reasons, so seasons make natural tasks for [continual learning](../../knowledge/time-series/learning/continual-learning-in-time-series.md#three-ways-a-series-becomes-a-continual-problem). But with one year only, seasonal drift can be seen and not repeated: no season comes back, so recurring drift ([kinds of drift](../../knowledge/drift/kinds-of-drift.md)) can't be tested on this copy.

3. **TSLib's test part is autumn and winter, shifted from its training part, and holds the year's highest CO2.**
   - The test part (from 2020-10-19, the same day block 5 starts) has 22 of the 30 highest daily CO2 means of the year, the top 6 included (up to 477.6 ppm on 2020-11-09).
   - Against the training part, the typical channel's mean moves 0.50 training standard deviations. Relative humidity moves the most, +1.00 (autumn and winter are wetter), the temperatures about −0.8 (Tlog −0.85, T −0.79, Tpot −0.76).
   - Almost nothing leaves the training range, which already holds January to March: only air pressure falls below its training minimum, for 2.3% of the test part (and Tlog for 0.04%).
   - **Why it matters:** the benchmark's test score measures forecasting under a [season shift](../../knowledge/drift/distribution-shift.md#the-idea), not on data like the training part. The shift is mostly in level, within values training has seen, except for the target, whose test part holds the year's highest daily means.

4. **Two naming traps: `OT` is CO2, and another dataset is also called "Weather".**
   - The last column, `CO2 (ppm)` in the original, is called `OT` in the copy, so papers saying "Weather, target OT" predict CO2. **Our reading:** "OT" comes from ETT (Electricity Transformer Temperature), where it means oil temperature.
   - Informer used a different dataset under the same name: U.S. local climatological data for "nearly 1,600 U.S. locations", 2010 to 2013, hourly ([zhou2021informer](../../literature/zhou2021informer.md), p. 5).
   - **Why it matters:** results on one "Weather" can't be compared with results on the other, so every cited number must be checked for which one it used.

5. **The channels are of very different kinds: smooth, bursty and circular.**
   - Smooth ones (pressure, temperature), bursty ones that are zero most of the time (rain, radiation), and a circular one (wind direction, where 0 and 360 are the same).
   - Their flat runs (stretches with exactly the same value) are weather, not stuck sensors: rain stays at 0 for up to 2,387 steps (about 16.6 days), which is just dry weather; radiation is 0 every night (up to 96 steps). The median longest flat run over channels is 7 steps.
   - **Why it matters:** one scaling and one model treat all of them alike. A bursty channel's standard deviation is set by its rare peaks, and a circular channel read as a plain number puts 359 degrees far from 1 degree.

6. **Several channels are near-copies of others.**
   - Correlation over the year: specific humidity and water vapor concentration 1.000, specific humidity and actual vapor pressure 0.9998, temperature and potential temperature 0.995.
   - **Our reading:** they are computed from each other, so the 21 channels carry fewer independent signals.
   - **Why it matters:** the input is less rich than 21 channels suggest.

7. **The target has a clear daily cycle, weaker than in ETT or Traffic.**
   - CO2 [autocorrelation](../../knowledge/time-series/structure/autocorrelation.md#what-the-acf-shows): 0.711 at 1 day (lag 144), 0.506 at 1 week (lag 1,008); highest peaks at 1, 2 and 3 days.
   - Autoformer also found a daily period in Weather (wu2021autoformer, Figure 6, p. 10).
   - **Why it matters:** an [input of 96 steps](../../knowledge/time-series/data-preparation/windows.md#window-size-w) (16 hours) covers less than one daily cycle.

8. **One duplicate timestamp and one 100-minute gap.**
   - 2020-05-12 06:00 appears twice; 2020-05-29 09:30 to 11:10 is missing (1 h 40 min, 9 rows).
   - Like the −9999 codes, both are in the original files: they are the station's quirks, not the copy's.
   - **Why it matters:** a window that crosses them doesn't span the time its row count suggests; the duplicate row should be dropped.

## How others use it

**Autoformer** (wu2021autoformer, p. 7):

- chronological 7:1:2 split (70% train, 10% validation, 20% test);
- input 96 steps; [horizons](../../knowledge/time-series/evaluation/forecast-evaluation.md#look-back-and-horizons) 96, 192, 336, 720;
- metrics: MSE (mean squared error) and MAE (mean absolute error).

**TSLib** (commit `4e938a17`): the same 70/10/20 split, with the [scaler fitted on the training part](../../knowledge/data-preparation/normalization.md#learn-the-scaling-on-the-training-data-only) ([the library's doc](../time-series-library.md#how-it-splits-and-scales-the-data)):

| Part | Rows | Dates |
|---|---|---|
| Train | 36,887 | until 2020-09-13 |
| Validation | 5,270 | between the two |
| Test | 10,539 | 2020-10-19 to the end of the year |

## For the protocol

**Chosen so far:** the −9999 codes are replaced by interpolation and the duplicate row dropped before anything else ([before dividing](../protocol/segment-sizes.md#before-dividing)). Wind direction is kept as is, as the benchmark does, so results stay comparable with published numbers.

- **The −9999 codes and the duplicate row** ([findings 1 and 8](#what-we-found)): replace the codes (for example, [interpolate](../../knowledge/time-series/tasks/imputation.md#the-task)) and drop the duplicate row before anything else, and say so. **Recommended**, since the benchmark's loader keeps both.
- **Wind direction** is circular ([finding 5](#what-we-found)). Options:
  - leave it as is, as the benchmark does: comparable with published numbers;
  - encode it as sine and cosine: 0 and 360 degrees become the same point.
- **The season structure** is the clearest real drift among the forecasting datasets ([finding 2](#what-we-found)): consecutive periods differ in level and spread for known reasons. It is a natural source of tasks, within one cycle.
- **More years, if one is not enough:** the institute publishes the station's data from November 2003 on (the download page), so more years of the same channels exist, and seasons would recur. Using them means leaving the benchmark copy.

## Reference

### The TSLib copy compared with the original

- **Same values:** on all 52,695 distinct timestamps, every one of the 21 channels equals the original files exactly.
- **One rename:** the last column, `CO2 (ppm)` in the original, is called `OT` in the copy ([finding 4](#what-we-found)).
- **Encoding:** the copy's encoding garbles `²` and `µ` in three column names.
- **The quirks are the station's, not the copy's:** the −9999 codes, the duplicate timestamp and the gap ([findings 1 and 8](#what-we-found)) are all in the original files.

### Measurements

Computed as described in the [how we measured](how-we-measured.md#the-measurements).

#### Structure and quality

| Measure | Value |
|---|---|
| Span | 2020-01-01 00:10 to 2021-01-01 00:00, every 10 minutes |
| Rows | 52,696 |
| Duplicate timestamps | 1 (2020-05-12 06:00) |
| Gaps | 1, 2020-05-29 09:30 to 11:10 (1 h 40 min, 9 rows missing) |
| Empty cells | none |
| −9999 codes | 81 cells in 80 rows: `OT` 50, `max. PAR` 30, `wv` 1 |
| Longest flat run | rain 2,387 steps; radiation 96 steps; median over channels 7 steps |

#### Channels

| Channel | mean | std | min | max |
|---|---|---|---|---|
| p (mbar) | 990.0 | 9.21 | 955.6 | 1020 |
| T (degC) | 10.82 | 7.47 | −6.44 | 34.8 |
| Tpot (K) | 284.8 | 7.62 | 266.2 | 309.1 |
| Tdew (degC) | 5.41 | 5.96 | −13.81 | 20.5 |
| rh (%) | 72.49 | 19.23 | 21.16 | 100 |
| VPmax (mbar) | 14.49 | 7.63 | 3.77 | 55.67 |
| VPact (mbar) | 9.68 | 4.02 | 2.09 | 24.16 |
| VPdef (mbar) | 4.81 | 5.54 | 0 | 42.1 |
| sh (g/kg) | 6.11 | 2.56 | 1.3 | 15.4 |
| H2OC (mmol/mol) | 9.78 | 4.08 | 2.09 | 24.53 |
| rho (g/m³) | 1211 | 36.43 | 1107 | 1319 |
| wv (m/s) | 2.19 | 1.60 | 0.08 | 13.77 |
| max. wv (m/s) | 3.63 | 2.46 | 0 | 22.9 |
| wd (deg) | 176.9 | 81.19 | 0 | 360 |
| rain (mm) | 0.012 | 0.123 | 0 | 11.2 |
| raining (s) | 25.91 | 111.5 | 0 | 600 |
| SWDR (W/m²) | 131.3 | 215.7 | 0 | 1115 |
| PAR (µmol/m²/s) | 259.9 | 422.8 | 0 | 2132 |
| max. PAR (µmol/m²/s) | 314.5 | 514.3 | 0 | 2499 |
| Tlog (degC) | 21.52 | 7.79 | 6.9 | 49.09 |
| OT = CO2 (ppm) | 427.7 | 18.70 | 305.5 | 524.2 |

std: standard deviation. The −9999 codes are excluded from these numbers.

#### Seasonality

The CO2 autocorrelation, with the daily period Autoformer also found: [finding 7](#what-we-found).

#### Drift across time (5 blocks of about 73 days)

| Block | Dates | Median shift | Max shift | Median spread ratio | `OT` shift |
|---|---|---|---|---|---|
| 1 | Jan 1 – Mar 14 | 0.45 | 0.80 | 0.52 | −0.07 |
| 2 | Mar 14 – May 26 | 0.27 | 0.66 | 0.82 | −0.01 |
| 3 | May 26 – Aug 7 | 0.49 | 0.97 | 0.86 | −0.34 |
| 4 | Aug 7 – Oct 19 | 0.20 | 0.91 | 0.91 | −0.09 |
| 5 | Oct 19 – Jan 1 | 0.42 | 0.72 | 0.65 | +0.51 |

What the blocks show, and TSLib's test part against its training part: [findings 2 and 3](#what-we-found).

## Sources

- [wu2021autoformer](../../literature/wu2021autoformer.md): the description, the split, the daily period.
- [zhou2021informer](../../literature/zhou2021informer.md): the other "Weather" dataset.
- [thuml2026time](../../literature/thuml2026time.md): the TSLib code, for its split and scaling.
- [MPI-BGC weather station](https://www.bgc-jena.mpg.de/wetter/) and its [download page](https://www.bgc-jena.mpg.de/wetter/weather_data.html): the license, and the original files `mpi_roof_2020a.zip` and `mpi_roof_2020b.zip`, compared above (read 2026-12-04).
- TSLib copy on [Hugging Face](https://huggingface.co/datasets/thuml/Time-Series-Library/tree/2b66e59ee19dac8f6f19fb5d4997f289fdfea357), revision `2b66e59e`.
