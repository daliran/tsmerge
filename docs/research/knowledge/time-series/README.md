# Time series

Everything specific to time series: what a series is, its structure, the tasks, how data are prepared, and the time-series side of evaluation, drift, models and continual learning.

The generic concepts these build on are one level up, in [knowledge/](../README.md): [signals](../signals/), [data preparation](../data-preparation/), [evaluation](../evaluation/), [anomaly detection](../anomaly-detection/), [drift](../drift/), [models](../models/), [learning](../learning/README.md).

## Reading order

Read top-down the first time; the numbers are a suggested path, not a requirement.

| # | Folder | Docs | Status |
|---|---|---|---|
| 1 | this folder | [time series](time-series.md) | written |
| 2 | [structure/](structure/) | [patterns](structure/patterns.md), [decomposition](structure/decomposition.md), [stationarity](structure/stationarity.md), [autocorrelation](structure/autocorrelation.md) | written |
| 3 | [tasks/](tasks/) | [tasks](tasks/tasks.md), [forecasting](tasks/forecasting.md), [imputation](tasks/imputation.md), [anomaly detection](tasks/anomaly-detection.md), [classification](tasks/classification.md) | written |
| 4 | [data-preparation/](data-preparation/) | [windows](data-preparation/windows.md), [splitting](data-preparation/splitting.md); [normalization](data-preparation/normalization.md) | written |
| 5 | [evaluation/](evaluation/) | [forecast evaluation](evaluation/forecast-evaluation.md), [point adjustment](evaluation/point-adjustment.md), [VUS (volume under the surface)](evaluation/vus.md), [model selection in time series](evaluation/model-selection-in-time-series.md) | written |
| 6 | [drift/](drift/) | [drift in time series](drift/drift-in-time-series.md) | written |
| 7 | [models/](models/) | [tokens and patching](models/tokens-and-patching.md), [forecasting models](models/forecasting-models.md) | written |
| 8 | [learning/](learning/) | [continual learning in time series](learning/continual-learning-in-time-series.md) | written |
| — | [datasets/](datasets/README.md) | one file per dataset, added when datasets are chosen | placeholder |

- **Before 3:** the task docs build on the generic [evaluation](../evaluation/overview.md) docs: [forecasting](tasks/forecasting.md) and [imputation](tasks/imputation.md) on [regression errors](../evaluation/regression-errors.md), [classification](tasks/classification.md) on [precision, recall and F1](../evaluation/precision-recall-f1.md), and [anomaly detection](tasks/anomaly-detection.md) on precision, recall and F1, [AUROC (area under the receiver operating characteristic curve)](../evaluation/auroc.md) and [AUPRC (area under the precision-recall curve)](../evaluation/auprc.md).
- **Before the anomaly-detection task in 3:** read the generic [anomaly detection](../anomaly-detection/) docs (what it is, kinds of anomalies, methods).
- **Before normalization in 4:** read the generic [normalization](../data-preparation/normalization.md) doc (standard, min-max and robust scaling).
- **Before splitting in 4:** read the generic [responding to drift](../drift/responding-to-drift.md) doc, in drift, and the [transfer matrix](../learning/continual-learning/transfer-matrix.md), in learning: splitting builds on both.
- **A loop in 4:** [splitting](data-preparation/splitting.md) builds on [responding to drift](../drift/responding-to-drift.md), responding to drift builds on [normalization in time series](data-preparation/normalization.md), and normalization in time series builds on splitting, so no order puts each of the three after the docs it builds on.
- **Before 5:** read the generic [evaluation](../evaluation/overview.md) docs, starting from the [evaluation overview](../evaluation/overview.md), the map of the measures (errors, precision and recall, AUROC, AUPRC), and the generic [model selection](../evaluation/model-selection.md) before model selection in time series.
- **Before 6:** read the generic [drift](../drift/) docs (distribution shift, kinds of drift).
- **Before 7:** read the generic [models](../models/) docs (transformers, masked autoencoder).
- **Before 8:** read the generic [continual learning](../learning/README.md) docs (continual learning, forgetting, transfer matrix, the strategies and continual merging).

Each folder with figures keeps them, and the script that draws them, in its `assets/` folder ([figures](../README.md#figures)).
