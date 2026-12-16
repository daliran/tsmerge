# Windows

**In one sentence:** a forecaster reads 96 steps and predicts the next 24, a detector reconstructs windows of 100 steps; training windows stay inside their part, starting at every step in forecasting and every 10 in anomaly detection, and an evaluation window counts if the steps it is scored on lie in a held-out tail.

- **Status:** chosen for the protocol.
- **Builds on:** [windows](../../knowledge/time-series/data-preparation/windows.md), [splitting](../../knowledge/time-series/data-preparation/splitting.md#the-rule-not-to-break), the [segmented split](segmented-split.md), the [segment sizes](segment-sizes.md).

## The sizes

| Task | The model reads | It predicts or scores | Why |
|---|---|---|---|
| Forecasting | 96 steps | the next 24 | 96 is the usual benchmark input; 24 is a day ahead for hourly data, and short enough to fit in a data dump's tails |
| Anomaly detection | 100 steps | the same 100, reconstructed | the window length of the Time-Series-Library's anomaly-detection scripts |

The same sizes serve every dataset, so results differ by the data and the method, not by the window.

## Which windows are used where

![One data dump in time order: its training part, its validation tail and its test tail. Above it, a training window, 96 input steps and 24 predicted steps, all inside the training part; and an evaluation window whose 24 predicted steps lie in the test tail, while its 96 input steps reach back into the validation tail and the training part](assets/windows.png)

**Training windows** stay entirely inside the training part, input and predicted steps alike. Nothing held out is ever trained on.

- **In forecasting,** a window can start at every step (stride 1).
- **In anomaly detection,** a window starts every 10 steps (stride 10), in training and for the validation error that stops it ([why](#why-stride-10-in-anomaly-detection)).
- In forecasting, the first 119 steps of a part can only be input, so a part of $n$ rows gives $n - 119$ windows: 457 for the 576-row training part of one ETTh1 data dump.

**Evaluation windows** count if their **predicted steps** lie in the tail being scored. Their 96 input steps may come from just before the tail: at prediction time the past is known, so only the steps being predicted need to be held out.

- A 72-row tail then gives 72 − 24 + 1 = 49 windows; Exchange rate's 36-row tails give 13.
- Without this rule, a tail shorter than a whole window, 120 steps, would give none ([the limit to check](segment-sizes.md#a-limit-to-check)).

**In anomaly detection, scoring** uses windows that start at every step, and each step gets one score: the average of the reconstruction errors of the windows that contain it.

## Why stride 10 in anomaly detection

Two windows of 100 steps that start one step apart share 99 of them: training on both costs twice as much and teaches almost nothing new ([stride](../../knowledge/time-series/data-preparation/windows.md#stride-s)).

| Training stride | Windows in one SMD data dump (2,592 training rows) | Compute, against stride 1 |
|---|---|---|
| 1 | 2,493 | the same |
| **10** | **250** | **about a tenth** |
| 50 | 50: less than one batch of 64 | about a fiftieth |

Stride 10 keeps several batches even in the smallest data dump, and every step is still seen in about 10 windows. Forecasting keeps stride 1: its data dumps are short, and would be left with too few windows.

## For the masked autoencoder

The window is cut into patches ([masked autoencoder](../../knowledge/models/masked-autoencoder.md)):

- **Forecasting:** 96 + 24 = 120 steps, in patches of 4: 30 patches, of which the last 6 (the 24 predicted steps) are hidden.
- **Anomaly detection:** 100 steps, in patches of 5: 20 patches, a random share of them hidden during training.

TimesNet takes the same windows, with its own internal structure ([RD-0004](../../decisions/RD-0004-second-architecture.md)).
