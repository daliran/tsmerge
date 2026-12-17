# Models

The two architectures this work uses: what each one reads and outputs, how it forecasts and detects anomalies, which of its weights make a task vector, and how it is set up.

- **How a masked autoencoder works** in general is in the [knowledge base](../knowledge/models/masked-autoencoder.md), and TimesNet in [forecasting models](../knowledge/time-series/models/forecasting-models.md); this doc doesn't repeat them.
- **Why two architectures, and why TimesNet,** is [RD-0004](../decisions/RD-0004-second-architecture.md).

## At a glance

| | Masked autoencoder | TimesNet |
|---|---|---|
| Role | the main model: every experiment | the second architecture: the key experiments again ([experiment plan](experiment-plan.md#8-the-second-architecture)) |
| Family | transformer | convolutional |
| Built by | this work, from its description in the knowledge base | the Time-Series-Library, at commit `4e938a17` ([time-series-library.md](time-series-library.md)) |
| Settings | tuned once per dataset, on the base segment's validation tail ([training](protocol/training.md#the-original-model)) | the library's published ones; the number of epochs is this work's ([training](protocol/training.md#timesnet)) |
| One model per | dataset and task; for SMD, per machine | dataset and task; for SMD, per machine |

Neither model is shared across datasets or tasks: each dataset gets its own original model for forecasting, or for anomaly detection. SMD's five machines are five separate sequences, each with its own original model; results are given per machine and as their spread.

## What goes in and what comes out

Every model reads a window of the series with all its channels, after the scaler learned on the base segment, the compression of very large values ([scaling](protocol/scaling.md)) and the per-window normalization ([RD-0006](../decisions/RD-0006-per-window-normalization.md)). The mean and standard deviation of a window come from its 96 input steps in forecasting, never from the steps to predict, and from all its 100 steps in anomaly detection.

| Task | Reads | Outputs |
|---|---|---|
| Forecasting | 96 steps × all channels | the next 24 steps × all channels |
| Anomaly detection | 100 steps × all channels | the same 100 steps, reconstructed; the error at each step becomes its anomaly score |

The window sizes and which windows are used where are in [windows](protocol/windows.md). Metrics on the outputs are in [metrics](protocol/metrics.md).

## The masked autoencoder

The same network does both tasks; only what it hides changes.

**The parts its settings don't say:**

- a patch holds its steps for all the channels together, so the model mixes channels;
- the feed-forward layers are 4 times as wide as the model, with dropout 0.1;
- the position of each patch is a learned vector, one set for the encoder and one for the decoder;
- the training error is the mean squared error on the hidden patches only;
- in anomaly detection, the validation error that stops the training uses the same hidden patches at every epoch, fixed by the evaluation seed.

**Forecasting:**

1. The 96 input steps and 24 empty steps to predict form a window of 120, cut into 30 patches of 4 steps.
2. The last 6 patches, the 24 steps to predict, are always hidden.
3. The model fills them in, and that is the forecast.

**Anomaly detection:**

1. The window of 100 steps is cut into 20 patches of 5.
2. In training, 80% of the patches are hidden at random, and the model learns to fill them in from the rest.
3. To score, each window is passed 5 times with different random masks; a step's score is its reconstruction error when it was hidden, averaged over the passes and over the windows that contain it.

**Why 5 passes:**

- Scoring windows start at every step, so most steps are in 100 windows, and each pass hides a step 80% of the time. Five passes already give about 400 errors per step.
- Only the steps at the two ends of a file are in few windows. With 5 passes, the chance that a step in a single window is never hidden is 0.03%; such a step takes the score of its nearest neighbor.
- The choice is checked once against 30 passes, on SMD machines that no experiment uses ([e0001](experiments/e0001-references-and-headroom.md#the-machines-used-only-for-choices)).

## TimesNet

The library's code, used unchanged. If anomaly detection runs without per-window normalization ([RD-0006](../decisions/RD-0006-per-window-normalization.md)), a version without those steps is written in this work's own code, and the copied files stay as they are. Its training loop and evaluation are replaced by this work's protocol ([time-series-library.md](time-series-library.md)).

**Forecasting:** it reads the 96 input steps and outputs the next 24 directly. Its published settings:

| Dataset | Layers | Width | Inner width of a block | Periods used |
|---|---|---|---|---|
| ETTh1 | 2 | 16 | 32 | the 5 strongest |
| ETTh2 | 2 | 32 | 32 | the 5 strongest |
| Weather | 2 | 32 | 32 | the 5 strongest |
| Exchange rate | 2 | 64 | 64 | the 5 strongest |

The published scripts predict at least 96 steps; here the horizon is 24, with the settings published for 96.

**In both tasks:** each block uses 6 kernel sizes, the library's default, and no calendar features are given, because the masked autoencoder gets none and the dates of two copies are invented. The published forecasting runs do use them, so this is a difference from the published setup.

**Anomaly detection:** it reconstructs the whole window of 100 steps, with nothing hidden; a step's score is its reconstruction error, averaged over the windows that contain it. Its published settings:

| Dataset | Layers | Width | Periods used |
|---|---|---|---|
| PSM | 2 | 64 | the 3 strongest |
| SMD | 2 | 64 | the 5 strongest |
| SWaT | 2 | 64 | the 3 strongest |

The inner width is 64 too. SWaT's script tries eight combinations, 2 or 3 layers with width 8, 16, 32 or 64, and doesn't say which one is best. This work uses the one that matches PSM.

**Training:** the learning rate (10⁻⁴) and the batch size are the library's too; the number of epochs is this work's ([training](protocol/training.md#timesnet)).

### Why not on Traffic

TimesNet isn't run on Traffic:

- **It is too large there.** With the published width of 512 it has about 300 million weights, 1.2 GB per saved model, against 2 to 19 MB on the other datasets. Every data dump adds one such model.
- **Little is lost.** Whether the answers depend on the architecture is still tested on four forecasting datasets, and Traffic is the one that drifts the least ([datasets](datasets/README.md#index)).
- **A smaller width** would fit, but would no longer be the published model.

### Its output depends on the batch

TimesNet picks the strongest periods from the average over the whole batch, so the same window can get a slightly different output in another batch. Every evaluation therefore uses the same batches: windows in time order, 128 at a time.

## Which weights make a task vector

A task vector is the difference between the fine-tuned weights and the original model's ([task arithmetic](../knowledge/learning/continual-learning/model-merging/task-arithmetic.md)). Here:

- **Every trainable weight is fine-tuned,** in both models, so every one is part of the task vector: layers, normalization layers and biases alike.
- **Per-window normalization has no weights,** so it isn't part of it.
- **The weights come in different shapes,** which matters for the forms of task arithmetic that work on matrices ([update methods](update-methods.md#task-arithmetic)):

| Model | Weights that are matrices | Other weights |
|---|---|---|
| Masked autoencoder | the attention and feed-forward layers, the patch embedding, the output layer | biases, normalization layers |
| TimesNet | the output layer, and in forecasting the layer that stretches the input to the forecast length | the input embedding, a one-dimensional convolution; the two-dimensional convolution kernels; biases, normalization layers |

TSV (Task Singular Vectors) and OPCM (Orthogonal Projection-based Continual Merging) act on matrices, one weight matrix at a time. In TSV the other weights get plain task arithmetic, as in its paper ([gargiulo2025task](../literature/gargiulo2025task.md)); in OPCM they are averaged, as in its own ([tang2025merging](../literature/tang2025merging.md)). TimesNet's main layers are convolutions, so for it these two forms change only a small part of the model; this is reported when the forms are compared.
