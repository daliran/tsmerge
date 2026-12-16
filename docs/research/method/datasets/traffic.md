# Traffic

**In one sentence:** two years of hourly road occupancy from 862 freeway sensors in the San Francisco Bay Area, a wide [forecasting](../../knowledge/time-series/tasks/forecasting.md#the-task) benchmark that barely [drifts](../../knowledge/time-series/drift/drift-in-time-series.md#the-idea), whose TSLib (Time-Series-Library) copy carries invented dates with every weekday shifted by one.

| | |
|---|---|
| Task | forecasting; the target is `OT`, which is simply the last sensor |
| What | road occupancy rates (between 0 and 1) on San Francisco Bay Area freeways |
| Where and when | San Francisco Bay Area; 2015–2016 per the source paper |
| Size | 17,544 rows × 862 [channels](../../knowledge/time-series/time-series.md#univariate-and-multivariate), hourly |
| Source | the California Department of Transportation (Caltrans), through its PeMS (Performance Measurement System) site; released as a benchmark by LSTNet (Long- and Short-term Time-series network) ([lai2018modeling](../../literature/lai2018modeling.md)) in the [multivariate-time-series-data](https://github.com/laiguokun/multivariate-time-series-data) repository |
| License | none stated, neither in the paper nor in the release repository (which has no license file); Caltrans' own terms for PeMS data were not checked |
| In the TSLib copy | `traffic/traffic.csv`; the same values as the release, plus invented timestamps ([details](#the-tslib-copy-compared-with-the-original)) |

## What it records

Each sensor measures **occupancy** (**our reading** of the term, not stated in the sources: roughly, the share of time a vehicle is over the sensor). The source describes the data as "the road occupancy rates (between 0 and 1) measured by different sensors on San Francisco Bay area freeways" (lai2018modeling, p. 5).

- **0** means an empty road; values grow as traffic gets denser.
- Each value is one hour of one sensor.

The period, in the source's words: "A collection of 48 months (2015-2016) hourly data from the California Department of Transportation" (lai2018modeling, p. 5).

- 17,544 time steps, 862 variables, hourly (lai2018modeling, Table 1, p. 6).
- 17,544 hours are exactly 731 days, the two years 2015 and 2016, so "48 months" looks like a typo (lai2018modeling, Our reading).

Traffic follows people's routines, so the source points to [two cycles](../../knowledge/time-series/structure/patterns.md#seasonality) (lai2018modeling, p. 1, p. 6):

- **daily:** morning and evening peaks;
- **weekly:** workdays and weekends.

The channels are anonymous:

| Channel | What it is |
|---|---|
| `0` to `860` | one occupancy sensor each |
| `OT` | the last sensor, renamed; the benchmark's target |

Nothing says where each sensor is: location, direction and lane are unknown.

## What the data look like

How to read the figures: [how we measured](how-we-measured.md#the-figures). The dates on the axes are the copy's, which are invented and shift weekdays by one ([finding 2](#what-we-found)).

![The target sensor's occupancy over the two years, hourly with its daily mean, and TSLib's split; a regular daily pattern with a slow rise](assets/traffic-target.png)

- **Target, the last sensor:** the same daily and weekly pattern from start to end.
- Watch the daily mean at the right: it rises slowly in the last months, so the [test part](../../knowledge/time-series/data-preparation/splitting.md#the-rule-not-to-break) sits higher than training ([finding 4](#what-we-found)).

![Eight of the 861 input sensors over the two years, hourly with their daily means and TSLib's split: most repeat the same daily and weekly pattern throughout, sensor 840 is nearly flat until December 2017 and then shows large daily peaks](assets/traffic-features.png)

- **Features, 8 of the 861 input sensors** (0, 120, 240 … 840, a fixed rule: one in 120).
- Most repeat the same daily and weekly pattern from start to end.
- **Sensor 840 changes behavior:** it never goes above 0.17 until December 2017, then shows daily peaks above 0.3 from 2017-12-22, through the validation and test parts ([finding 4](#what-we-found)).

## What we found

How each measure is defined: [how we measured](how-we-measured.md#the-measurements). The full numbers are under [Measurements](#measurements).

1. **Traffic is almost [stationary](../../knowledge/time-series/structure/stationarity.md#the-idea): consecutive periods differ very little.**
   - Cut into 5 blocks of about 146 days, the typical sensor's block mean stays within 0.1 standard deviations of its two-year mean (median shift 0.05 to 0.08), and its spread barely changes (median spread ratio 0.95 to 1.04).
   - TSLib's test part against its training part: the typical sensor's mean moves 0.09 training standard deviations, and only 6 of the 862 move by more than 1.
   - **Our reading:** across consecutive periods, Traffic changes little; it is the opposite case to Weather or Exchange rate.
   - **Why it matters:** if Traffic's [periods become tasks](../../knowledge/time-series/learning/continual-learning-in-time-series.md#three-ways-a-series-becomes-a-continual-problem), there is little to [forget](../../knowledge/learning/continual-learning/forgetting.md#the-idea) between them. That makes it a control: it shows what a method does when the data hardly drift, next to datasets that do.

2. **The copy's calendar is invented, and its weekdays are shifted by one day.**
   - The release has no dates. The copy adds hourly dates from 2016-07-01 02:00 to 2018-07-02 01:00, which don't match the stated 2015–2016.
   - Mean occupancy by the copy's weekday, Monday to Sunday: 0.041, 0.058, 0.063, 0.064, 0.064, 0.062, 0.047. The two quiet days fall on the copy's Sundays and Mondays.
   - If the data starts on 2015-01-01 (a Thursday), as LSTNet's period suggests, the quiet days fall on Saturdays and Sundays.
   - **Our reading:** the copy's calendar is wrong by a day. The true hour of day can't be checked the same way.
   - **Why it matters:** TSLib turns the dates into [month, day, weekday and hour features](../../knowledge/time-series/structure/patterns.md#seasonality) (`data_loader.py`, lines 74–78 at commit `4e938a17`), so models that use those features get a mislabeled weekday. Every date in the figures and in this doc is the copy's.

3. **The weekly cycle is very strong, and the sensors share it.**
   - Target (`OT`) [autocorrelation](../../knowledge/time-series/structure/autocorrelation.md#what-the-acf-shows): 0.918 at 1 day (lag 24), **0.948 at 1 week** (lag 168); highest peaks at 168, 24 and 144 hours.
   - The median correlation between pairs of the first 50 sensors is 0.57: sensors move together, driven by the same daily rhythm.
   - **Why it matters:** the weekly cycle is the strongest of all the forecasting datasets, so a model that sees a [full week of input](../../knowledge/time-series/data-preparation/windows.md#window-size-w) has an easy reference.

4. **A few sensors, and the target, do drift.**
   - **Sensor 840** in TSLib's test part: 4.45 training standard deviations above its training mean, with 17% of its test values above its training maximum (the jump from 2017-12-22 seen in the [features figure](#what-the-data-look-like)).
   - **Across the 5 blocks:** the largest shift of any sensor in a block is between 0.64 and 0.90 standard deviations.
   - **The target drifts slowly upward:** block shifts go from −0.18 to +0.28, and TSLib's test part is 0.43 training standard deviations higher on average.
   - **Why it matters:** the [scaler is fitted on the training part only](../../knowledge/data-preparation/normalization.md#learn-the-scaling-on-the-training-data-only) ([the library's doc](../time-series-library.md#how-it-splits-and-scales-the-data)). For a sensor like 840, the test part [lies partly outside anything seen in training](../../knowledge/drift/distribution-shift.md#the-idea); the target is evaluated at a level higher than the one it was mostly trained on.

5. **Some sensors get stuck for weeks.**
   - Sensor 181 stays at one value for 1,319 hours (about 55 days), sensor 743 for 589 hours; the median longest flat run over sensors is 21 hours.
   - 12 rows are identical to the previous row.
   - **Our reading:** a stuck or offline sensor reported as a constant.
   - **Why it matters:** the data have no [missing values](../../knowledge/time-series/time-series.md#real-series-are-messy), so these stretches are not marked: a model trains on them as if they were real traffic, and errors measured on them say little about forecasting.

6. **It is the heaviest forecasting dataset per step.**
   - 862 channels, against 7 to 21 in the other forecasting datasets ([index](README.md#index)).
   - **Why it matters:** a [channel-mixing](../../knowledge/time-series/models/tokens-and-patching.md#channel-independence) model's input grows with the channels, so memory and time per step grow too.

7. **Little is known about the sensors.**
   - No metadata: location, direction and lane are unknown.
   - The target name is arbitrary: `OT` is just the last sensor, renamed.
   - **Why it matters:** the target is one sensor among 862 chosen by position, not by meaning, and the sensors can't be grouped by place.

## How others use it

| Who | Split (chronological) | Input | Horizons | Metrics | Source |
|---|---|---|---|---|---|
| LSTNet | 60/20/20 | – | 3, 6, 12, 24 hours, one step ahead | RSE (root relative squared error), CORR (empirical correlation coefficient) | lai2018modeling, pp. 5–6 |
| Autoformer | 7:1:2 | 96 | 96, 192, 336, 720 | [MSE (mean squared error), MAE (mean absolute error)](../../knowledge/evaluation/regression-errors.md#errors-and-their-averages) | [wu2021autoformer](../../literature/wu2021autoformer.md), p. 7 |

**TSLib** (commit `4e938a17`): 70/10/20, scaler fitted on train ([the library's doc](../time-series-library.md#how-it-splits-and-scales-the-data)).

| Part | Rows |
|---|---|
| Train | 12,280 |
| Validation | 1,756 |
| Test | 3,508 |

## For the protocol

**Chosen so far:** no calendar features, since the copy's dates are invented; otherwise it is divided like the other forecasting datasets ([segment sizes](../protocol/segment-sizes.md#forecasting)).

- **Calendar features:** don't use the copy's dates ([finding 2](#what-we-found)). Two options:
  - drop calendar features;
  - rebuild the dates from 2015-01-01 00:00, saying the start hour is an assumption.
- **A low-drift control:** Traffic is the forecasting dataset where consecutive periods differ least ([finding 1](#what-we-found)); it can show what a method does when there is little to forget.
- **Cost:** 862 channels; check the memory of models that mix channels before running them ([finding 6](#what-we-found)).

## Reference

### The TSLib copy compared with the original

- **Same values:** all 862 columns equal the LSTNet release (`traffic.txt.gz`), in the same order.
- **Added timestamps:** invented, with weekdays shifted by one day ([finding 2](#what-we-found)).
- **The target name is arbitrary:** `OT` is just the last sensor, renamed.

### Measurements

How each measure is defined: [how we measured](how-we-measured.md#the-measurements).

#### Structure and quality

- **Rows:** 17,544, hourly, no gaps, no duplicate timestamps (in the copy's dates).
- **Missing values:** none.
- **Range:** 0 to 0.724 over all sensors; the mean of the sensor means is 0.057.
- **Rows identical to the previous row:** 12.
- **Flat runs:** sensor 181 1,319 hours, sensor 743 589 hours; median longest flat run over sensors 21 hours ([finding 5](#what-we-found)).

#### Channels

- **Count:** 862.
- **Standard deviation per sensor:** from 0.011 to 0.157.
- **Median correlation between pairs of the first 50 sensors:** 0.57.

#### Seasonality

- **Target (`OT`) autocorrelation:** 0.918 at lag 24 (1 day), 0.948 at lag 168 (1 week); highest peaks at 168, 24 and 144 hours.

#### Drift across time (5 blocks of about 146 days)

| Block | Median shift | Max shift | Median spread ratio | `OT` shift |
|---|---|---|---|---|
| 1 | 0.08 | 0.85 | 0.95 | −0.18 |
| 2 | 0.05 | 0.64 | 0.98 | −0.15 |
| 3 | 0.05 | 0.68 | 0.99 | −0.10 |
| 4 | 0.06 | 0.90 | 0.99 | +0.14 |
| 5 | 0.06 | 0.75 | 1.04 | +0.28 |

- **TSLib's test part against its training part:** typical sensor 0.09 training standard deviations; 6 of 862 above 1; sensor 840 4.45, with 17% of its test values above its training maximum; target 0.43.

#### Labels

None: Traffic is a forecasting dataset.

## Sources

- [lai2018modeling](../../literature/lai2018modeling.md): origin, description, size, split.
- [wu2021autoformer](../../literature/wu2021autoformer.md): the long-horizon protocol.
- [thuml2026time](../../literature/thuml2026time.md): the TSLib code, for its split, scaling and calendar features.
- [multivariate-time-series-data](https://github.com/laiguokun/multivariate-time-series-data) repository: its README and `traffic/traffic.txt.gz`, compared above (read 2026-12-04).
- TSLib copy on [Hugging Face](https://huggingface.co/datasets/thuml/Time-Series-Library/tree/2b66e59ee19dac8f6f19fb5d4997f289fdfea357), revision `2b66e59e`.
