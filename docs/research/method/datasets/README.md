# Datasets

One doc per candidate dataset: what it records, where it comes from, what we found in it, and what to watch for when using it.

The protocol, a planned part of the [method](../README.md), decides which datasets the experiments use and how they are split; these docs only describe the datasets.

## Index

| Dataset | Task | Channels | Length | Step | Doc |
|---|---|---|---|---|---|
| ETT (Electricity Transformer Temperature: ETTh1, ETTh2, ETTm1, ETTm2) | [forecasting](../../knowledge/time-series/tasks/forecasting.md#the-task) | 7 | 17,420 (hourly), 69,680 (15 min) | 1 h, 15 min | [ett.md](ett.md) |
| Weather | forecasting | 21 | 52,696 | 10 min | [weather.md](weather.md) |
| Traffic | forecasting | 862 | 17,544 | 1 h | [traffic.md](traffic.md) |
| Exchange rate | forecasting | 8 | 7,588 | 1 day | [exchange-rate.md](exchange-rate.md) |
| PSM (Pooled Server Metrics) | [anomaly detection](../../knowledge/time-series/tasks/anomaly-detection.md#the-task) | 25 | 132,481 train, 87,841 test | 1 min | [psm.md](psm.md) |
| SMD (Server Machine Dataset) | anomaly detection | 38 | 708,405 train, 708,420 test (28 machines) | not in the files: from its paper | [smd.md](smd.md) |
| SWaT (Secure Water Treatment) | anomaly detection | 51 | 495,000 train, 449,919 test | 1 s | [swat.md](swat.md) |

## The datasets side by side

What matters most about each, for a work on [drift](../../knowledge/time-series/drift/drift-in-time-series.md#the-idea) between periods; the details are in each doc's "What we found".

| Dataset | Drift over time | The one thing to know |
|---|---|---|
| ETT | seasonal: the oil temperature follows summer and winter | transformer 2 has channels stuck for weeks, and its inputs move far from training in TSLib's (Time-Series-Library) test months |
| Weather | seasonal, one full year | `OT` is CO2, missing values are coded as −9999, and Informer's "Weather" is a different dataset |
| Traffic | almost none | the copy's dates are invented and its weekdays shifted by one day |
| Exchange rate | the strongest level drift, no cycle | in TSLib's test part much of the data lies above anything in training |
| PSM | normal behavior drifts: 40% of normal test minutes leave the training range | 28% of the test minutes are labeled anomalous, in long stretches |
| SMD | from almost none to 95%, depending on the machine | 28 separate machines, which the copy concatenates in an order that hides them |
| SWaT | some analyzers shift between the two files | most of the first day is plant start-up, and one attack holds two thirds of the labels |

## Where the data comes from

- **The files:** the Time-Series-Library's copy on Hugging Face, [`thuml/Time-Series-Library`](https://huggingface.co/datasets/thuml/Time-Series-Library/tree/2b66e59ee19dac8f6f19fb5d4997f289fdfea357), at revision `2b66e59e` (2025-11-12).
  - It is the copy the TSLib code downloads when the files aren't local, so the benchmark numbers in the papers we read come from these files.
- **The license label:** the copy declares CC-BY-4.0 (Creative Commons Attribution 4.0) for everything.
  - Each dataset's own terms still apply, and they differ; each doc gives them, from the dataset's original source.
- **The originals:** each doc compares the copy with the original release where one could be downloaded, and says what differs.

## How to read the figures

All figures are drawn the same way, from the data, by [assets/make_figures.py](assets/make_figures.py) ([assets README](assets/README.md)).

**Forecasting datasets** have two:

- **Target** (`<dataset>-target.png`): the target over the whole series.
  - The target is the channel a forecaster predicts; in the TSLib copy it is the column `OT`.
  - The series is cut into stretches: a day; 30 rows for the daily Exchange rate.
  - Gray band: the 5th to 95th percentile of each stretch, how much the values spread inside it. Blue line: the mean of each stretch, so the slow changes stand out.
  - Shaded: TSLib's standard [split](../../knowledge/time-series/data-preparation/splitting.md#the-rule-not-to-break), train (blue), validation (green), test (orange); white at the end: rows TSLib never uses.
  - That split is the benchmark's, shown for reference; this work's own split is a protocol choice.
- **Features** (`<dataset>-features.png`): the input channels, every channel except the target, over the whole series, one panel each, drawn the same way.
  - They show which inputs change, when, and whether they still look like training in the test part.
  - When a dataset has too many channels to show (Traffic), a first panel summarizes all of them (purple: per day, the median and the 10th to 90th percentile across sensors), then a fixed sample follows and the figure says which.

**Anomaly detection datasets** (SWaT, PSM, SMD) have no target, so their features figure shows every channel over the training file and then the test file, on one axis by row (labeled on the figure). The test file is shaded orange, the labeled anomalies red, and the stretches are about 1,000 equal parts of the whole. SMD adds a chart comparing its 28 machines.

## How the measurements were made

Every number in a doc's "Measurements" and "What we found" was computed from the files at the revision above, on 2026-12-04 and 2026-12-05. [assets/make_figures.py](assets/make_figures.py) recomputes them (`--numbers`).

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

## How TSLib splits and scales them

From the TSLib code at commit `4e938a17`, file `data_provider/data_loader.py` ([thuml2026time](../../literature/thuml2026time.md)). Each doc gives the resulting sizes.

- **ETT:** fixed borders of 12, 4 and 4 months of 30 days for train, validation and test (lines 63–64 hourly, 163–164 every 15 minutes). The rows after those 20 months are never used.
- **Every other forecasting dataset:** the first 70% for train, the last 20% for test, the 10% between for validation (lines 272–276).
- **Forecasting [windows](../../knowledge/time-series/data-preparation/windows.md#windows-for-forecasting)** that start near a border reach back `seq_len` steps into the previous split, so the first validation and test inputs contain training data (lines 63, 163, 275).
- **Anomaly detection:** the whole training file is the training set; [validation](../../knowledge/evaluation/model-selection.md#three-roles-of-data) is its last 20%, which is also trained on (lines 444, 507, 571, 632, 688). The test file is the test set.
- **Scaling:** [standardization](../../knowledge/data-preparation/normalization.md#the-main-methods) (mean 0, standard deviation 1) fitted on the [training part only](../../knowledge/data-preparation/normalization.md#learn-the-scaling-on-the-training-data-only) (lines 76, 176, 288, 435, 626, 682).
- **Missing values in PSM:** replaced by 0 before scaling (lines 434, 439).
- **[Window step](../../knowledge/time-series/data-preparation/windows.md#the-two-parameters-window-size-and-stride):** training windows start at every point, except for SMD, where they start every 100 points (the default `step=100`, line 603; `data_provider/data_factory.py` passes no step).

## Template

Each doc reads from the general to the detailed: what the dataset is and what matters about it first, the full measurements last, for reference.

```markdown
# <Name>

**In one sentence:** what it records, for which task, and the one thing to know about it.

| | |
|---|---|
| Task | forecasting or anomaly detection; the target, or what the labels mark |
| What | the system recorded, in a few words |
| Where and when | place, dates |
| Size | rows × channels, time step |
| Source | the paper that introduced it (literature note) and the original release |
| License | the original terms |
| In the TSLib copy | file names, and in one line how they compare with the original |

## What it records

The system in plain words: what was measured, why, and what each channel means.

## What the data look like

The figures, each followed by what to see in it.

## What we found

The findings that matter, most important first. Each says what was found, the number behind it, and why it matters for this work.

## How others use it

The source paper's protocol, the benchmark's split and scaling.

## For the protocol

The choices this dataset forces, each with its options and a recommendation.

## Reference

### The TSLib copy compared with the original

### Measurements

The full tables: structure, quality, channels, seasonality, drift, labels.

## Sources
```
