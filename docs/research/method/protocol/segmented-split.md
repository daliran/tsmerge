# Segmented split

**In one sentence:** the series is cut in time order into a base segment, a sequence of task segments and a final test block, each segment keeping its last part held out, so that every method trains, chooses its settings and is tested on exactly the same data.

- **Status:** chosen for the protocol.
- **Builds on:** [splitting](../../knowledge/time-series/data-preparation/splitting.md), [windows](../../knowledge/time-series/data-preparation/windows.md), [continual learning](../../knowledge/learning/continual-learning/continual-learning.md), [transfer matrix](../../knowledge/learning/continual-learning/transfer-matrix.md).
- **Related:** how each dataset is cut ([segment sizes](segment-sizes.md)), one cut or several ([rolling origin](rolling-origin.md)), which data the scaler learns from ([scaling](scaling.md)).

## Why segments

The benchmark split (train, validation, test) fits one question: train once, then predict what comes next.

This work asks how to keep a model up to date as data arrive in data dumps. The data must then come as a sequence of periods, and every method must see the same periods. Segments give both.

In the words of the [research questions](../research-questions.md#the-setting), the base segment is the data the original model is trained on, and each task segment is one data dump.

## The layout

![Three ways to split one series in time order: A, the benchmark's single split into train, validation and test; B, the segmented split, a base segment and three task segments each ending in a held-out validation tail, then a test block; C, the same with a test tail added to every segment](assets/segmented-split.png)

The figure shows three layouts:

- **A, one split:** train, validation, test, as in the benchmark.
- **B, the segmented split:**
  1. **the base segment,** for the original model;
  2. **the task segments,** one per data dump, in time order;
  3. **a validation tail** at the end of every segment, e.g. its last 10%: it chooses settings and stops training ([three roles of data](../../knowledge/evaluation/model-selection.md#three-roles-of-data)), and is never trained on;
  4. **the test block** at the end, e.g. the last 20% of the series.
- **C, B with a test tail** after every validation tail, e.g. another 10%, used only to measure, never for a choice.

### Which layout is used where

| Context | Layout | Why |
|---|---|---|
| Forecasting | **C** | Most scenarios are judged on all the data seen so far, so every model is scored, after every update, on every past data dump. The validation tails can't serve: they were used to choose settings, and to tune task arithmetic's weights, so scoring on them would flatter task arithmetic ([why choosing on test is optimistic](../../knowledge/evaluation/model-selection.md#why-choosing-on-test-is-optimistic)). The test tails were never used for a choice |
| Anomaly detection | **B** | Only the test file has labels, so a test tail cut from the training file could measure reconstruction, not detection. The segments cut the training file with validation tails only, and the test file is the test block: the only place a detector is scored |
| The reference run of the Time-Series-Library | **A** | It reproduces published numbers, so it uses the benchmark's own split ([the library's doc](../time-series-library.md)) |

**Why not A for the experiments:** it has a single training period. There is no sequence of data dumps to update the model with, no task vectors to add, and no earlier period to measure forgetting on.

**A consequence for anomaly detection:** every goal is measured on the same test file, after each update. Nothing is chosen on it, so scoring it after every update leaks nothing; but "all the data seen so far" and "the data that arrives next" can't be told apart there. This holds for every method, so the comparison stays fair.

### Test tails belong to the experiment

The constraints of a scenario apply to the plant, not to the experiment. Where the plant keeps no old data, the methods can't train on past data dumps or tune on their validation tails, but the experiment keeps every test tail to measure the results. Without them, "all the data seen so far" couldn't be judged.

### Two rules

- **Split first, then cut windows:** no training window reaches into a held-out part ([splitting](../../knowledge/time-series/data-preparation/splitting.md#the-rule-not-to-break)).
- **Learn statistics on training data only** ([scaling](scaling.md)).

## Who trains on what

Every [method](../update-methods.md) uses the same parts; only the order and the grouping change.

| Method | Trains on | Chooses settings on |
|---|---|---|
| Original model | the base segment | its validation tail |
| Sequential fine-tuning | each task segment in turn, from the previous model | each task's validation tail for its fine-tuning; for the penalty of L2-SP and EWC, all the tails it keeps |
| Task arithmetic | each task segment separately, from the original model; the task vectors are then added | each task's tail for its fine-tuning; all the tails together for the weights |
| Joint training | all segments at once | all the tails together |
| Windowed fine-tuning | the last few task segments, pooled, from the original model | their validation tails |
| Running-average fine-tuning | each task segment in turn, from the running average of the models so far | each task's validation tail; the averaging weight on all the tails it keeps |
| Experience replay | each task segment in turn, from the previous model, mixed with windows from earlier segments kept in a buffer | each task's validation tail |
| Specialists and router | like task arithmetic, keeping one task vector per operating mode | each task's validation tail |

All the tails together are the fair validation set for a model meant to serve every period: they hold the same share of each one.

In scenarios where the plant keeps less data, choices use only the validation tails of the data dumps it keeps ([scenarios](../scenarios.md)).

## What each evaluation answers

- **"Does it predict what comes next?"** Every method is scored on the test block, after the last data dump; in anomaly detection, the test file.
- **"Does it still work on every period it learned?"** In forecasting, every method is scored on every segment's test tail, after each data dump. The scores form the [transfer matrix](../../knowledge/learning/continual-learning/transfer-matrix.md#reading-the-matrix), which shows forgetting.

## Settings

| Setting | Value |
|---|---|
| Layout | C for forecasting, B for anomaly detection |
| Validation tail, test tail, test block | 10%, 10% and 20% by default; per dataset in [segment sizes](segment-sizes.md) |
| Test tails | evaluation data, kept by the experiment in every scenario |
| A gap after the base segment | none by default; training the original model on only the first part of its segment, to make the periods more distinct, is a possible variant |

## Key points

- **One set of parts for every method:** a base segment, task segments and a test block, in time order.
- **Held out means held out:** validation tails are never trained on, and windows stay inside their part.
- **Two questions:** the test block answers "what comes next"; scores on every segment answer "still works on what it learned".
- **Layout C for forecasting** measures forgetting on data no choice was made on, so task arithmetic gets no head start; **layout B for anomaly detection,** where only the test file has labels; **layout A** only for the library's reference run.
