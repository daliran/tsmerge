# Datasets

One doc per candidate dataset: what it records, where it comes from, what we found in it, and what to watch for when using it.

- **Which datasets the experiments use** is in the [scenarios](../scenarios.md); **how they are split** in the [protocol](../protocol/README.md).
- **How the figures and numbers were made** is in [how we measured](how-we-measured.md); **how the Time-Series-Library splits and scales them** in [the library's doc](../time-series-library.md#how-it-splits-and-scales-the-data).

## Index

What matters most about each, for a work on [drift](../../knowledge/time-series/drift/drift-in-time-series.md#the-idea) between periods; the details are in each doc's "What we found".

| Dataset | Task | Size | Drift over time | The one thing to know |
|---|---|---|---|---|
| [ETT](ett.md) (Electricity Transformer Temperature: ETTh1, ETTh2, ETTm1, ETTm2) | [forecasting](../../knowledge/time-series/tasks/forecasting.md#the-task) | 7 channels; 17,420 rows hourly, 69,680 every 15 minutes | seasonal: the oil temperature follows summer and winter | transformer 2 has channels stuck for weeks, and its inputs move far from training in the library's test months |
| [Weather](weather.md) | forecasting | 21 channels; 52,696 rows, every 10 minutes | seasonal, one full year | `OT` is CO2, missing values are coded as −9999, and Informer's "Weather" is a different dataset |
| [Traffic](traffic.md) | forecasting | 862 channels; 17,544 rows, hourly | almost none | the copy's dates are invented and its weekdays shifted by one day |
| [Exchange rate](exchange-rate.md) | forecasting | 8 channels; 7,588 rows, daily | the strongest level drift, no cycle | in the library's test part much of the data lies above anything in training |
| [PSM](psm.md) (Pooled Server Metrics) | [anomaly detection](../../knowledge/time-series/tasks/anomaly-detection.md#the-task) | 25 channels; 132,481 training and 87,841 test rows, one a minute | normal behavior drifts: 40% of normal test minutes leave the training range | 28% of the test minutes are labeled anomalous, in long stretches |
| [SMD](smd.md) (Server Machine Dataset) | anomaly detection | 38 channels; 28 machines, 708,405 training and 708,420 test rows | from almost none to 95%, depending on the machine | the copy concatenates the machines in an order that hides them |
| [SWaT](swat.md) (Secure Water Treatment) | anomaly detection | 51 channels; 495,000 training and 449,919 test rows, one a second | some analyzers shift between the two files | most of the first day is plant start-up, and one attack holds two thirds of the labels |

## Where the data comes from

- **The files:** the Time-Series-Library's copy on Hugging Face, [`thuml/Time-Series-Library`](https://huggingface.co/datasets/thuml/Time-Series-Library/tree/2b66e59ee19dac8f6f19fb5d4997f289fdfea357), at revision `2b66e59e` (2025-11-12). It is the copy the library downloads when the files aren't local, so the benchmark numbers in the papers we read come from these files.
- **The license:** the copy declares CC-BY-4.0 (Creative Commons Attribution 4.0) for everything, but each dataset's own terms still apply; each doc gives them.
- **The originals:** each doc compares the copy with the original release where one could be downloaded.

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
