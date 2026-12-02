# Sequential fine-tuning

**In one sentence:** sequential fine-tuning is the simplest continual strategy: when a new chunk of data arrives, keep training the current model on that chunk only, then do the same with the next; it is cheap and keeps learning, but it forgets earlier chunks, which makes it the lower reference every other strategy must beat.

- **Builds on:** [Training neural networks](../training-neural-networks.md), [Pretraining and fine-tuning](../pretraining-and-fine-tuning.md), [Continual learning](continual-learning.md), [Forgetting](forgetting.md).
- **Used by:** [Replay](replay.md), [Regularization](regularization.md), [Continual learning in time series](../../time-series/learning/continual-learning-in-time-series.md), the [method](../../../method/README.md).

## The idea

A model is trained on chunk 1. Chunk 2 arrives. The most obvious thing to do is what [fine-tuning](../pretraining-and-fine-tuning.md) always does: start from the current weights and train on the new data. Then again for chunk 3, and so on.

In one formula, with $\theta_t$ the model after chunk $t$ and $D_t$ the data of chunk $t$ ([tang2025merging](../../../literature/tang2025merging.md), Eq. 33, p. 32):

$$\theta_t = \mathrm{FineTune}(\theta_{t-1}, D_t)$$

- **Inputs:** the previous model and the new chunk's data, nothing else.
- **Output:** the next model, which replaces the previous one.

Papers call it by several names: fine-tuning, continual fine-tuning, naive or plain sequential training, or the "single" model ([De Lange et al., 2021][delange], p. 7; [lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), p. 6). It is the bottom row of the [families of methods](continual-learning.md#the-families-of-methods): it carries nothing from one chunk to the next except the weights themselves.

Examples:

- **Images:** a classifier of animals is fine-tuned on new photos of cars, then on plants.
- **Text:** a language model is trained each month on that month's news.
- **Time series:** a forecaster is fine-tuned each week on the latest week of sensor readings.

## What it gains

| Advantage | Why |
|---|---|
| **Cheap** | each update trains on one chunk only; the total cost grows with the number of chunks, not with its square as retraining on everything does ([joint training](../joint-training.md#why-it-isnt-always-used)) |
| **Needs only the new data** | nothing old is stored, so no storage and no privacy problem with old data |
| **Keeps learning** | every weight is free to move, so each new chunk is learned as well as the model can learn it: full plasticity |
| **One model** | the same size as at the start, and as fast to run |
| **Starts from what it knows** | each chunk starts from weights that already solved related chunks, which can make it faster to learn than from scratch |

## What it loses

The loss on the new chunk says nothing about the old ones, so training moves the weights to wherever the new chunk is solved, even if that undoes the old ones: [forgetting](forgetting.md). In the words of one survey, it "greedily trains each task without considering previous task performance, hence introducing catastrophic forgetting, and representing the minimum desired performance" ([De Lange et al., 2021][delange], p. 7).

Another paper states the cause precisely: fine-tuning "degrades performance on previously learned tasks because the shared parameters change without new guidance for the original task-specific prediction parameters" ([Li and Hoiem, 2017][lwf], p. 1).

### A worked example

A model learns 4 tasks in sequence. Its test accuracy (%) on each task, just after learning it and at the end, from the toy in the figure below:

| Task | Just after learning it | At the end | Change |
|---|---|---|---|
| 1 | 99.1 | 74.1 | −25.0 |
| 2 | 98.5 | 71.0 | −27.5 |
| 3 | 98.4 | 70.3 | −28.1 |
| 4 | 98.5 | 98.5 | (just learned) |

- **Plasticity is intact:** every task reaches about 98–99% when it is learned.
- **Average accuracy at the end (ACC):** $(74.1 + 71.0 + 70.3 + 98.5) / 4 = 78.5\%$.
- **Backward transfer (BWT):** $(-25.0 - 27.5 - 28.1) / 3 = -26.9$ points (the figure's code gets −26.8 from unrounded values). Each old task lost about a quarter of its accuracy.
- **Joint training** on the same four tasks reaches 98.6% on average ([transfer matrix](transfer-matrix.md) explains ACC and BWT).

## Why it is the lower reference

Every continual strategy is sequential fine-tuning plus something that protects the past: a store of old examples ([replay](replay.md)), a penalty on changing important weights ([regularization](regularization.md)), weights set aside per task ([parameter isolation](parameter-isolation.md)), or a combination of models ([continual merging](model-merging/continual-merging.md)).

So it marks how much is lost when nothing is done: "a lower bound" ([van de Ven and Tolias, 2019][three], p. 6), with [joint training](../joint-training.md) as the upper one. The distance between the two is the [headroom](headroom.md) a strategy can recover.

It is not always a weak baseline:

- **With related tasks and a strong pre-trained start** it can be hard to beat. On image tasks with CLIP (Contrastive Language-Image Pre-training) models, continual fine-tuning on 8 tasks scored 79.8%, 82.9% and 90.0% for three model sizes, higher than a continual merging method's 75.5%, 81.8% and 87.0% ([tang2025merging](../../../literature/tang2025merging.md), Table 6, p. 36).
- **It costs more time than merging:** 20–30 minutes of fine-tuning per task, against a few seconds to merge ([tang2025merging](../../../literature/tang2025merging.md), pp. 36–37).

## A computed example

![Left: test accuracy of four tasks along training in sequence, 1500 steps each. Each task climbs to about 98–99% while it is trained, then declines while the later tasks are trained: task 1 ends at 74%, task 2 at 71%, task 3 at 70%, task 4 at 99%. Joint training on all four reaches 99% on average. Right: forgetting (old tasks' average drop) against how well each new task is learned, for knobs applied after the first task. Plain fine-tuning (learning rate 0.1, 1500 steps): new tasks 98%, drop 27 points, average accuracy 78. Learning rate 0.03 or 500 steps: 97%, drop 23, average 80. Learning rate 0.01 or 150 steps: 84–85%, drop 9–10, average 81. Learning rate 0.003 or 50 steps: 59–60%, drop 2, average 68–69. Frozen shared layer: new tasks 67%, drop 0, average 75](assets/seqft-toy.png)

A small network with one shared layer and one output per task learns four tasks on points of a plane (each task: is the point inside a band, tilted differently per task), five seeds:

- **Left, forgetting is gradual:** each old task declines while the later ones are learned. Task 1 goes from 99% to 84% while task 2 is learned, then on down to 74%: the more new learning after a task, the more it loses.
- **Right, the knobs trade one for the other:** smaller learning rates and fewer steps on the later tasks forget less, but learn the new tasks less well. In this toy, the best average accuracy (81%) comes from the middle of the curve, not from either end.
- **Freezing the shared layer** after the first task forgets nothing at all (drop 0), but each new task must make do with features learned for the first: 67% on average.

## Variants

The variants all turn the same knob: how far the weights may move away from the old solution. The [plasticity](plasticity.md#the-stabilityplasticity-trade-off) doc describes the trade-off in general.

| Variant | What it changes | Effect |
|---|---|---|
| **Smaller learning rate** | each step moves the weights less | "A low learning rate is typically used to prevent large drift" in the shared weights ([Li and Hoiem, 2017][lwf], p. 1); less forgetting, slower learning |
| **Fewer steps or passes** | less training per chunk | less forgetting, new chunk learned less |
| **Freezing part of the model** | only the last layers, or only a new output layer, are trained ([parameter-efficient fine-tuning](../parameter-efficient-fine-tuning.md)) | the frozen part can't forget; the new task is learned only as well as the frozen features allow |
| **A new output per task** | each task keeps its own output layer, frozen afterwards | protects the outputs but not the shared layers below them, which still drift |

Published results show the same pattern:

- **More passes per task, more forgetting:** on MNIST Rotations (handwritten digits, each task rotated by a fixed angle), a single model trained in sequence reaches ACC 0.53 and BWT −0.08 with one pass per task, but 0.43 and −0.40 with five passes, while the same model on shuffled data improves from 0.83 to 0.89 ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), Table 3, p. 7). "Multiple training passe[s] exacerbate the catastrophic forgetting problem" ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), p. 7). (MNIST: the Modified National Institute of Standards and Technology database of handwritten digits.)
- **Freezing loses on the new task:** extracting features from a frozen network "typically underperforms on the new task because the shared parameters fail to represent some information that is discriminative for the new task" ([Li and Hoiem, 2017][lwf], p. 1). Freezing the convolutional layers and fine-tuning only the top ones, a compromise, "still degrades performance on the new task" ([Li and Hoiem, 2017][lwf], p. 1).
- **A smaller model forgets more:** with fewer units per layer, fine-tuning's initial accuracies are similar, "yet the level of forgetting is much more severe, due to the limited model capacity to learn new tasks" ([De Lange et al., 2021][delange], p. 9).

## In published results

![Left: average accuracy on MNIST Rotations with 1, 2 and 5 passes per task. Shuffled together: 83, 87, 89. In sequence: 53 (BWT −8), 49 (BWT −25), 43 (BWT −40). Right: average accuracy of image tasks with CLIP models against the number of tasks (8, 14, 20). One fine-tuned model per task stays at 89–94%. One model fine-tuned in sequence: ViT-B/32 79.8, 67.4, 62.6; ViT-B/16 82.9, 72.2, 68.2; ViT-L/14 90.0, 70.9, 77.7](assets/seqft-published.png)

- **Left** ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), Table 3, p. 7): the same model and data; only the order differs. Shuffled, more training helps; in sequence, more training hurts.
- **Right** ([tang2025merging](../../../literature/tang2025merging.md), Table 1, p. 7): one model fine-tuned on the tasks in sequence falls further below one model per task as tasks are added, from about 10 points behind with 8 tasks to over 20 with 20 tasks for the two smaller models. The larger model's 14-task value (70.9) is below its 20-task one (77.7); the sequential runs are single runs, so one value can be off.
- **Average forgetting:** on ten tasks from Tiny ImageNet, fine-tuning ends at 21.30% average accuracy with 26.90% average forgetting, against 55.70% for joint training ([De Lange et al., 2021][delange], p. 8; [forgetting](forgetting.md#how-large-it-is-in-practice)).

## Key points

- **Sequential fine-tuning:** train the current model on each new chunk, in order, starting from the previous weights; nothing else is kept.
- **Gains:** cheap, needs only the new data, one model, and full plasticity: every chunk is learned well when it arrives.
- **Loses:** earlier chunks, because nothing in the loss protects them; the more training after a chunk, the more of it is lost.
- **The lower reference:** every continual strategy adds something to it, and is judged by how much it improves on it.
- **Variants** (smaller learning rate, fewer steps, freezing) forget less by learning less; none removes the trade-off.

## Sources

- De Lange, M., et al. (2021), [A continual learning survey: Defying forgetting in classification tasks][delange], arXiv:1909.08383 (v3): the fine-tuning baseline (Section 6.1, p. 7), its results on Tiny ImageNet (p. 8), forgetting with a smaller model (Section 6.3, p. 9). Read on 2026-12-02.
- Li, Z., and Hoiem, D. (2017), [Learning without Forgetting][lwf], arXiv:1606.09282 (v3): fine-tuning, its low learning rate, feature extraction and fine-tuning only the top layers, and their drawbacks (Section 1, p. 1). Read on 2026-12-02.
- [lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md): the "single" baseline (Section 4.3, p. 6), the effect of the number of passes (Table 3, p. 7).
- van de Ven, G. M., and Tolias, A. S. (2019), [Three scenarios for continual learning][three], arXiv:1904.07734 (v1): fine-tuning in sequence as the lower bound (p. 6). Read on 2026-12-02.
- [tang2025merging](../../../literature/tang2025merging.md): the continual fine-tuning formula (Eq. 33, p. 32), its results against one model per task (Table 1, p. 7) and against continual merging (Table 6, p. 36), its run time (pp. 36–37).
- The toy figure and the worked example are computed for this doc (a small network on synthetic tasks, fixed seeds); they are illustrations, not published results.

[delange]: https://arxiv.org/abs/1909.08383
[lwf]: https://arxiv.org/abs/1606.09282
[three]: https://arxiv.org/abs/1904.07734
