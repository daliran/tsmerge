# Metrics

**In one sentence:** every result is scored with two kinds of metrics: the ones papers usually report, so it can be set next to published numbers, and newer, more reliable ones, which decide the conclusions of this work.

- **Status:** chosen for the protocol.
- **Builds on:** [regression errors](../../knowledge/evaluation/regression-errors.md), [forecast evaluation](../../knowledge/time-series/evaluation/forecast-evaluation.md), [precision, recall and F1](../../knowledge/evaluation/precision-recall-f1.md), [AUROC](../../knowledge/evaluation/auroc.md), [AUPRC](../../knowledge/evaluation/auprc.md), [VUS](../../knowledge/time-series/evaluation/vus.md), [point adjustment](../../knowledge/time-series/evaluation/point-adjustment.md), [forgetting](../../knowledge/learning/continual-learning/forgetting.md), [transfer matrix](../../knowledge/learning/continual-learning/transfer-matrix.md).

## Words used here

- **Deciding metric:** the one metric, per task, that says which method is better. Every comparison in this work is made on it ([when a difference is real](comparing.md)).
- **For comparison with papers:** the metric most papers report, so a reader can place a result. The numbers themselves aren't comparable with published ones, since the horizon and the split differ ([the library's doc](../time-series-library.md#how-it-is-useful-here)). Some of these are known to be flawed, and are labeled so.
- **Extra metric:** reported next to the deciding one, to show the same result from another angle.
- **Baseline:** a trivial method scored the same way. A real method that doesn't beat it has learned nothing useful.

## Forecasting

| Metric | What it measures | Used for |
|---|---|---|
| **MASE** (mean absolute scaled error) | the average error, divided by the typical error of repeating the last value ([how it is divided](#how-mase-is-divided)); about 1 means no better than that ([regression errors](../../knowledge/evaluation/regression-errors.md)) | **deciding**: it has no units, so datasets and data dumps can be compared |
| MSE (mean squared error) | the average of the squared errors, on the scaled data | comparison with papers |
| MAE (mean absolute error) | the average of the absolute errors, on the scaled data | comparison with papers |
| The last value repeated | a forecast that copies the last value it saw | baseline |

**The units of each metric:**

- **MASE is computed in the series' original units:** the compression of large values is undone, then the scaler ([scaling](scaling.md)), and the divisor is measured on the original series. With the default sizes this gives the same number as on the scaled series. It matters when the base segment is shorter ([little history](segment-sizes.md#little-history)): the scaler is then learned on other rows, and a channel's standard deviation can be from 0.39 to 1.6 times the usual one (both on Traffic). Errors on two different scales, divided by the same divisor, couldn't be compared.
- **MSE and MAE are computed on the scaled series,** with the compression undone, as papers do. So they can't be compared between two lengths of the base segment.

Errors are taken on the predicted steps of the evaluation windows ([windows](windows.md)), and averaged over steps, channels and windows.

### How MASE is divided

Each channel's average absolute error is divided by that channel's **divisor**, then the results are averaged over the channels.

**The divisor** is the average absolute error of repeating the last value over the next 24 steps, measured on the training parts of the base segment and of every data dump, every step counting the same.

- **The same 24 steps the models predict,** so a MASE near 1 means "about as good as repeating the last value".
- **All the training parts, not only the base segment's:** some channels barely move in the base segment, so a divisor taken there is tiny and one channel decides the score.
- **It is measured on the clean series,** also where a fault is injected ([a faulty data dump](../scenarios.md#a-faulty-data-dump)).
- **One divisor per dataset and cut, the same for every method.** It always comes from the default [segment sizes](segment-sizes.md), also when the size of a data dump or of the base segment is varied, so those scores can be compared.
- **It includes later data dumps,** but only to weigh the channels: no model sees it.

It was chosen by scoring simple forecasts with three divisors, on every dataset and [cut](rolling-origin.md). On the test block, over the three cuts:

| Divisor | MASE of repeating the last value, five datasets | Largest channel's share, Exchange rate at the default cut |
|---|---|---|
| Base segment, 1 step ahead | 2.31 to 9.41 | 53% |
| Base segment, 24 steps | 0.60 to 3.03 | 71% |
| **All training parts, 24 steps** | **0.56 to 1.26** | **33%** |

Repeating the last value doesn't score exactly 1, since the test data differ from the training data. So its score is always reported next to the models', as the baseline to beat.

## Anomaly detection

| Metric | What it measures | Used for |
|---|---|---|
| **VUS-PR** (volume under the surface, precision-recall version) | how well the scores rank anomalous steps above normal ones, over every threshold, allowing small shifts in time ([VUS](../../knowledge/time-series/evaluation/vus.md)) | **deciding**: it needs no threshold and doesn't punish a detection a few steps early or late |
| AUC-PR (area under the precision-recall curve) | the same ranking, step by step, with no tolerance in time ([AUPRC](../../knowledge/evaluation/auprc.md)) | extra |
| AUROC (area under the receiver operating characteristic curve) | the chance that an anomalous step scores above a normal one ([AUROC](../../knowledge/evaluation/auroc.md)) | extra |
| F1 | the balance of precision and recall, step by step, at one threshold: the 99th percentile of the scores on the validation tails, which hold no labeled anomalies ([precision, recall and F1](../../knowledge/evaluation/precision-recall-f1.md)) | extra: what a deployed detector with a fixed threshold would score |
| F1 with point adjustment | F1 after counting a whole anomalous stretch as found once one of its steps is flagged ([point adjustment](../../knowledge/time-series/evaluation/point-adjustment.md)) | comparison with papers, **labeled as inflated** |
| F1 with a threshold set on labels | the same F1, with the threshold that gives the best F1 on the labeled part of the test file | extra, only in [labels for anomaly detection](../scenarios.md#labels-for-anomaly-detection) |
| Random scores | a detector that gives every step a random score | baseline: the bar point adjustment can make look good |

Each time step gets one score: the reconstruction errors of the windows that contain it, averaged ([windows](windows.md)); for the masked autoencoder, only the passes in which the step was hidden count ([models](../models.md#the-masked-autoencoder)).

**The tolerance of VUS-PR** goes from 0 to 100 steps, so at most 50 steps on each side of an anomaly, for every dataset. 100 steps is the length of one detection window; the VUS paper suggests half the series' period, but these series have no single clear one ([paparrizos2022volume](../../literature/paparrizos2022volume.md)).

## What each goal is measured on

The goals of the [setting](../research-questions.md#the-goals), turned into numbers, with the deciding metric:

| Goal | Forecasting | Anomaly detection |
|---|---|---|
| All the data seen so far | MASE averaged over the test tails of the base segment and of every data dump seen, each counting the same | the test file |
| The most recent data | MASE on the latest data dump's test tail | the test file |
| The data that arrives next | MASE on the test block | the test file |
| Forgetting | how much a data dump's MASE rises between just after it was learned and the end, read off the [transfer matrix](../../knowledge/learning/continual-learning/transfer-matrix.md) | — |
| Stable | each update's model against the model before it, both scored on the same tails: those of the data seen before the update | the test file |

In anomaly detection only the test file has labels, so every goal is measured on it, after each update ([segmented split](segmented-split.md#which-layout-is-used-where)).

## Cost

Cluster runs may land on any of eight GPU (graphics processing unit) models, whose speeds differ, so seconds from different runs can't be compared. The cost of a method is therefore reported in two parts:

**1. The work, recorded by every run,** for each update:

- **training steps** and **windows processed,** forward and backward;
- **bytes stored** between updates: models, task vectors and kept data. For a method that keeps several chains or a buffer, all of them count ([choosing a setting](../how-experiments-run.md#choosing-a-setting-for-each-scenario)).

**2. The speed, measured once** for each model, dataset and batch size, on one GPU model, the RTX 2080 Ti (11 GB):

- the time of 200 training steps, after 20 steps of warm-up, repeated 3 times, taking the median;
- the same for scoring 200 batches;
- **peak GPU memory.**

**Time = steps × measured time per step.** So a method's cost doesn't depend on where its runs happened to land. The wall-clock time of every run is still recorded, to plan jobs.

These make the scenarios' limits comparable with real numbers ([scenarios](../scenarios.md)).
