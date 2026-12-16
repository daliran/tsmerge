# PSM (Pooled Server Metrics)

**In one sentence:** 25 anonymous metrics of servers at eBay, one value a minute, 92 days for training and the following 61 days for testing, with [labeled anomalies in the test part only](../../knowledge/time-series/tasks/anomaly-detection.md#labels-usually-there-are-none); an [anomaly detection](../../knowledge/time-series/tasks/anomaly-detection.md#the-task) benchmark whose normal behavior already [drifts away](../../knowledge/time-series/drift/drift-in-time-series.md#in-anomaly-detection) from training in the test part.

| | |
|---|---|
| Task | anomaly detection; the labels mark anomalous minutes of the test file |
| What | 25 anonymized server metrics (`feature_0` to `feature_24`) |
| Where and when | eBay's servers (the data are eBay's: "Copyright (c) 2021, eBay Inc"); dates not given (time is counted in minutes from 0) |
| Size | 132,481 training rows and 87,841 test rows × 25 [channels](../../knowledge/time-series/time-series.md#univariate-and-multivariate), one row a minute |
| Source | released by eBay with the RANSynCoders paper (Abdulaal, Liu and Lancewicki, KDD (Knowledge Discovery and Data Mining) 2021), in the [RANSynCoders repository](https://github.com/eBay/RANSynCoders). The paper isn't openly available, so it has no literature note: what is known about PSM comes from the repository and from the measurements here |
| License | CC BY 4.0 (Creative Commons Attribution 4.0), from the repository's `data/LICENSE` ("Copyright (c) 2021, eBay Inc") |
| In the TSLib copy | `PSM/train.csv`, `test.csv`, `test_label.csv`: byte for byte the files of the original repository |

## What it records

PSM is a set of measurements of eBay's servers, recorded once a minute. Which measurements, the release doesn't say.

- **The release says little.** The repository's README says only: "Pooled Server Metrics (PSM) dataset is in the folder `data`". The metrics are anonymized as `feature_0` to `feature_24`; what each one measures is not given. What the paper adds will come with its note.
- **Time is a counter.** The first column, `timestamp_(min)`, counts minutes from 0, with no calendar date. So the training file covers 92.0 days and the test file 61.0 days, but the dates are unknown.
- **Labels exist for the test file only.** `test_label.csv` gives a 0 or 1 for each test minute; the training file has no labels.
- **The values are already [scaled](../../knowledge/data-preparation/normalization.md#the-main-methods).** Every channel lies between 0 and 1 (see finding 6).
- **Two names for one dataset:** the release calls it Pooled Server Metrics; the TSLib (Time-Series-Library) copy's dataset card calls it "KPI-based Process/System Monitoring data". Both expand the same acronym.

## What the data look like

How to read it: [how we measured](how-we-measured.md#the-figures). There is no forecasting target, so there is one figure: every channel, the training file and then the test file on one axis by minute, the labeled anomalies in red.

![All 25 PSM channels, the training file then the test file: several channels change level in TSLib's validation part, feature_23 is active only in the second half of training, feature_1 and feature_3 rise above their training range in test, anomalies come in long red stretches](assets/psm-features.png)

- **TSLib's [validation part](../../knowledge/evaluation/model-selection.md#three-roles-of-data) (green) doesn't look like the rest of training:** feature_2, feature_6, feature_18 and feature_22 jump there ([finding 3](#what-we-found)).
- **The test file rises above training:** feature_1 and feature_3 go higher in test than anywhere in training ([finding 1](#what-we-found)).
- **feature_23** is busy only in the second half of training, and near zero before and after.
- **Anomalies come in long stretches,** densest in the second fifth of the test file (51.0% of its minutes), which also holds the longest one.

## What we found

1. **Normal behavior in the test file often leaves the training range.**
   - 40.3% of the normal test minutes have at least one channel above the training maximum or below the training minimum; over all test minutes, 50.0%.
   - 17 of the 25 channels do this; the most are feature_1 (28.45% of its test values, almost all above) and feature_3 (24.46%). feature_3 sits at 0.99 or more for 12.0% of the test minutes, and never in training.
   - **Why it matters:** a detector that learns "normal" from the training file will flag much normal test behavior as anomalous. Part of what PSM measures is robustness to this drift, not only anomaly detection.
2. **The anomalies are long and make up over a quarter of the test file.**
   - 24,381 of the 87,841 test minutes are anomalous (27.76%), in 72 stretches. 98% of the anomalous minutes lie in stretches of an hour or more; the longest is 8,861 minutes (about 6 days) and holds 36.3% of them; 16 stretches are single minutes.
   - The anomalous share of the five fifths of the test file: 10.5%, 51.0%, 8.0%, 39.1%, 30.2%.
   - **Why it matters:** [point-wise scores](../../knowledge/evaluation/precision-recall-f1.md#counting-hits-and-misses) are dominated by a few long events, and point adjustment inflates them most on exactly this kind of label ([point adjustment](../../knowledge/time-series/evaluation/point-adjustment.md)). A [threshold set from an assumed anomaly rate](../../knowledge/evaluation/model-selection.md#thresholds-in-anomaly-detection) is far off: the rate is 28%, not a few percent.
3. **TSLib's validation part is unlike the rest of training.**
   - TSLib validates on the last 20% of the training file (26,497 minutes, also trained on). There, feature_2 averages 5.4 standard deviations above the rest of training, feature_18 and feature_6 1.8, feature_11 and feature_19 1.5, feature_7 1.2, feature_22 1.1.
   - **Why it matters:** choices made on that validation part (threshold, [epochs](../../knowledge/time-series/evaluation/model-selection-in-time-series.md#early-stopping-on-a-validation-tail), [hyperparameters](../../knowledge/evaluation/model-selection.md#what-counts-as-a-choice)) are tuned on an unusual stretch, and it isn't held out anyway.
4. **The training file has long stretches of [missing values](../../knowledge/time-series/time-series.md#real-series-are-messy), which TSLib turns into zeros.**
   - 4,195 empty cells in 12 channels, over 2,697 minutes, in 5 stretches; the longest lasts 1,573 minutes (about 26 hours). feature_21 alone has 2,136. The test file has none.
   - TSLib replaces them with 0 before scaling (`data_loader.py`, lines 434 and 439 at commit `4e938a17`).
   - **Why it matters:** in this data 0 is the bottom of the scale, so a missing stretch becomes a sudden drop to the minimum that the model learns as normal.
5. **The test file continues the training file, with one minute in both.**
   - The training file ends at minute 132,480 and the test file starts at minute 132,480; the two rows are identical.
   - **Why it matters:** train and test are consecutive periods of the same system, so the test file is a later period, not a different system. The shared minute is harmless but should be dropped from one side.
6. **The values were scaled with the test file included.**
   - All 25 channels reach exactly 1 over the two files together, but only 11 reach 1 in the training file alone (14 in the test file). Only 3 channels reach 0.
   - **Our reading:** each channel was divided by its maximum over both files before release. Nothing is lost, but the scale itself [carries information from the test period](../../knowledge/time-series/data-preparation/splitting.md#the-rule-not-to-break).
7. **Many channels are strongly related, and most have a [daily cycle](../../knowledge/time-series/structure/patterns.md#seasonality).**
   - Median absolute correlation between channels 0.40; 25 pairs above 0.9.
   - [Autocorrelation](../../knowledge/time-series/structure/autocorrelation.md#what-the-acf-shows) at one day: 0.553 (feature_0), 0.745 (feature_3), 0.776 (feature_9), 0.787 (feature_17); at one week: 0.108, 0.343, 0.671, 0.664.
   - **Why it matters:** a [window](../../knowledge/time-series/data-preparation/windows.md#window-size-w) of a day or more lets a model see the daily rhythm; channels that move together let a detector notice when one breaks away.

## How others use it

- **The source paper:** not openly available, so its protocol isn't known from the paper itself; the repository gives the data and its labels.
- **TSLib** (commit `4e938a17`, [the library's doc](../time-series-library.md#how-it-splits-and-scales-the-data)):
  - train: the whole training file, 132,481 minutes; validation: its last 20%, 26,497 minutes, also trained on; test: the test file;
  - missing values replaced by 0, then [standardization fitted on the training file](../../knowledge/data-preparation/normalization.md#learn-the-scaling-on-the-training-data-only);
  - training [windows start at every minute](../../knowledge/time-series/data-preparation/windows.md#the-two-parameters-window-size-and-stride).

## For the protocol

**Chosen so far:** the missing values are filled by interpolation instead of set to zero ([before dividing](../protocol/segment-sizes.md#before-dividing)); validation tails are held out and not trained on ([segment sizes](../protocol/segment-sizes.md#anomaly-detection)).

- **Missing values:** [fill them](../../knowledge/time-series/tasks/imputation.md#the-task) (for example, carry the last value forward or interpolate) instead of TSLib's zeros, and say so. **Recommended:** interpolate, and mark the five stretches.
- **Validation:** hold out a part of the training file that is not trained on, and check whether it looks like the rest. TSLib's last 20% is unusual (finding 3).
- **The threshold:** report results that don't depend on an assumed anomaly rate (for example, [area under the curve](../../knowledge/evaluation/overview.md#scores-classification-before-a-threshold) or [VUS (volume under the surface)](../../knowledge/time-series/evaluation/vus.md#the-idea)), since the rate here is 28%.
- **Report the drift:** with 40% of normal test minutes outside the training range, a result on PSM should say how much of its error is false alarms on normal minutes.
- **The shared minute 132,480:** drop it from the test file.

## Reference

### The TSLib copy compared with the original

- **Identical:** `train.csv`, `test.csv` and `test_label.csv` are byte for byte the files in the RANSynCoders repository's `data` folder.
- **History of the release:** the data were added with the repository on 2021-03-09; a commit the same day is titled "removed source of data file"; the license file was added on 2021-04-19.

### Measurements

How each measure is defined: [how we measured](how-we-measured.md#the-measurements).

| | Training file | Test file |
|---|---|---|
| Rows (minutes) | 132,481 | 87,841 |
| Minutes counted | 0 to 132,480 | 132,480 to 220,320 |
| Channels | 25 | 25 |
| Missing values | 4,195 cells in 12 channels, 2,697 rows | 0 |
| Rows identical to the previous row | 0 | 0 |
| Constant channels | 0 | 0 |
| Longest flat run | feature_21, 1,243 minutes; feature_20, 218 | feature_21, 1,131; feature_20, 138 |
| Anomalous minutes | no labels | 24,381 (27.76%) |

- **Missing values per channel:** feature_4 202, feature_5 249, feature_6 563, feature_7 47, feature_8 47, feature_10 47, feature_13 249, feature_14 202, feature_18 202, feature_21 2,136, feature_22 204, feature_24 47.
- **Normal test minutes against training:** the median channel's mean moves 0.26 training standard deviations; one channel moves more than 1 (feature_3, 1.25).

**Per channel** (training file):

| Channel | mean | std | min | max |
|---|---|---|---|---|
| feature_0 | 0.8358 | 0.06733 | 0.4865 | 1 |
| feature_1 | 0.8402 | 0.03947 | 0.5257 | 0.91 |
| feature_2 | 0.6342 | 0.1029 | 0.4215 | 1 |
| feature_3 | 0.5751 | 0.04967 | 0.3809 | 0.6767 |
| feature_4 | 0.5433 | 0.08944 | 0.06511 | 0.9294 |
| feature_5 | 0.5118 | 0.07777 | 0.1102 | 0.8775 |
| feature_6 | 0.5493 | 0.06409 | 0.2159 | 1 |
| feature_7 | 0.5377 | 0.09012 | 0.07779 | 0.9683 |
| feature_8 | 0.5511 | 0.079 | 0.03869 | 0.9351 |
| feature_9 | 0.5452 | 0.08103 | 0.04036 | 0.916 |
| feature_10 | 0.5369 | 0.07741 | 0.03954 | 0.9169 |
| feature_11 | 0.5943 | 0.09199 | 0.05541 | 1 |
| feature_12 | 0.163 | 0.01125 | 0.1364 | 0.5198 |
| feature_13 | 0.148 | 0.009733 | 0.1251 | 0.5089 |
| feature_14 | 0.2143 | 0.01373 | 0.1739 | 0.4659 |
| feature_15 | 0.3957 | 0.04034 | 0.1261 | 1 |
| feature_16 | 0.5526 | 0.07873 | 0.09615 | 0.9344 |
| feature_17 | 0.626 | 0.05033 | 0.4595 | 0.9198 |
| feature_18 | 0.4567 | 0.1001 | 0.1485 | 1 |
| feature_19 | 0.659 | 0.03386 | 0.5027 | 1 |
| feature_20 | 0.009992 | 0.01038 | 0 | 1 |
| feature_21 | 0.01272 | 0.01524 | 0 | 0.2705 |
| feature_22 | 0.2643 | 0.09572 | 0.1183 | 1 |
| feature_23 | 0.1063 | 0.1251 | 0 | 1 |
| feature_24 | 0.1712 | 0.07091 | 0.009217 | 1 |

- **feature_23 over time:** mean 0.033 in the first half of the training file, 0.179 in the second, 0.014 in the test file.

**Drift across the training file** (5 blocks of about 26,500 minutes; shifts in standard deviations of the whole file, over channels):

| Block | Minutes | Median shift | Max shift | Median spread ratio |
|---|---|---|---|---|
| 1 | 0–26,496 | 0.35 | 1.07 | 0.72 |
| 2 | 26,497–52,992 | 0.19 | 0.73 | 0.76 |
| 3 | 52,993–79,488 | 0.32 | 0.59 | 0.83 |
| 4 | 79,489–105,984 | 0.31 | 1.21 | 0.93 |
| 5 | 105,985–132,480 | 0.71 | 1.42 | 1.02 |

**Labels:** 72 stretches; lengths from 1 to 8,861 minutes, quartiles 2, 5 and 87.75; 16 single minutes; the three longest 3,120, 4,852 and 8,861 minutes.

## Sources

- [RANSynCoders repository](https://github.com/eBay/RANSynCoders): its README (the dataset's name, the paper to cite), `data/LICENSE`, the commit history of `data/`, and the three data files, compared above (read 2026-12-05).
- Abdulaal, Liu, Lancewicki, "Practical Approach to Asynchronous Multivariate Time Series Anomaly Detection and Localization", KDD 2021, DOI 10.1145/3447548.3467174: the source paper; not openly available, so it has no literature note.
- [thuml2026time](../../literature/thuml2026time.md): the TSLib code, for its split, missing-value handling and scaling.
- TSLib copy on [Hugging Face](https://huggingface.co/datasets/thuml/Time-Series-Library/tree/2b66e59ee19dac8f6f19fb5d4997f289fdfea357), revision `2b66e59e`, and its dataset card (the other name).
