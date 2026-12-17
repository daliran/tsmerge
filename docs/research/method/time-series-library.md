# The Time-Series-Library

## What it is

The Time-Series-Library (TSLib) is public benchmark code from the Tsinghua University machine learning group (THUML), released with a survey of deep time-series models ([wang2026deep](../literature/wang2026deep.md)). It puts many models and datasets behind one interface, for forecasting, imputation, classification and anomaly detection.

Many published benchmark numbers come from it, so its defaults are, in practice, the common protocol of the field. We use it pinned at commit `4e938a17` ([thuml2026time](../literature/thuml2026time.md)).

## What it contains

- **Models:** about forty, from linear models (DLinear) and convolutional ones (TimesNet) to transformers (PatchTST, iTransformer) and pretrained foundation models (Chronos, Moirai, TimesFM).
- **Data loaders** for the common benchmark datasets, and the dataset copies it downloads.
- **Training and evaluation code** for each task.
- **Scripts** with the published settings of each model on each dataset.

## How it is useful here

- **A second architecture without our own tuning.** TimesNet, and DLinear if it costs almost nothing, are taken from the library with their published settings, so the answers to sub-question 10 ([research questions](research-questions.md#the-sub-questions)) don't depend on how well we tuned them ([RD-0004](../decisions/RD-0004-second-architecture.md)).
- **A link to published numbers.** TimesNet is run once in an unmodified clone of the library, outside this repository, to check that the published numbers can be reproduced. Only the result enters the repository.
- **The datasets the papers used.** Its copies are the files behind the benchmark numbers ([datasets](datasets/README.md#where-the-data-comes-from)).

We use its **model code only**. Data handling and evaluation are ours, the same for every model, because of the problems below. Its own run is shown next to the paper's value, and answers one question: can the published numbers be reproduced?

**This work's results are shown apart, never as a third column,** because too much differs for the gap to mean anything:

| | The library's run | This work |
|---|---|---|
| Steps predicted | 96 to 720 | 24 |
| Training data, ETTh1 | 8,640 rows | 2,304 in the base segment, 576 in each data dump |
| Epochs, at most | 10, or 3 on PSM and SWaT | 100 in forecasting, 300 in anomaly detection, with early stopping |
| Learning rate over time | halved after every epoch | warmup, then cosine decay |
| Calendar features | given | not given |
| SMD | one model for the 28 machines | one model per machine, 5 machines |
| Scores | its own evaluation, with the problems listed below | [metrics](protocol/metrics.md) |

So no claim is made about how much the evaluation alone changes, and this work's MSE and MAE can't be set next to published ones either.

## How it splits and scales the data

From its code, file `data_provider/data_loader.py`. Each [dataset doc](datasets/README.md) gives the resulting sizes; this work's own split is in the [protocol](protocol/README.md).

- **ETT:** fixed borders of 12, 4 and 4 months of 30 days for train, validation and test (lines 63–64 hourly, 163–164 every 15 minutes). The rows after those 20 months are never used.
- **Every other forecasting dataset:** the first 70% for train, the last 20% for test, the 10% between for validation (lines 272–276).
- **Forecasting [windows](../knowledge/time-series/data-preparation/windows.md#windows-for-forecasting)** that start near a border reach back `seq_len` steps into the previous split, so the first validation and test inputs contain training data (lines 63, 163, 275).
- **Anomaly detection:** the whole training file is the training set; [validation](../knowledge/evaluation/model-selection.md#three-roles-of-data) is its last 20%, which is also trained on (lines 444, 507, 571, 632, 688). The test file is the test set.
- **Scaling:** [standardization](../knowledge/data-preparation/normalization.md#the-main-methods) (mean 0, standard deviation 1) fitted on the [training part only](../knowledge/data-preparation/normalization.md#learn-the-scaling-on-the-training-data-only) (lines 76, 176, 288, 435, 626, 682).
- **Missing values in PSM:** replaced by 0 before scaling (lines 434, 439).
- **[Window step](../knowledge/time-series/data-preparation/windows.md#the-two-parameters-window-size-and-stride):** training windows start at every point, except for SMD, where they start every 100 points (the default `step=100`, line 603; `data_provider/data_factory.py` passes no step).

## How to run its reference test

TimesNet is run with the library's own code, data handling and evaluation, to check that its published numbers can be reproduced. It is the only use of the library outside this work's protocol.

**Once,** in a folder outside this repository:

```bash
git clone https://github.com/thuml/Time-Series-Library && cd Time-Series-Library
git checkout 4e938a17
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python torch==2.5.1 --index-url https://download.pytorch.org/whl/cu121
uv pip install --python .venv/bin/python -r requirements.txt
```

**The data:** copy the files of `data/` ([download](../../engineering/running.md#download)) into `dataset/`, with the same folder names: `ETT-small`, `weather`, `exchange_rate`, `PSM`, `SWaT`. SMD is the exception: the library reads its own joined copy, the three `.npy` files in `SMD/` of the [pinned revision](datasets/README.md#where-the-data-comes-from). A missing file is downloaded by the library itself, from the latest revision, not the pinned one.

**Each script,** for example ETTh1:

```bash
grep -v CUDA_VISIBLE_DEVICES scripts/long_term_forecast/ETT_script/TimesNet_ETTh1.sh | PATH="$PWD/.venv/bin:$PATH" bash
```

- **Why `grep -v`:** every script chooses a fixed GPU (graphics processing unit) number of the authors' machine, such as 2 or 6. On a machine with one GPU that hides it. Skipping the line leaves the clone unmodified.
- **The scripts:** `scripts/long_term_forecast/` for ETTh1, ETTh2, Weather and Exchange rate, four horizons each (96, 192, 336 and 720 steps); `scripts/anomaly_detection/` for PSM, SMD and SWaT. Of SWaT's eight runs, only the one this work uses is needed, with 2 layers and width 64 ([models](models.md#timesnet)).
- **The results** are added to `result_long_term_forecast.txt` (MSE, mean squared error, and MAE, mean absolute error) and `result_anomaly_detection.txt` (point-adjusted F1) in the clone.
- **Its environment is recorded too:** next to the results go the output of `uv pip freeze`, the GPU and its driver, and the date, since some of the library's dependencies aren't pinned.
- **Where they go:** into the results of [e0001](experiments/e0001-references-and-headroom.md), next to the paper's numbers ([wu2023timesnet](../literature/wu2023timesnet.md)). Nothing else enters this repository.

## Problems found

The evidence for each, with `file:line` references, is in the checklist of [thuml2026time](../literature/thuml2026time.md#things-to-check).

**Anomaly-detection evaluation:**

1. **The threshold is computed from the test scores,** at an anomaly rate given in advance. A real plant knows neither.
2. **Point adjustment is always applied,** which inflates the F1 score ([point adjustment](../knowledge/time-series/evaluation/point-adjustment.md)).
3. **Window scores aren't mapped back to time steps:** the scores of overlapping windows are concatenated, so a time step counts once for each window that contains it.
4. **Validation uses the last 20% of the training data,** which the model is also trained on, so early stopping can't see overfitting.
5. **The test loss is computed every epoch.** It is only printed, but test data is touched during training.

**Dataset handling,** each a finding of its dataset doc:

- **Weather:** missing values are coded as −9999 and read as real values ([weather](datasets/weather.md#what-we-found)).
- **PSM:** missing values in the training file become zeros ([psm](datasets/psm.md#what-we-found)).
- **SMD:** the machine boundaries are hidden, and training uses windows taken every 100 rows ([smd](datasets/smd.md#what-we-found)).
- **Traffic:** the calendar is invented, with weekdays shifted by one day ([traffic](datasets/traffic.md#what-we-found)).
- **SWaT:** the copy is redistributed although the license forbids it ([swat](datasets/swat.md#what-we-found)).

What hasn't been read in the code yet, such as the denormalization formula, stays in the checklist; a problem found there is added here.
