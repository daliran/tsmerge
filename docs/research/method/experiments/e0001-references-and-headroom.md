# e0001 — References and headroom

**In one sentence:** it measures the two ends every update method sits between, no update and retraining on everything, and decides which anomaly-detection datasets are worth continuing with.

- **Plan:** [experiment 1](../experiment-plan.md#1-references-and-headroom). How runs work: [how experiments run](../how-experiments-run.md).
- **Answers:** for anomaly detection, is there room to improve on the original model? ([research questions](../research-questions.md#the-sub-questions))
- **Status:** not run yet.

## The runs

In this order. SWaT waits until the other datasets are done ([why](../experiment-plan.md#the-order-of-the-datasets)).

| # | Runs | Datasets | Cuts and seeds | Needs |
|---|---|---|---|---|
| 1 | **Tune:** the 12 combinations of layers, width and learning rate ([training](../protocol/training.md#the-original-model)) | all; SMD per machine | forecasting at the 80% cut; 1 seed | nothing |
| 2 | **Base:** the original model | all; SMD per machine | the 100% cut; 5 seeds | 1 |
| 3 | **Base without per-window normalization** | anomaly detection | 5 seeds, the same as in 2 | 1 |
| 4 | **Update, joint training,** after every data dump | all; SMD per machine | the 100% cut; 5 seeds | 1 |
| 5 | **Scoring check:** the models of run 2, scored with 5 and with 30 masking passes | PSM | 5 seeds | 2 |
| 6 | **The library's reference run** of TimesNet | all but Traffic | the library's own split and seed | nothing ([how to run it](../time-series-library.md#how-to-run-its-reference-test)) |

The very first run is run 2 on ETTh1, with the untuned starting settings: it measures the time per step and the size of a model, to replace the estimates in [compute and storage](../../../engineering/compute-and-storage.md).

## What decides

Every rule is fixed before the first run. The first and the third use test labels, which is still to be settled ([RQ-0003](../../questions/RQ-0003-choices-made-on-the-test-labels.md)).

| Decision | Rule |
|---|---|
| Per-window normalization in anomaly detection ([RD-0006](../../decisions/RD-0006-per-window-normalization.md)) | taken first. It is turned off if the original model is really better without it on at least 4 of the 6 series (PSM and the five SMD machines). One choice for all, SWaT included. If it is off, tuning and runs 2 and 4 are repeated without it |
| Room to improve, per anomaly-detection series | yes, if joint training after the last data dump is really better than the original model: a higher VUS-PR (volume under the surface, precision-recall version) on 5 of 5 seeds ([comparing](../protocol/comparing.md)). Without it, the series is reported as having no room, and its other experiments aren't run |
| Number of masking passes | 5 stays, unless VUS-PR with 5 and with 30 passes differs by more than it does between seeds ([models](../models.md#the-masked-autoencoder)) |
| Number of cuts in the final forecasting comparisons | 3, unless the measured time shows that the plan doesn't fit the budget ([rolling origin](../protocol/rolling-origin.md#cost)) |

In forecasting there is no such gate: the two scores are references, and every dataset continues.

## Results

None yet.
