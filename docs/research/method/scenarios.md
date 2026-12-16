# Scenarios

The plant of [the setting](research-questions.md#the-setting) can be run in different ways: some plants keep all their data, others delete it; some can afford to retrain the model from scratch, others can't. Each of these situations is a scenario.

Most scenarios look at the same runs, and a few need some of their own ([how experiments run](how-experiments-run.md#every-scenario-is-covered)). Each one asks: among the methods this plant could use, which works best? The answers, side by side, tell under which constraints task arithmetic is the right choice (sub-question 9 of the [research questions](research-questions.md#the-sub-questions)). Why these datasets: [RD-0005](../decisions/RD-0005-datasets.md).

## Ground rules

- **Everything is fixed before the experiments run:** the scenarios, their numbers, their datasets and their metrics. Choosing them after seeing the results would make it easy to favor a method. Two things depend on early results, which anomaly-detection datasets have room to improve and how many cuts the compute budget allows, but the rules that decide them are fixed now.
- **Every scenario is run for forecasting and for anomaly detection,** unless no dataset allows it.
- **Anomaly detection assumes no labels** for tuning, except in [labels for anomaly detection](#labels-for-anomaly-detection). It is always judged on the data that arrives next, since a detector is used on data it hasn't seen.
- **Keeping the original model, with no update at all, is always compared.** A method that doesn't beat it wasn't worth the update.
- **Every update is checked against the model before it,** in every scenario: this is the stable requirement of the setting.
- **The cost of every method is measured:** training time and memory.

## The methods

The methods, their forms and what each needs are in [update methods](update-methods.md). Each scenario lists the methods it allows.

## The datasets

Unless a scenario says otherwise, it uses every dataset of its task:

- **Forecasting:** ETTh1, ETTh2, Weather, Exchange rate, Traffic.
- **Anomaly detection:** PSM, SMD, SWaT. SWaT runs last ([the order of the datasets](experiment-plan.md#the-order-of-the-datasets)).

For anomaly detection, whether there is room to improve on the original model is checked first, on each dataset ([research questions](research-questions.md#the-sub-questions)), with the [headroom](../knowledge/learning/continual-learning/headroom.md) check: joint training is compared with the original model on the test file, by the rule for [when a difference is real](protocol/comparing.md). If joint training isn't really better, no update method can be, and the dataset is reported as having no room to improve.

## The scenarios at a glance

| Scenario | What the plant can do |
|---|---|
| [All data kept, retraining allowed](#all-data-kept-retraining-allowed) | Keep all its data, and retrain the model from scratch at every update |
| [All data kept, no retraining](#all-data-kept-no-retraining) | Keep all its data, but only fine-tune the model at each update |
| [Only recent data kept](#only-recent-data-kept) | Keep only the last few data dumps |
| [No old data kept](#no-old-data-kept) | Keep no data: each data dump is deleted after the update |
| [Conditions that come back](#conditions-that-come-back) | Keep all its data, and tell which operating mode each input comes from |
| [A faulty data dump](#a-faulty-data-dump) | Keep all its data, and undo one update when its data dump turns out to be faulty |
| [Little history at the start](#little-history-at-the-start) | Keep all its data, but only fine-tune; the original model was trained on little data |
| [Labels for anomaly detection](#labels-for-anomaly-detection) | Keep all its data, but only fine-tune; with no labels, or with a few anomalies labeled |

The first four scenarios cover the two limits that matter most: how much old data is kept, and whether an update may retrain from scratch. Each other scenario tests one more constraint of the setting. Combinations that add nothing are left out: retraining from scratch with no old data could only use the current data dump, and conditions that come back with the mode unknown would need a router that learns the mode, a research problem of its own.

## All data kept, retraining allowed

Everything is stored, and there is time to retrain from scratch at every update. Joint training is possible here, so it is the reference for every other scenario.

- **Judged on:** all the data seen so far.
- **Methods:** keeping the original model, joint training, windowed fine-tuning, sequential fine-tuning, running-average fine-tuning, experience replay, task arithmetic.
- **Task arithmetic:** joint training sees all the data together. Does task arithmetic match it, and what does it offer besides: a lower cost, or being able to undo an update?
- **Datasets:** all forecasting datasets; all anomaly-detection datasets.

## All data kept, no retraining

Everything is stored, but each update must be quick: there is no time to retrain from scratch, only to fine-tune.

- **Judged on:** all the data seen so far.
- **Methods:** keeping the original model, windowed fine-tuning, sequential fine-tuning, running-average fine-tuning, experience replay, task arithmetic; joint training for reference only, to show how much is lost.
- **Task arithmetic:** the natural alternative to joint training here: each update is one fine-tuning run, and the task vectors are combined without training. How close does it get, and at what cost?
- **Datasets:** all forecasting datasets; all anomaly-detection datasets.

## Only recent data kept

Only the last few data dumps are kept, and only the current behavior of the plant matters: a model that remembers old behavior may even be worse. In anomaly detection, a detector trained on old normal behavior raises false alarms once the normal behavior drifts.

- **Judged on:** the most recent data, and the data that arrives next.
- **Methods:** keeping the original model, windowed fine-tuning, sequential fine-tuning, running-average fine-tuning, experience replay from the recent data dumps, task arithmetic; joint training for reference only.
- **Task arithmetic:** recent task vectors can be weighted more and old ones dropped, following the present without retraining.
- **Datasets:** ETTh2, Weather and Exchange rate, the forecasting datasets that drift the most (ETTh1 and Traffic drift too little to have a present to follow); all anomaly-detection datasets.

## No old data kept

Each data dump is deleted after the update, because a rule or a contract forbids keeping it. Only models remain. Saving storage is not the reason: here the raw data usually take less space than the task vectors ([raw data against task vectors](data-against-task-vectors.md)).

- **Judged on:** all the data seen so far.
- **Methods:** keeping the original model, the newest task vector alone (a recency baseline), sequential fine-tuning, running-average fine-tuning, task arithmetic; joint training for reference only.
- **Task arithmetic:** the task vectors are the only memory of the past. How strongly each is added can only be tuned on the held-out part of the current data dump.
- **If not even the task vectors can be kept,** for example on a small device next to the machines, only the original model and the one in use remain, and task arithmetic becomes a [running merge](update-methods.md#task-arithmetic): its task vectors can no longer be reweighted or removed. Does it still offer anything over sequential fine-tuning?
- **If a small sample of old data may be kept,** experience replay becomes possible. Its buffer holds 10% of the old rows ([the limits in numbers](#the-limits-in-numbers)). The comparison asks which is worth more: a small sample of the old data, or the task vectors.
- **Datasets:** all forecasting datasets; all anomaly-detection datasets.

## Conditions that come back

The plant switches between known operating modes, such as summer and winter, and it is known which mode each input comes from.

- **Judged on:** all the data seen so far.
- **Methods:** keeping the original model, joint training, sequential fine-tuning, running-average fine-tuning, task arithmetic, specialists and router.
- **Task arithmetic:** is one merged model enough, or do specialists chosen by a router for each input work better?
- **The modes:** the four seasons, from each data dump's month (winter is December to February, and so on). For each input, the router picks the task vectors of data dumps from the same season, averaged if there are several, and the original model if that season hasn't been seen yet ([specialists](../knowledge/learning/continual-learning/parameter-isolation.md#specialists)).
- **Datasets:** ETTh1 and ETTh2, the only ones where a season comes back within the data. At the default cut, the base segment is the winter of 2016–17, the data dumps run from April 2017 to early March 2018, and the test block is March to June 2018, mostly spring: winter comes back in the last data dumps, and spring in the test block. Which seasons come back shifts with the cut ([rolling origin](protocol/rolling-origin.md)). Not Weather (one year, so no season comes back), Exchange rate (no cycle) or Traffic (its periods barely differ). No anomaly-detection dataset has known modes that come back, so this scenario is forecasting only.

## A faulty data dump

A data dump turns out to be corrupted after the model was updated with it, and its effect must be removed.

- **Judged on:** all the data seen so far, as if the faulty data dump had never been used.
- **Methods:** keeping the original model, joint training without the faulty data dump, task arithmetic with its task vector removed, and sequential fine-tuning, which can't undo a data dump and is there to show it.
- **Task arithmetic:** undoing an update is removing one task vector, with no retraining.
- **Datasets:** ETTh1 and Weather in forecasting, PSM in anomaly detection, all with injected faults; ETTh2, with its real fault, as an illustration. The other datasets would add runs without a new kind of fault.

**The injected faults.** The conclusions rest on these, since where the fault starts and ends is known exactly ([injected anomalies](../knowledge/time-series/evaluation/injected-anomalies.md)):

| | Forecasting: ETTh1, Weather | Anomaly detection: PSM |
|---|---|---|
| Which data dump | the middle one: the 6th of 11, the 3rd of 5 | the middle one: the 6th of 11 |
| Where | the two channels that change the most from one step to the next, in the base segment, after scaling | the same rule |
| What | one kind at a time: stuck at the last value before the data dump; an offset; added noise. Offset and noise at 0.5 and at 2 standard deviations | anomalies in 5% of the steps: single-step spikes and 30-minute level shifts. The detector learns them as normal data |
| How long | the whole data dump, held-out tails included | spread over the whole data dump, validation tail included |

- **When it is discovered:** after the last data dump. Until then the faulty validation tail is used like any other, as a plant would.
- **Scoring** never uses the faulty data dump's tails.

**ETTh2's real fault** is shown, but nothing is concluded from it. `MUFL` is stuck from April 19 to June 1, 2017, inside the first two data dumps at the default cut, so both their task vectors are removed. But `LULL` is stuck almost without a break from March 12 to May 15, and the base segment ends on April 6: the original model has already learned part of the fault, and removing task vectors can't undo that. It shows a limit of undoing an update: it reaches only as far back as the data dumps.

## Little history at the start

The plant is new: the original model was trained on little data, and most of what the model will know comes from the updates. Everything is stored, but each update may only fine-tune.

- **Judged on:** all the data seen so far.
- **Methods:** keeping the original model, sequential fine-tuning, running-average fine-tuning, experience replay, task arithmetic, including starting over from a new original model once enough data has arrived; joint training for reference only.
- **Task arithmetic:** the task vectors are measured from a weaker original model. Do they still combine well, and when does starting over pay off?
- **Datasets:** all forecasting datasets; all anomaly-detection datasets.

## Labels for anomaly detection

Anomaly detection only. The same plant is run twice: once with no labels, as in every other scenario, and once with a few anomalies labeled, for example by the plant's operators. Everything is stored, but each update may only fine-tune.

- **Judged on:** the data that arrives next.
- **Methods:** keeping the original model, sequential fine-tuning, running-average fine-tuning, task arithmetic; joint training for reference only. Each is tuned twice: without labels, on how well normal data is reconstructed; with labels, on how well the labeled anomalies are found. "How well" is the VUS-PR on the labeled part, the deciding metric ([metrics](protocol/metrics.md#anomaly-detection)). The tuning sets how strongly task vectors are added, or the method's own setting, and the detection threshold.
- **Task arithmetic:** what do a few labels change?
- **Datasets:** PSM, SMD's machine 1-6, and SWaT: the series whose labeled part holds at least 3 anomalous stretches.

  | Series | Anomalous stretches in the labeled 10% | In the whole test file |
  |---|---|---|
  | PSM | 12 | 72 |
  | SWaT | 8 | 35 |
  | SMD 1-6 | 3 | 30 |
  | SMD 3-9, 3-1 | 1 each | 4 each |
  | SMD 3-4 | 0 | 8 |
  | SMD 3-11 | 0 | 3 |

  One anomaly, or none, is too little to tune on. Extending the labeled part until it holds 3 would use up almost the whole file of machine 3-11, whose first anomaly comes after 74% of it.
- **Why not forecasting:** a forecaster's labels are the future values, which it always has.

## The limits in numbers

How each dataset is cut into the original model's data and the data dumps, and how large a data dump is, is set by the [segment sizes](protocol/segment-sizes.md). The limits each scenario adds:

- **"The last few data dumps"** means 3. It is also varied: 1, 3 and 6; on Weather and SWaT, which have 5 data dumps, 6 means all of them.
- **Models stored:** the original model plus one task vector per data dump; when not even the task vectors can be kept, only the original model and the one in use.
- **Models running at prediction time:** one, except in conditions that come back: one task vector per mode.
- **Fine-tuning:** the same budget for every method: the same maximum number of epochs and the same early-stopping rule ([training](protocol/training.md#every-fine-tuning-run)).
- **Experience replay:** half of each training batch comes from the buffer.
  - **What it holds:** from the base segment and from every old data dump, one stretch of consecutive training rows, at a random position, with 10% of that part's rows. A stretch is never shorter than one window (120 rows in forecasting, 100 in anomaly detection), so on short data dumps the real share is larger; it is reported.
  - **Why stretches of rows, not single windows:** windows overlap, so storing them one by one would store the same rows many times.
  - **Why 10%:** a buffer as large as the task vectors would hold all the old data almost everywhere ([raw data against task vectors](data-against-task-vectors.md)).
  - **In only recent data kept,** the buffer is the recent data dumps themselves, which the plant keeps anyway.
- **A few labels,** for anomaly detection: the first 10% of the test file, with its labels, then left out of the evaluation.
- **Little history at the start:** the original model is trained on a quarter of the usual base segment, for example 1 month instead of 4 for ETTh1 and ETTh2; the rows freed become extra data dumps, so the window stays the same. Exchange rate uses half, since a quarter gives less than one batch of windows. In forecasting it runs at the 100% cut only, with 5 seeds: the data the settings were tuned on lie before that window, so none of its data dumps was used for tuning.
