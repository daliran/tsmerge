# Evaluation overview

**In one sentence:** which measure to use depends first on what the model outputs (a call, a score, or a number) and then on what the result must show; this page maps the measures and points to the doc that explains each one.

- **Builds on:** nothing: the starting point of the evaluation docs.
- **Used by:** the [method](../../method/README.md).

## Start from what the model outputs

| The model outputs | Example | Family of measures |
|---|---|---|
| **a call:** one answer from a fixed set, e.g. yes or no | "this step is anomalous" | measures that count right and wrong calls |
| **a score** for a yes-or-no question | an anomaly score of 0.83 | measures that check whether positives score above negatives, over every threshold |
| **a number** to predict | tomorrow's temperature, 21.4 °C | measures that average the size of the errors |

A **positive** is an item that is what we are looking for (e.g. an anomaly), a **negative** one that isn't; a **call** is the model's answer for one item ([precision, recall and F1](precision-recall-f1.md#positives-negatives-and-calls)).

A score becomes a call once a **threshold** is set: everything above it is called positive. So the same model can be judged as a scorer (before choosing a threshold) or as a caller (after) ([precision, recall and F1](precision-recall-f1.md#the-threshold)).

## The map

![A decision map. What does the model output? A call: if the classes are about equally common, accuracy; if positives are rare, precision, recall and F1. A score for a yes-or-no question: if positives are not rare, AUROC (area under the receiver operating characteristic curve); if they are, AUPRC (area under the precision-recall curve) with AUROC; in time series, point adjustment and VUS (volume under the surface). A number: for a typical error in the data's units, MAE (mean absolute error); if large errors count more, MSE (mean squared error) or RMSE (root mean squared error); to compare series on different scales, MASE (mean absolute scaled error) or MAPE (mean absolute percentage error); for the share of variation explained, R²; in time series, forecast evaluation](assets/evaluation-map.png)

*Source: [assets/evaluation-map.mmd](assets/evaluation-map.mmd)*

## Calls: classification

| Measure | What it says | Choose it when | Doc |
|---|---|---|---|
| **Accuracy** | the share of all calls that are right, positives and negatives alike | the classes are about equally common and every mistake costs the same; also for labels from more than two classes | [precision, recall and F1](precision-recall-f1.md#accuracy) |
| **Precision** | of the items called positive, the share that are | false alarms are costly | [precision, recall and F1](precision-recall-f1.md) |
| **Recall** | of the real positives, the share that were found | misses are costly | [precision, recall and F1](precision-recall-f1.md) |
| **F1** | precision and recall combined | both matter | [precision, recall and F1](precision-recall-f1.md) |

**Why not always accuracy:** when positives are rare, a model that calls everything negative gets a high accuracy and finds nothing. Precision and recall look at the positives only, so they show it ([precision, recall and F1](precision-recall-f1.md#accuracy)).

**All four depend on the threshold** that made the calls: change it and they change ([precision, recall and F1](precision-recall-f1.md#the-threshold)).

## Scores: classification before a threshold

| Measure | What it says | Choose it when | Doc |
|---|---|---|---|
| **AUROC** (area under the receiver operating characteristic curve) | the chance that a random positive scores above a random negative; 0.5 is random | you want the ranking quality, whatever the share of positives | [AUROC](auroc.md) |
| **AUPRC** (area under the precision-recall curve) | how many alarms are real as more positives are found; random scores the share of positives | the positives are rare and false alarms matter | [AUPRC](auprc.md) |

Both are classification measures: they judge the same yes-or-no task as precision and recall, but over every threshold at once, so no threshold has to be chosen ([AUROC](auroc.md#the-idea)).

**Why report both when positives are rare:** AUROC ignores how rare they are and can look good while most alarms are false; AUPRC shows it ([AUPRC](auprc.md#why-it-matters-when-positives-are-rare)).

## Numbers: regression

| Measure | What it says | Choose it when | Doc |
|---|---|---|---|
| **MAE** (mean absolute error) | the average size of the errors, in the data's units | you want a typical error that is easy to explain | [regression errors](regression-errors.md#mae-or-rmse) |
| **MSE, RMSE** (mean squared error, root mean squared error) | the average squared error, and its square root | large errors are much worse than small ones | [regression errors](regression-errors.md#mae-or-rmse) |
| **MASE** (mean absolute scaled error) | the error relative to the naive forecast; below 1 beats it | you compare series on different scales, or ask whether the model beats the simplest forecast | [regression errors](regression-errors.md#scaled-errors) |
| **MAPE** (mean absolute percentage error) | the average error as a percentage of the true value | you compare series on different scales, no true value is near zero, and zero is meaningful | [regression errors](regression-errors.md#percentage-errors) |
| **R²** | the share of the variation explained; 0 is no better than the average | you want that share, measured on test data | [regression errors](regression-errors.md#coefficient-of-determination) |

**Scale:** MAE, MSE and RMSE are in the data's units, so they compare results only on the same data and the same scaling; MASE and MAPE have no units ([regression errors](regression-errors.md#scale-dependence)).

## Time series on top

The measures above apply to time series too, with some additions for how series are evaluated:

| Topic | What it adds | Doc |
|---|---|---|
| **Forecast evaluation** | errors averaged over horizon steps and channels, on normalized data | [forecast evaluation](../time-series/evaluation/forecast-evaluation.md) |
| **Point adjustment** | counting a whole anomalous stretch as found when one of its steps is flagged, and why it inflates scores | [point adjustment](../time-series/evaluation/point-adjustment.md) |
| **VUS** (volume under the surface) | AUROC and AUPRC made tolerant to small misalignments around anomalous stretches | [VUS](../time-series/evaluation/vus.md) |
| **Model selection in time series** | validation data that come before the test period, and how benchmarks set anomaly thresholds | [model selection in time series](../time-series/evaluation/model-selection-in-time-series.md) |

## Choosing on validation data

Every choice made before the final score (hyperparameters, the checkpoint, a threshold) is made on validation data, never on the test set: a choice made on the test set makes the test score optimistic ([model selection](model-selection.md)).

## Comparing methods

Whatever the measure, one run of a method is one draw: to say that method A beats method B, run both several times with the same seeds and count how often A wins ([comparing results](comparing-results.md)).

## Reading order

1. [Precision, recall and F1](precision-recall-f1.md): calls, the four cases, the threshold.
2. [AUROC](auroc.md), then [AUPRC](auprc.md): scores, over every threshold.
3. [Regression errors](regression-errors.md): numbers.
4. [Comparing results](comparing-results.md): telling a real difference from luck.
5. [Model selection](model-selection.md): making every choice on validation data, thresholds included.

## Key points

- **What the model outputs decides the family:** calls (accuracy, precision, recall, F1), scores (AUROC, AUPRC), numbers (MAE, MSE, RMSE, MASE, MAPE, R²).
- **Calls and scores are both classification:** scores are judged before a threshold, calls after.
- **Rare positives:** prefer precision, recall and AUPRC over accuracy and AUROC alone.
- **Numbers:** MAE for a typical error, RMSE when large errors matter, MASE across scales, R² only on test data.
- **Every choice is made on validation data;** the test set only gives the final score.
- **Comparing methods** needs several runs of each, whatever the measure.

## Sources

Each fact on this page comes from the doc it links to, which gives its sources.
