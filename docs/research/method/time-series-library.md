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

We use its **model code only**. Data handling and evaluation are ours, the same for every model, because of the problems below. Results then show, side by side, the paper's value, the library's own run, and our protocol: the gap between the last two is what the evaluation choices alone change.

## How it splits and scales the data

From its code, file `data_provider/data_loader.py`. Each [dataset doc](datasets/README.md) gives the resulting sizes; this work's own split is in the [protocol](protocol/README.md).

- **ETT:** fixed borders of 12, 4 and 4 months of 30 days for train, validation and test (lines 63–64 hourly, 163–164 every 15 minutes). The rows after those 20 months are never used.
- **Every other forecasting dataset:** the first 70% for train, the last 20% for test, the 10% between for validation (lines 272–276).
- **Forecasting [windows](../knowledge/time-series/data-preparation/windows.md#windows-for-forecasting)** that start near a border reach back `seq_len` steps into the previous split, so the first validation and test inputs contain training data (lines 63, 163, 275).
- **Anomaly detection:** the whole training file is the training set; [validation](../knowledge/evaluation/model-selection.md#three-roles-of-data) is its last 20%, which is also trained on (lines 444, 507, 571, 632, 688). The test file is the test set.
- **Scaling:** [standardization](../knowledge/data-preparation/normalization.md#the-main-methods) (mean 0, standard deviation 1) fitted on the [training part only](../knowledge/data-preparation/normalization.md#learn-the-scaling-on-the-training-data-only) (lines 76, 176, 288, 435, 626, 682).
- **Missing values in PSM:** replaced by 0 before scaling (lines 434, 439).
- **[Window step](../knowledge/time-series/data-preparation/windows.md#the-two-parameters-window-size-and-stride):** training windows start at every point, except for SMD, where they start every 100 points (the default `step=100`, line 603; `data_provider/data_factory.py` passes no step).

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

What hasn't been read in the code yet (split ratios, forecasting strides, normalization) stays in the checklist; a problem found there is added here.
