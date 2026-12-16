# RD-0004 — A second architecture: TimesNet

- **Status:** accepted
- **Date:** 2026-12-14
- **Decided by:** the author

## Context

The main model is a [masked autoencoder](../knowledge/models/masked-autoencoder.md) on a transformer: it learns by filling in hidden parts of a window, and the same network forecasts (hiding the future) or detects anomalies (hiding random parts). Task vectors are differences between its weights.

## Problem

Task vectors live in the weights, so how they look and combine may depend on the architecture. With one model only, every answer may hold for that model alone; sub-question 10 of the [research questions](../method/research-questions.md#the-sub-questions) asks exactly this. A second model tuned by us would add another doubt: whether a difference comes from the architecture or from our tuning.

## Options

- **A. One architecture.** No extra cost; the doubt stays, as a stated limitation.
- **B. A second architecture, on the key experiments** (sub-questions 1, 2 and 4). About twice the compute of all the main model's experiments ([compute](../../engineering/compute-and-storage.md)); shows whether the main findings depend on the model.
- **C. A pretrained time-series foundation model as the original model.** Closest to how task arithmetic is used on images, where the original model is large and pretrained; but large models and long runs make it a project of its own.

For B, the second model should be of another family than a transformer, handle both tasks, come with a public implementation and published settings, and be affordable:

| Candidate | Family | Verdict |
|---|---|---|
| **TimesNet** | convolutional, on the series folded by its periods | meets every criterion; published settings in the Time-Series-Library |
| DLinear | linear | too simple for questions about weights; a cheap control at most |
| A convolutional autoencoder | convolutional | no reference implementation, so we would tune it ourselves |
| PatchTST, iTransformer | transformer | the same family as the main model |
| Recurrent models (LSTM, long short-term memory; SegRNN) | recurrent | weaker for anomaly detection |

## Decision

**B, with TimesNet** ([wu2023timesnet](../literature/wu2023timesnet.md)), from the Time-Series-Library with its published settings, except the number of epochs ([training](../method/protocol/training.md#timesnet)), so its results don't depend on our tuning ([time-series-library.md](../method/time-series-library.md)). DLinear only if it costs almost nothing. C stays a possible extension.

## Consequences

- The key experiments run once per architecture, except on Traffic, where TimesNet is too large ([models](../method/models.md#why-not-on-traffic)).
- Forms of task arithmetic that need a layer TimesNet lacks are left out ([RD-0003](RD-0003-update-methods.md)).
- TimesNet normalizes each input window inside its model, which shaped the normalization choice ([RD-0006](RD-0006-per-window-normalization.md)).
