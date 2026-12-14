# RD-0004 — A second architecture: TimesNet

- **Status:** proposed
- **Date:** 2026-12-14
- **Decided by:** the author

## Problem

With one architecture, every answer may hold for that model only (sub-question 10 of the [research questions](../method/research-questions.md#the-sub-questions)). The main model is a [masked autoencoder](../knowledge/models/masked-autoencoder.md) on a transformer.

## Options

- **One architecture:** no cost; the doubt stays.
- **A second architecture on the key experiments** (sub-questions 1, 2 and 4): about 1.5 to 2 times their compute.
- **A pretrained foundation model as the original model:** closest to how task arithmetic is used on images, but a project of its own.

For the second, the candidates were:

| Candidate | Why or why not |
|---|---|
| **TimesNet** | convolutional, so a different family; both tasks; published settings in the Time-Series-Library |
| DLinear | linear: too simple for questions about weights; a cheap control at most |
| A convolutional autoencoder | no reference implementation, so we would tune it ourselves |
| PatchTST, iTransformer | transformers, the same family as the main model |
| Recurrent models (LSTM, long short-term memory; SegRNN) | weaker for anomaly detection |

## Decision

A second architecture, **TimesNet** ([wu2023timesnet](../literature/wu2023timesnet.md)), with its published settings, so its results don't depend on our tuning ([time-series-library.md](../method/time-series-library.md)). DLinear only if it costs almost nothing; a foundation model stays a possible extension.

## Consequences

- The key experiments run once per architecture.
- Forms of task arithmetic that need a layer TimesNet lacks are left out ([RD-0003](RD-0003-update-methods.md)).
