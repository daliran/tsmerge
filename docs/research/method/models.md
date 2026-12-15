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
| Settings | tuned once per dataset, on the base segment's validation tail ([training](protocol/training.md#the-original-model)) | the library's published ones |
| One model per | dataset and task; for SMD, per machine | dataset and task; for SMD, per machine |

Neither model is shared across datasets or tasks: each dataset gets its own original model for forecasting, or for anomaly detection. SMD's five machines are five separate sequences, each with its own original model; results are given per machine and as their spread.

## What goes in and what comes out

Every model reads a window of the series with all its channels, after the scaler learned on the base segment ([scaling](protocol/scaling.md)) and the per-window normalization ([RD-0006](../decisions/RD-0006-per-window-normalization.md)).

| Task | Reads | Outputs |
|---|---|---|
| Forecasting | 96 steps × all channels | the next 24 steps × all channels |
| Anomaly detection | 100 steps × all channels | the same 100 steps, reconstructed; the error at each step becomes its anomaly score |

The window sizes and which windows are used where are in [windows](protocol/windows.md). Metrics on the outputs are in [metrics](protocol/metrics.md).

## The masked autoencoder

The same network does both tasks; only what it hides changes.

**Forecasting:**

1. The 96 input steps and 24 empty steps to predict form a window of 120, cut into 30 patches of 4 steps.
2. The last 6 patches, the 24 steps to predict, are always hidden.
3. The model fills them in, and that is the forecast.

**Anomaly detection:**

1. The window of 100 steps is cut into 20 patches of 5.
2. In training, 80% of the patches are hidden at random, and the model learns to fill them in from the rest.
3. To score, each window is passed several times with different random masks; a step's score is its reconstruction error when it was hidden, averaged over the passes and over the windows that contain it.

**Still to set with the first runs:** how many passes each window gets in anomaly detection, so that every patch is hidden at least once.

## TimesNet

The library's code, used unchanged, with one possible exception: if anomaly detection runs without per-window normalization, TimesNet's normalization steps are removed ([RD-0006](../decisions/RD-0006-per-window-normalization.md)). Its training loop and evaluation are replaced by this work's protocol ([time-series-library.md](time-series-library.md)).

**Forecasting:** it reads the 96 input steps and outputs the next 24 directly. Its published settings:

| Dataset | Layers | Width | Periods used |
|---|---|---|---|
| ETTh1, ETTh2 | 2 | 16 | the 5 strongest |
| Weather | 2 | 32 | the 5 strongest |
| Exchange rate | 2 | 64 | the 5 strongest |
| Traffic | 2 | 512 | the 5 strongest |

The published scripts predict at least 96 steps; here the horizon is 24 and every other setting stays as published.

**Anomaly detection:** it reconstructs the whole window of 100 steps, with nothing hidden; a step's score is its reconstruction error, averaged over the windows that contain it. Published settings on PSM: 2 layers, width 64, the 3 strongest periods; each anomaly-detection dataset has its own script.

## Which weights make a task vector

A task vector is the difference between the fine-tuned weights and the original model's ([task arithmetic](../knowledge/learning/continual-learning/model-merging/task-arithmetic.md)). Here:

- **Every trainable weight is fine-tuned,** in both models, so every one is part of the task vector: layers, normalization layers and biases alike.
- **Per-window normalization has no weights,** so it isn't part of it.
- **The weights come in different shapes,** which matters for the forms of task arithmetic that work on matrices ([update methods](update-methods.md#task-arithmetic)):

| Model | Weights that are matrices | Other weights |
|---|---|---|
| Masked autoencoder | the attention and feed-forward layers, the patch embedding, the output layer | biases, normalization layers |
| TimesNet | the output layer, and in forecasting the layer that stretches the input to the forecast length | the input embedding, a one-dimensional convolution; the two-dimensional convolution kernels; biases, normalization layers |

TSV and OPCM act on matrices, one weight matrix at a time. The other weights get plain task arithmetic, as the TSV paper does for its non-matrix layers ([gargiulo2025task](../literature/gargiulo2025task.md)). TimesNet's main layers are convolutions, so for it these two forms change only a small part of the model; this is reported when the forms are compared.
