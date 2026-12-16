# e0001 — References and headroom

**In one sentence:** it measures the two ends every update method sits between, no update and retraining on everything, and decides which anomaly-detection datasets are worth continuing with.

- **Plan:** [experiment 1](../experiment-plan.md#1-references-and-headroom). How runs work: [how experiments run](../how-experiments-run.md).
- **Answers:** for anomaly detection, is there room to improve on the original model? ([research questions](../research-questions.md#the-sub-questions))
- **Status:** not run yet.

## The runs

In this order. SWaT waits until the other datasets are done ([why](../experiment-plan.md#the-order-of-the-datasets)).

| # | Runs | Datasets | Cuts and seeds | Needs |
|---|---|---|---|---|
| 1 | **Tune and Base on the five choice machines** ([below](#the-machines-used-only-for-choices)), with and without per-window normalization, each scored with 5 and with 30 masking passes | SMD 3-5, 2-9, 3-8, 2-3, 1-1 | 1 seed to tune, 5 for Base | nothing |
| 2 | **Tune:** the 12 combinations of layers, width and learning rate ([training](../protocol/training.md#the-original-model)) | all; SMD per machine | forecasting at the 80% cut; 1 seed | 1, for anomaly detection |
| 3 | **Base:** the original model | all; SMD per machine | the 100% cut; 5 seeds | 2 |
| 4 | **Update, joint training,** after every data dump | all; SMD per machine | the 100% cut; 5 seeds | 2 |
| 5 | **The library's reference run** of TimesNet | all but Traffic | the library's own split and seed | nothing ([how to run it](../time-series-library.md#how-to-run-its-reference-test)) |

The very first run is run 3 on ETTh1, with the untuned starting settings: it measures the time per step and the size of a model, to replace the estimates in [compute and storage](../../../engineering/compute-and-storage.md).

### The machines used only for choices

Two choices need labeled anomalies: whether per-window normalization stays on, and how many masking passes a window gets.

- **Why not on the experiments' own test files:** those files judge every method later. A setting chosen on them would make every later result look better than it is.
- **Why not on reconstruction error:** with and without normalization, that error is measured on different scales, and a lower error doesn't mean better detection.
- **Which machines:** SMD has 28, and the experiments use the five whose normal behavior moves furthest from training. These are the next five in the same ranking ([measurements](../datasets/smd.md#measurements)) that have at least 5 anomalous stretches: 3-5, 2-9, 3-8, 2-3 and 1-1. Machine 2-8 is skipped, with a single stretch. The rule uses no model's score.
- **Its limit:** the choice rests on SMD, and is applied to PSM and SWaT too.

## What decides

Every rule is fixed before the first run.

| Decision | Rule |
|---|---|
| Per-window normalization in anomaly detection ([RD-0006](../../decisions/RD-0006-per-window-normalization.md)) | off, if the original model is really better without it on at least 3 of the 5 choice machines, each judged on 5 of 5 seeds; on otherwise. One choice for every anomaly-detection dataset and for both models |
| Room to improve, per anomaly-detection series | yes, if joint training after the last data dump is really better than the original model: a higher VUS-PR (volume under the surface, precision-recall version) on 5 of 5 seeds ([comparing](../protocol/comparing.md)). Without it, the series is reported as having no room, and its other experiments aren't run |
| Number of masking passes ([models](../models.md#the-masked-autoencoder)) | 5 stays, unless on at least 3 of the 5 choice machines the average VUS-PR with 5 and with 30 passes differs by more than the standard deviation over the seeds; then 30 |
| Number of cuts in the final forecasting comparisons | 3, unless the measured time shows that the plan doesn't fit the budget ([rolling origin](../protocol/rolling-origin.md#cost)) |

In forecasting there is no such gate: the two scores are references, and every dataset continues.

## Results

None yet.
