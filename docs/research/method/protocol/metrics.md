# Metrics

**In one sentence:** every result is scored with two kinds of metrics: the ones papers usually report, so it can be set next to published numbers, and newer, more reliable ones, which decide the conclusions of this work.

- **Status:** chosen for the protocol.
- **Builds on:** [regression errors](../../knowledge/evaluation/regression-errors.md), [forecast evaluation](../../knowledge/time-series/evaluation/forecast-evaluation.md), [precision, recall and F1](../../knowledge/evaluation/precision-recall-f1.md), [AUROC](../../knowledge/evaluation/auroc.md), [AUPRC](../../knowledge/evaluation/auprc.md), [VUS](../../knowledge/time-series/evaluation/vus.md), [point adjustment](../../knowledge/time-series/evaluation/point-adjustment.md), [forgetting](../../knowledge/learning/continual-learning/forgetting.md), [transfer matrix](../../knowledge/learning/continual-learning/transfer-matrix.md).

## Words used here

- **Deciding metric:** the one metric, per task, that says which method is better. Every comparison in this work is made on it ([when a difference is real](comparing.md)).
- **For comparison with papers:** a metric reported only so a result can be set next to a published number. Some of these are known to be flawed, and are labeled so.
- **Extra metric:** reported next to the deciding one, to show the same result from another angle.
- **Baseline:** a trivial method scored the same way. A real method that doesn't beat it has learned nothing useful.

## Forecasting

| Metric | What it measures | Used for |
|---|---|---|
| **MASE** (mean absolute scaled error) | the average error, divided by the error of a simple forecast; below 1 means better than that simple forecast ([regression errors](../../knowledge/evaluation/regression-errors.md)) | **deciding**: it has no units, so datasets and data dumps can be compared |
| MSE (mean squared error) | the average of the squared errors, on the scaled data | comparison with papers |
| MAE (mean absolute error) | the average of the absolute errors, on the scaled data | comparison with papers |
| The last value repeated | a forecast that copies the last value it saw | baseline |

The errors are taken on the predicted steps of the evaluation windows ([windows](windows.md)), and averaged over steps, channels and windows.

## Anomaly detection

| Metric | What it measures | Used for |
|---|---|---|
| **VUS-PR** (volume under the surface, precision-recall version) | how well the scores rank anomalous steps above normal ones, over every threshold, allowing small shifts in time ([VUS](../../knowledge/time-series/evaluation/vus.md)) | **deciding**: it needs no threshold and doesn't punish a detection a few steps early or late |
| AUC-PR (area under the precision-recall curve) | the same ranking, step by step, with no tolerance in time ([AUPRC](../../knowledge/evaluation/auprc.md)) | extra |
| AUROC (area under the receiver operating characteristic curve) | the chance that an anomalous step scores above a normal one ([AUROC](../../knowledge/evaluation/auroc.md)) | extra |
| F1 | the balance of precision and recall, step by step, at one threshold: the 99th percentile of the scores on the validation tails, which hold no labeled anomalies ([precision, recall and F1](../../knowledge/evaluation/precision-recall-f1.md)) | extra: what a deployed detector with a fixed threshold would score |
| F1 with point adjustment | F1 after counting a whole anomalous stretch as found once one of its steps is flagged ([point adjustment](../../knowledge/time-series/evaluation/point-adjustment.md)) | comparison with papers, **labeled as inflated** |
| Random scores | a detector that gives every step a random score | baseline: the bar point adjustment can make look good |

Each time step gets one score: the reconstruction errors of the windows that contain it, averaged ([windows](windows.md)).

## What each goal is measured on

The goals of the [setting](../research-questions.md#the-goals), turned into numbers, with the deciding metric:

| Goal | Forecasting | Anomaly detection |
|---|---|---|
| All the data seen so far | MASE averaged over the test tails of every data dump seen | the test file |
| The most recent data | MASE on the latest data dump's test tail | the test file |
| The data that arrives next | MASE on the test block | the test file |
| Forgetting | how much a data dump's MASE rises between just after it was learned and the end, read off the [transfer matrix](../../knowledge/learning/continual-learning/transfer-matrix.md) | — |
| Stable | each update's score against the model before it, on the same goal | the same |

In anomaly detection only the test file has labels, so every goal is measured on it, after each update ([segmented split](segmented-split.md#which-layout-is-used-where)).

## Cost

Every run records, for each update:

- **training time,** wall clock, on the same kind of GPU (graphics processing unit);
- **peak GPU memory;**
- **bytes stored** between updates: models, task vectors and kept data.

These make the scenarios' limits comparable with real numbers ([scenarios](../scenarios.md)).
