# Raw data against task vectors

**In one sentence:** at the scale of this work, keeping the raw data usually takes less space than keeping the task vectors, so saving storage is not a reason to choose task arithmetic here.

- **Why it matters:** "keep small models instead of the data" is a natural argument for task arithmetic. It has to be checked before it is made.
- **Builds on:** the [segment sizes](protocol/segment-sizes.md), the [models](models.md), the constraints in the [research questions](research-questions.md#the-constraints).

## The numbers

The raw data are the base segment and every data dump, at the default sizes. The task vectors are one per data dump, for the masked autoencoder at its starting size. Every number takes 4 bytes.

| Dataset | Raw data | Task vectors | Smaller |
|---|---|---|---|
| ETTh1, ETTh2 | 0.3 MB | 31 MB | raw data, about 100 times |
| Weather | 2.5 MB | 14 MB | raw data, about 6 times |
| Exchange rate | 0.15 MB | 28 MB | raw data, about 190 times |
| Traffic | 37 MB | 60 MB | raw data, about 1.6 times |
| PSM (Pooled Server Metrics) | 13 MB | 28 MB | raw data, about 2 times |
| SMD (Server Machine Dataset), machine 3-11 | 3 MB | 18 MB | raw data, about 6 times |
| SWaT (Secure Water Treatment) | 58 MB | 13 MB | **task vectors, about 4 times** |

**Why:** a task vector is as large as the model, about 0.7 million numbers, however little data it was learned from. It saves space only when a data dump holds more numbers than the model has weights. For ETTh1, with 7 channels, that takes about 100,000 rows, more than 11 years of hourly data; one data dump is a month, 720 rows. SWaT, with one row a second, passes that point.

**TimesNet** gives the same picture: 2 to 19 MB per model ([compute and storage](../../engineering/compute-and-storage.md#storage)).

## What this work can't claim

That task arithmetic saves storage, except where data arrive as fast as SWaT's, or where the model is much smaller than a data dump.

## What can still speak for it

Each is tested in a scenario, not assumed:

| Reason | Where it is tested |
|---|---|
| **Data may not be kept,** by a rule or a contract, whatever its size | [no old data kept](scenarios.md#no-old-data-kept) |
| **Retraining costs more** than one fine-tuning and a sum | [all data kept](scenarios.md#all-data-kept-retraining-allowed), with and without retraining |
| **An update can be undone** by removing its task vector | [a faulty data dump](scenarios.md#a-faulty-data-dump) |
| **The past can be reweighted** without training again | [only recent data kept](scenarios.md#only-recent-data-kept) |

## What it changes in the protocol

A replay buffer as large as the task vectors would hold all the old data on every dataset except SWaT, so it would no longer be a small sample. The buffer therefore holds a fixed share of the old windows ([the limits in numbers](scenarios.md#the-limits-in-numbers)), and the bytes of both are reported with the results ([cost](protocol/metrics.md#cost)).
