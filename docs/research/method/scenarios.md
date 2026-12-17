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

For anomaly detection, whether there is room to improve on the original model is checked first, on each dataset ([research questions](research-questions.md#the-sub-questions)), with the [headroom](../knowledge/learning/continual-learning/headroom.md) check: joint training, windowed fine-tuning and sequential fine-tuning are each compared with the original model on the test file, by the rule for [when a difference is real](protocol/comparing.md). If none of them is really better, the dataset is reported as having shown no room to improve ([why three references](experiments/e0001-references-and-headroom.md#why-joint-training-alone-isnt-enough)).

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
- **Task arithmetic:** recent task vectors can be weighted more (the recency factor), and old ones dropped: the merge is also tried with only the last $k$ task vectors, $k$ = 1, 3 and 6. Both follow the present without retraining.
- **Datasets:** ETTh2, Weather and Exchange rate, the forecasting datasets that drift the most (ETTh1 and Traffic drift too little to have a present to follow); all anomaly-detection datasets.

## No old data kept

Each data dump is deleted after the update, because a rule or a contract forbids keeping it. Only models remain. Saving storage is not the reason: here the raw data usually take less space than the task vectors ([raw data against task vectors](data-against-task-vectors.md)).

- **Judged on:** all the data seen so far.
- **Methods:** keeping the original model, the newest task vector alone (a recency baseline), sequential fine-tuning, running-average fine-tuning, task arithmetic; joint training for reference only.
- **Task arithmetic:** the task vectors are the only memory of the past. How strongly each is added can only be tuned on the held-out part of the current data dump.
- **If not even the task vectors can be kept,** for example on a small device next to the machines, only the original model and the one in use remain, and task arithmetic becomes a [running merge](update-methods.md#task-arithmetic): its task vectors can no longer be reweighted or removed. Does it still offer anything over sequential fine-tuning?
- **If a small sample of old data may be kept,** experience replay becomes possible. Its buffer holds 10% of the old windows ([the limits in numbers](#the-limits-in-numbers)). The comparison asks which is worth more: a small sample of the old data, or the task vectors.
- **Datasets:** all forecasting datasets; all anomaly-detection datasets.

## Conditions that come back

The plant switches between known operating modes, such as summer and winter, and it is known which mode each input comes from.

- **Judged on:** two things, reported separately:
  - **all the data seen so far,** the test tails: does the model still know the seasons it has met?
  - **the data that arrives next,** the test block, with the router at work: does that knowledge help when a season returns? This is the question of the scenario. The test tails alone can't answer it, since each lies in the same months its specialist was trained on, which favors specialists.
- **Methods:** keeping the original model, joint training, sequential fine-tuning, running-average fine-tuning, task arithmetic, specialists and router.
- **Task arithmetic:** is one merged model enough, or do specialists chosen by a router for each input work better?
- **The modes:** the four seasons: winter is December to February, spring March to May, summer June to August, autumn September to November.
  - **A data dump's season** is that of the month most of its rows fall in, since a data dump of 30 days usually spans two months.
  - **An input's season** is that of the first step to predict.
  - For each input, the router picks the task vectors of data dumps from the same season, averaged if there are several, and the original model if that season hasn't been seen yet ([specialists](../knowledge/learning/continual-learning/parameter-isolation.md#specialists)).
- **Datasets:** ETTh1 and ETTh2, the only ones where a season comes back within the data. What comes back depends on the cut:

  | Cut | Seasons of the data dumps, in order | Test block | Seasons the test block brings back |
  |---|---|---|---|
  | 100% | spring 2, summer 3, autumn 3, winter 3 | March 2 to June 26, 2018 | spring (78% of its rows) and summer |
  | 90% | winter 1, spring 3, summer 3, autumn 3, winter 1 | December 20, 2017 to April 15, 2018 | winter (61%) and spring |
  | 80% | autumn 1, winter 3, spring 3, summer 3, autumn 1 | October 8, 2017 to February 1, 2018 | winter (54%) and autumn |

  So at every cut, every input of the test block has a specialist trained on an earlier month of its season.

  Left out: Weather (one year, so no season comes back), Exchange rate (no cycle) and Traffic (its periods barely differ). No anomaly-detection dataset has known modes that come back, so this scenario is forecasting only.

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
| Which rows | ETTh1: 10,313 to 11,032; Weather: 31,304 to 35,623 (counted from 0, after cleaning) | 72,001 to 82,080 |
| Which channels, both at once | ETTh1: `LUFL` and `MULL`; Weather: `wd` and `wv` | `feature_22` and `feature_23` |
| What | three cases, one at a time: **stuck** at the channel's last value before the data dump; **noise** with a standard deviation of 0.5; **noise** with 2 | two cases, size 0.5 and size 2: values added to 504 steps, 5% of the data dump: 264 **spikes** of one step, and 8 **level shifts** of 30 steps. The detector learns them as normal data |
| How long | the whole data dump, held-out tails included | spread over the whole data dump, validation tail included |

- **How the channels were picked:** the two with the largest average absolute change from one step to the next, in the base segment's training part, after the scaler. A fault on a channel that hardly moves would hardly be one. The average absolute change is used, not the squared one: on Weather the squared one picks rain, which is zero most of the time, so a stuck rain sensor would change almost nothing.
- **Sizes** are in standard deviations of the base segment, the scaler's. Faults are added to the scaled series, **before** the compression of values beyond 10 ([scaling](protocol/scaling.md#values-beyond-10-compress-them)), as a real fault would be.
- **Noise** is drawn from a normal distribution with mean zero, independently for each step and channel.
- **Spikes and level shifts** are placed at random over the whole data dump, never overlapping. At each one the same size is added to both channels, each with its own random sign.
- **The random draws** are the same for every method with the same seed ([seeds](protocol/seeds.md#what-each-seed-controls)).
- **Why no constant offset:** every window of the faulty data dump would carry the same constant, in its input and in the steps to predict. Per-window normalization subtracts the window's mean and adds it back ([RD-0006](../decisions/RD-0006-per-window-normalization.md)), so the constant disappears, and the faulty task vector equals the clean one. Removing it would change nothing, which could be mistaken for a result. It also says something about the model: a sensor that shifts by a constant, and stays there, doesn't disturb it.

**Does the fault do any harm?** Removing a harmless fault proves nothing, so each case is checked first. The original model fine-tuned on the faulty data dump is compared with the one fine-tuned on the same data dump without the fault, on the test tails of all the other segments in forecasting and on the test file in anomaly detection. If the faulty one isn't really worse ([comparing](protocol/comparing.md)), the case is reported as harmless and left out of the conclusions. This can happen: a stuck channel becomes a flat line, which per-window normalization turns into zeros, so the model may simply learn nothing about it.

**When it is discovered, and what is done then.** The fault is found after the last data dump. Until then, the faulty validation tail is used like any other, as a plant would. Then:

| Method | What happens |
|---|---|
| Task arithmetic, **only removed** | the faulty task vector is left out, and every other one keeps its weight. It costs nothing, but the strengths were tuned with the faulty tail |
| Task arithmetic, **removed and tuned again** | $\alpha$ and $\gamma$ are chosen again, without the faulty tail, over the task vectors left. Their weights sum to 1, and each keeps its place in time: the recency factor still counts the gap. No training |
| Joint training | trained again without the faulty data dump, its validation tail included |
| Sequential fine-tuning | nothing can be done: it stays as it is |
| The original model | unchanged |

- **The one compared with the other methods is "removed and tuned again",** which any plant can afford. The difference between the two is what not tuning again costs.
- **Scoring** never uses the faulty data dump's tails, and MASE's divisor is measured on the series without the fault ([metrics](protocol/metrics.md#how-mase-is-divided)).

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

- **"The last few data dumps"** means the last $k$, **the current one included,** with $k$ = 3. It is also tried with 1 and 6; on Weather and SWaT, which have 5 data dumps, 6 means all of them. The count is the same for every method:

    | Method | With $k$ = 3 | With $k$ = 1 |
    |---|---|---|
    | Windowed fine-tuning | pools the last 3 data dumps | the newest task vector alone |
    | Experience replay | the new data dump, and a buffer with the 2 before it | not run: there is nothing old to replay, so it is sequential fine-tuning |
    | Task arithmetic | only the last 3 task vectors | the newest task vector alone |
    | Choosing settings | the last 3 validation tails | the current one |

  - **The comparisons use $k$ = 3.** The results with 1 and 6 show how much the number matters, and never replace it, whatever they score.
- **Models stored:** the original model plus one task vector per data dump; when not even the task vectors can be kept, only the original model and the one in use.
- **Models running at prediction time:** one, except in conditions that come back: one task vector per mode.
- **Fine-tuning:** the same budget for every method: the same maximum number of epochs and the same early-stopping rule ([training](protocol/training.md#every-fine-tuning-run)).
- **Experience replay:** half of each training batch comes from the buffer.
  - **What it holds:** from the base segment and from every old data dump, one stretch of consecutive training rows, at a random position, just long enough to give 10% of that part's training windows, rounded up.
  - **Why 10% of the windows, not of the rows:** the model learns from windows, and a window needs 120 rows before it exists. 10% of the rows of one ETTh1 data dump would give a single window out of 457, repeated in half of every batch, and replay would lose because of the rule, not on its merits. In rows, the share is therefore larger on short data dumps:

    | One data dump | Windows kept | Rows kept |
    |---|---|---|
    | ETTh1, ETTh2, Traffic | 46 of 457 | 165 of 576: 29% |
    | Exchange rate | 18 of 174 | 137 of 293: 47% |
    | Weather | 334 of 3,337 | 453 of 3,456: 13% |

  - **How it is drawn:** every old part has the same chance, then every window of its stretch. Drawn evenly over all the windows, most of them would come from the base segment, the longest part.
  - **What is reported:** the windows, rows and bytes the buffer holds.
  - **Why stretches of rows, not single windows:** windows overlap, so storing them one by one would store the same rows many times.
  - **Why 10%:** a buffer as large as the task vectors would hold all the old data almost everywhere ([raw data against task vectors](data-against-task-vectors.md)).
  - **In only recent data kept,** the buffer is the recent data dumps before the current one, whole, since the plant keeps them anyway.
- **A few labels,** for anomaly detection: the first 10% of the test file, with its labels, then left out of the evaluation.
- **Little history at the start:** the original model is trained on a quarter of the usual base segment, for example 1 month instead of 4 for ETTh1 and ETTh2, and the rows freed become extra data dumps. Exchange rate uses half, since a quarter gives less than one batch of windows. The exact rows are in [segment sizes](protocol/segment-sizes.md#little-history).
  - **In forecasting** it runs at the 100% cut only, with 5 seeds: the data the settings were tuned on lie before its base segment, so none of its data dumps was used for tuning.
  - **In anomaly detection** there is one split only, so the settings were tuned on the usual base segment, part of which is now an extra data dump. Only the model's size and learning rate were chosen there, on reconstruction error and never on labels, and every method uses the same ones.
