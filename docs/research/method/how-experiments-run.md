# How experiments run

**In one sentence:** models are trained once and saved, merging reuses them without training, every model is scored on every held-out part, and each scenario is then read from those scores.

- **What is asked,** experiment by experiment, is in the [experiment plan](experiment-plan.md); **the rules** for data, training and metrics are in the [protocol](protocol/README.md).
- **How the code does it** is in [experiment code](../../engineering/experiment-code.md).

## The words

| Word | What it means |
|---|---|
| **Run** | one execution, for one dataset, one seed and, in forecasting, one cut |
| **Experiment** | one item of the [experiment plan](experiment-plan.md): the runs it needs, and the tables made from them |
| **Scenario** | a question asked of the results: which methods are allowed, and which scores count ([scenarios](scenarios.md)) |

A scenario is not something that runs. Most scenarios read the same runs in different ways; a few need runs of their own ([below](#every-scenario-is-covered)).

## The flow

![Tune passes fixed settings to Base; Base passes the original model to Update; Update passes task vectors to Merge and Analyze, and can pass a new original model to another Update; Base, Update and Merge fill the results table, which the scenarios read](assets/experiment-flow.png)

*Source: [assets/experiment-flow.mmd](assets/experiment-flow.mmd)*

| Kind of run | What it does | Trains? | What it saves |
|---|---|---|---|
| **Tune** | tries one combination of settings for the original model, and scores it on the base segment's validation tail | yes | the score |
| **Base** | trains the original model with the settings chosen | yes | the model, its scores, and the scores of the trivial baselines |
| **Update** | applies one method to all the data dumps, in order, and scores the model after each one | yes | the scores; the models too, when another run needs them |
| **Merge** | combines saved task vectors in every form asked for, chooses the settings on validation, and scores the result. For BECAME (Bayesian continual learning with adaptive model merging) it also reads training windows, to measure the Fisher information | no | the scores |
| **Analyze** | takes the [measures](experiment-plan.md#the-analyses) on saved task vectors | no | the measures |

### Example: ETTh1, one cut, one seed

1. **Tune** has already fixed the settings for ETTh1, once, for every cut and seed.
2. **Base** trains the original model.
3. **Update, separate fine-tuning,** fine-tunes the original model on each of the 11 data dumps: 11 task vectors.
4. **Merge** tries every form and strength of task arithmetic on those 11 task vectors.
5. **Update, sequential fine-tuning,** is another run, starting from the same original model; so are joint training and each other method.

Every method of one dataset, cut and seed starts from the same original model, so the comparison is [paired](protocol/comparing.md).

## Settings are fixed first

1. **The original model's settings** are tuned once per dataset, then never changed ([training](protocol/training.md#the-original-model)).
   In forecasting, the Tune runs use the cut at 80%, and serve every cut.
2. **Each method's own setting,** such as the strength of a merge, is chosen on validation inside the runs ([training](protocol/training.md#each-methods-own-settings)).

The test tails, the test block and the anomaly-detection test files never choose a setting. The one exception is the labeled slice in [labels for anomaly detection](scenarios.md#labels-for-anomaly-detection), which is then left out of the evaluation.

**Two early anomaly-detection choices need labels:** whether per-window normalization stays on, and the number of masking passes. They are made on five SMD machines that no experiment uses, so the rule holds ([e0001](experiments/e0001-references-and-headroom.md#the-machines-used-only-for-choices)).

## What is scored

After every update, the model in use is scored on every held-out part, seen or not:

| Task | Parts scored |
|---|---|
| Forecasting | the validation tail and the test tail of every segment; the test block |
| Anomaly detection | the validation tail of every segment; the test file as a whole, its first 10%, and the other 90% |

- **One table serves every goal:** "all the data seen so far" averages the test tails up to that update, "the most recent data" takes the last one, "the data that arrives next" takes the test block ([metrics](protocol/metrics.md#what-each-goal-is-measured-on)).
- **The 10% and 90% of the test file** serve the scenario with a few labels.

### Choosing a setting for each scenario

Scenarios differ in which validation tails they may look at. A Merge run scores every candidate on every validation tail, then makes one choice per rule and tests each one:

| Rule | Looks at | Used when |
|---|---|---|
| all tails | every validation tail so far | all data is kept |
| recent tails | the last 1, 3 or 6 data dumps | only recent data is kept |
| current tail | the current data dump only | no old data is kept |
| labels | the labeled 10% of the test file | a few anomalies are labeled |

Methods whose setting changes the training itself, running-average fine-tuning ($w$), L2-SP (L2 penalty toward the starting point) and EWC (elastic weight consolidation) ($\lambda$), need one Update run per value, kept for the whole sequence of updates. The same rules then choose among those runs from the table, so one set of runs serves every scenario.

### Choosing the best form

The forms of a method are compared in experiment 4, and the best one goes into the final comparisons. It is chosen **on validation, never on test:**

1. For each dataset, every form gets its validation score after the last data dump, averaged over the 5 seeds: MASE (mean absolute scaled error) on all the validation tails in forecasting, the reconstruction error there in anomaly detection.
2. The form with the best average goes forward, next to the standard form.
3. If the best is the standard form, it goes forward alone.

- **Why not on test:** the final comparisons use partly the same test data. The best of about ten forms on that data would be partly lucky there, and so look better than it is against the other methods.
- **The test scores of every form are still reported:** they answer whether the image methods beat plain task arithmetic (sub-question 3).

## Every scenario is covered

| Scenario | Read from the shared runs | Runs of its own |
|---|---|---|
| [All data kept, retraining allowed](scenarios.md#all-data-kept-retraining-allowed) | everything | none |
| [All data kept, no retraining](scenarios.md#all-data-kept-no-retraining) | everything; joint training as the reference | none |
| [Only recent data kept](scenarios.md#only-recent-data-kept) | task arithmetic, with the "recent tails" rule | Update: windowed fine-tuning and experience replay, on the last 1, 3 and 6 data dumps |
| [No old data kept](scenarios.md#no-old-data-kept) | task arithmetic and the running merge, with the "current tail" rule; the newest task vector alone | Update: experience replay with a buffer of 10% of the old rows |
| [Conditions that come back](scenarios.md#conditions-that-come-back) | every method, on the parts of each season | Merge: the router picks the task vectors of the input's season |
| [A faulty data dump](scenarios.md#a-faulty-data-dump) | ETTh2's real fault, as an illustration | Update: injected faults, and joint training without the faulty data dump; Merge: the faulty task vector left out |
| [Little history at the start](scenarios.md#little-history-at-the-start) | nothing: the original model is different | Base on a quarter of the base segment (half for Exchange rate), then Update and Merge from it; starting over ([below](#starting-over)) |
| [Labels for anomaly detection](scenarios.md#labels-for-anomaly-detection) | every method, with the "labels" rule | none |

### Starting over

A new original model is trained from scratch on all the data so far. Joint training already trains exactly that model at each update, so no new Base run is needed:

1. the joint training run saves its model after a third and after two thirds of the data dumps;
2. an Update run takes that model as its original model, and fine-tunes it on the data dumps that follow;
3. a Merge run combines only the task vectors measured from the new original model.

## Every experiment is covered

| [Experiment](experiment-plan.md) | Kinds of run |
|---|---|
| 1. References and headroom | Tune, Base, Update (joint training) |
| 2. Task-vector geometry | Update (separate fine-tuning), Analyze. The interference cost is read from the results table instead: the scores of the merge and of each task vector alone, in forecasting only, where every data dump has a test tail |
| 3. Strength and weights | Merge |
| 4. Forms of the methods | Merge; Update (sequential fine-tuning with L2-SP and EWC) |
| 5. The scenarios | Base at the 90% and 80% cuts and, in forecasting, without per-window normalization; Update, Merge, and the runs of their own above |
| 6. Data dump size | Update and Merge, with each size, from the same original models |
| 7. Little history and starting over | Base, Update, Merge |
| 8. The second architecture | Base, Update, Merge, Analyze, with TimesNet |

- **Experiment 3** also asks whether the strength chosen on validation is close to the best one on test. So it scores the whole grid on test, after the last update only. Those scores answer that question and never choose a setting.
- **The library's reference run** of experiment 1 is the one thing outside this flow: it runs in an unmodified clone of the Time-Series-Library, and only its result enters the repository ([time-series-library.md](time-series-library.md)).
