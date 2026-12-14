# How the dataset docs were measured

How the figures in the dataset docs are drawn, and how their numbers were computed. Every dataset doc follows these rules; the docs are indexed in the [README](README.md).

## The figures

All figures are drawn the same way, from the data, by [assets/make_figures.py](assets/make_figures.py) ([assets README](assets/README.md)).

**Forecasting datasets** have two:

- **Target** (`<dataset>-target.png`): the target over the whole series.
  - The target is the channel a forecaster predicts; in the TSLib copy it is the column `OT`.
  - The series is cut into stretches: a day; 30 rows for the daily Exchange rate.
  - Gray band: the 5th to 95th percentile of each stretch, how much the values spread inside it. Blue line: the mean of each stretch, so the slow changes stand out.
  - Shaded: the Time-Series-Library's (TSLib) standard [split](../../knowledge/time-series/data-preparation/splitting.md#the-rule-not-to-break), train (blue), validation (green), test (orange); white at the end: rows TSLib never uses.
  - That split is the benchmark's, shown for reference; this work's own split is in the [protocol](../protocol/README.md).
- **Features** (`<dataset>-features.png`): the input channels, every channel except the target, over the whole series, one panel each, drawn the same way.
  - They show which inputs change, when, and whether they still look like training in the test part.
  - When a dataset has too many channels to show (Traffic), a first panel summarizes all of them (purple: per day, the median and the 10th to 90th percentile across sensors), then a fixed sample follows and the figure says which.

**Anomaly detection datasets** (SWaT, PSM, SMD) have no target, so their features figure shows every channel over the training file and then the test file, on one axis by row (labeled on the figure). The test file is shaded orange, the labeled anomalies red, and the stretches are about 1,000 equal parts of the whole. SMD adds a chart comparing its 28 machines.

## The measurements

Every number in a doc's "Measurements" and "What we found" was computed from the files at the revision given in the [README](README.md#where-the-data-comes-from), on 2026-12-04 and 2026-12-05. [assets/make_figures.py](assets/make_figures.py) recomputes them (`--numbers`).

- **Structure:** rows, [channels](../../knowledge/time-series/time-series.md#univariate-and-multivariate), first and last timestamp, the most common time step, steps that differ from it, duplicate timestamps.
- **[Missing values](../../knowledge/time-series/time-series.md#real-series-are-messy):** empty cells, and numeric codes that stand for a missing value (for example −9999).
- **Flat runs:** the longest stretch in which a channel keeps exactly the same value. A long flat run usually means a stuck sensor, a value carried forward, or an actuator that stayed in one state.
- **Rows identical to the previous row:** every channel unchanged from one step to the next.
- **Per channel:** mean, standard deviation, minimum and maximum, missing-value codes excluded.
- **[Seasonality](../../knowledge/time-series/structure/patterns.md#seasonality):** the [autocorrelation](../../knowledge/time-series/structure/autocorrelation.md) of the target at the lags of a day and a week, and its highest peaks.
- **Drift across time:** the series cut into 5 equal blocks in time order.
  - For each channel, the distance between the block's mean and the whole series' mean, in standard deviations of the whole series; each table gives the median and the maximum over channels, and the block's spread relative to the whole series (median over channels).
  - A rough first look: it shows changes of level and spread, not of shape ([kinds of drift](../../knowledge/drift/kinds-of-drift.md)).
- **Test against training:** each channel's mean over TSLib's test part against its training part, in training standard deviations, and the share of test values outside the training range.
- **Labels** (anomaly detection): the share of anomalous points, the number of anomalous stretches and their lengths.
