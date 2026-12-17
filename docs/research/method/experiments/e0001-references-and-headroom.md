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
| 5 | **Update, sequential fine-tuning and windowed fine-tuning** on the last 3 data dumps | anomaly detection; SMD per machine | 5 seeds | 3, 6 |
| 6 | **The learning-rate check** ([below](#the-fine-tuning-learning-rate)): fine-tuning on the first data dump with three learning rates; in forecasting it trains its own original models, since run 3 is at another cut | forecasting datasets; the five choice machines | forecasting at the 80% cut; 5 seeds | 1, 2 |
| 7 | **The library's reference run** of TimesNet | all but Traffic | the library's own split and seed | nothing ([how to run it](../time-series-library.md#how-to-run-its-reference-test)) |

**Before all of them,** a timing run: Base on ETTh1 with the untuned starting settings. It isn't part of this experiment, so it is launched under the plain name `timing` ([ED-0032](../../../engineering/decisions/ED-0032-experiment-ids.md)), and no result is read from it. It measures the time per step and the size of a model, to replace the estimates in [compute and storage](../../../engineering/compute-and-storage.md). It also settles [whether runs repeat exactly](../protocol/seeds.md#must-the-same-seed-give-exactly-the-same-result).

### The machines used only for choices

Two choices need labeled anomalies: whether per-window normalization stays on, and how many masking passes a window gets.

- **Why not on the experiments' own test files:** those files judge every method later. A setting chosen on them would make every later result look better than it is.
- **Why not on reconstruction error:** with and without normalization, that error is measured on different scales, and a lower error doesn't mean better detection.
- **Which machines:** SMD has 28, and the experiments use the five whose normal behavior moves furthest from training. These are the next five in the same ranking ([measurements](../datasets/smd.md#measurements)) that have at least 5 anomalous stretches: 3-5, 2-9, 3-8, 2-3 and 1-1. Machine 2-8 is skipped, with a single stretch. The rule uses no model's score.
- **Its limit:** the choice rests on SMD, and is applied to PSM and SWaT too.

### The fine-tuning learning rate

Every update method fine-tunes with a tenth of the original model's learning rate ([training](../protocol/training.md#every-fine-tuning-run)). That is a common starting point, not a measured choice, and it reaches every result.

- **The risk:** AdamW moves a weight by about the learning rate at each step, so a small rate times few steps limits how far a model can go. On SMD, a data dump allows at most about 200 steps, so about 0.001 per weight. If that is too little, every method stays close to the original model, and every comparison ends in "no clear difference" for that reason alone.
- **The check:** fine-tune the original model on its first data dump with a tenth, a third and the whole of its learning rate, and compare the error on that data dump's validation tail.
- **On which data:** the 80% cut in forecasting, where that data dump lies before every test tail and test block of the other cuts, and the choice machines in anomaly detection. So no test data is used.
- **Also reported, in every experiment:** the relative size of each task vector, and how many fine-tuning runs stop only at the last epoch allowed.

### Why joint training alone isn't enough

Joint training is often taken as the best any update method can reach. Under drift it isn't: it must fit the old behavior and the new one with one model, while a method that follows the recent data can do better on what comes next ([headroom](../../knowledge/learning/continual-learning/headroom.md), [joint training](../../knowledge/learning/joint-training.md)). The SMD machines were picked because they drift the most, which is where this matters most.

A gate on joint training alone could so drop a series where a recency method would have won. The other two references are cheap, and later experiments need them anyway. With three chances instead of one, luck lets a series through at most about 9% of the time instead of 3%, which costs only compute.

## What decides

Every rule is fixed before the first run.

| Decision | Rule |
|---|---|
| Per-window normalization in anomaly detection ([RD-0006](../../decisions/RD-0006-per-window-normalization.md)) | decided first, on the scores with 30 passes: off, if the original model is really better without it on at least 3 of the 5 choice machines, each judged on 5 of 5 seeds; on otherwise. One choice for every anomaly-detection dataset and for both models |
| Room to improve, per anomaly-detection series | yes, if after the last data dump joint training, windowed fine-tuning or sequential fine-tuning is really better than the original model: a higher VUS-PR (volume under the surface, precision-recall version) on 5 of 5 seeds ([comparing](../protocol/comparing.md)). If none is, the series is reported as "no room to improve shown by these three", and its other experiments aren't run. The series left out are named wherever the kept ones are discussed |
| Number of masking passes ([models](../models.md#the-masked-autoencoder)) | decided second, on the variant of normalization just chosen. For each choice machine: the average VUS-PR over the 5 seeds with 5 passes and with 30, and the standard deviation over the seeds with 5. If the two averages differ by more than that standard deviation on at least 3 of the 5 machines, 30 passes are used; otherwise 5 |
| The fine-tuning learning rate | one rule per task, for both models: the share of the original learning rate (a tenth, a third or the whole) with the lowest validation error, each series' error taken relative to the original model's and averaged over the series and seeds |
| Number of cuts in the final forecasting comparisons | 3, unless the measured time shows that the plan doesn't fit the budget ([rolling origin](../protocol/rolling-origin.md#cost)) |

In forecasting there is no such gate: the two scores are references, and every dataset continues.

## Results

None yet.
