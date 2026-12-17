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
| **Merge** | combines saved task vectors in every form asked for, chooses the settings on validation, and scores the result. For BECAME (Bayesian continual learning with adaptive model merging) it also reads training windows of the base segment and the data dumps, to measure the Fisher information | no | the scores |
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
| recent tails | the last $k$ data dumps, the current one included: $k$ = 1, 3 or 6 | only recent data is kept |
| current tail | the current data dump only | no old data is kept |
| labels | the labeled 10% of the test file | a few anomalies are labeled |

Methods whose setting changes the training itself, running-average fine-tuning ($w$), L2-SP (L2 penalty toward the starting point) and EWC (elastic weight consolidation) ($\lambda$), need one Update run per value: parallel chains of models, each keeping its own value from the first data dump to the last. One set of chains serves every scenario, since the rules above choose among them from the table.

**Every tail counts the same.** A score over several validation tails is the average of the tails' scores, not of all their windows together. On ETTh1 the base segment's tail has 265 windows and each data dump's 49: pooled, the base segment would weigh 33%, against 8% on test, where every segment counts the same ([metrics](protocol/metrics.md#what-each-goal-is-measured-on)). Validation would then pull every strength toward the original model, and tune for another goal than the one scored.

**The choice is made again after every data dump,** with the tails that exist by then:

- After data dump $i$, the rule looks only at tails up to $i$, and the model in use is the candidate it picks. No intermediate score uses a choice made with later data.
- For the parallel chains, the model in use may move from one chain to another. The plant would have to train and keep them all, so the cost counts every chain: 4 for L2-SP and for EWC, 3 for running-average fine-tuning.
- For task arithmetic, the candidates are sums of the same saved task vectors, so choosing again costs no training.

**When the best value is at an end of its range,** one more value beyond that end is tried, at the same ratio as between its neighbors. This holds for $\alpha$, $\lambda$ and the strength of TIES and TSV, and is decided on validation scores only. It is the only change allowed to the ranges in [training](protocol/training.md#each-methods-own-settings).

### Choosing the best form

The forms of a method are compared in experiment 4, and the best one goes into the final comparisons. It is chosen **on validation, never on test:**

1. **The score:** for each dataset, and in forecasting for each cut, every form gets its validation score after the last data dump, on every seed: MASE (mean absolute scaled error) in forecasting, the reconstruction error in anomaly detection, averaged over the tails the rule allows. Under the "labels" rule it is the VUS-PR (volume under the surface, precision-recall version) on the labeled 10% instead.
2. **The condition:** a form can replace the standard one only if its score is better than the standard form's **on every seed.**
3. **The choice:** among the forms that meet it, the one with the best average score over the seeds goes forward, next to the standard form. If none does, the standard form goes forward alone.
4. **Once per rule:** the choice is made separately for "all tails", "recent tails" with $k = 3$, "current tail" and "labels", and each scenario uses the form of its own rule. The results say which form each scenario and cut used.

- **Why on every seed:** the forms don't have the same number of values to try: 40 for standard task arithmetic, 10 for TIES and TSV, 4 for DARE on top of the standard form's, 3 for OPCM, 1 for BECAME; 4 for L2-SP and EWC, against 1 for standard sequential fine-tuning. The more values, the better the best of them looks on the same tails by luck. Asking for every seed keeps a small lucky gain from being enough. The tables show each form's number of values.
- **Why once per rule:** a plant that keeps no old data can't choose a form on validation tails it has deleted, and a form that is good at following recent data would be discarded if it were judged only on all the data.
- **Why not on test:** the final comparisons use partly the same test data. The best of about ten forms on that data would be partly lucky there, and so look better than it is against the other methods.
- **Why separately at each cut:** the cuts are windows of the same series that overlap. 3 or 4 of the 12 validation tails ETTh1 has at the 100% cut lie inside the test blocks of the 90% and 80% cuts. One form chosen at the 100% cut would so be chosen, in part, on rows that 6 of the 9 final pairs are tested on.
- **What it costs:** most forms need no training. L2-SP and EWC are also run at the other two cuts, on forecasting data only: under 2 GPU-hours in all.
- **The test scores of every form are still reported:** they answer whether the image methods beat plain task arithmetic (sub-question 3).

## Every scenario is covered

| Scenario | Read from the shared runs | Runs of its own |
|---|---|---|
| [All data kept, retraining allowed](scenarios.md#all-data-kept-retraining-allowed) | everything | none |
| [All data kept, no retraining](scenarios.md#all-data-kept-no-retraining) | everything; joint training as the reference | none |
| [Only recent data kept](scenarios.md#only-recent-data-kept) | task arithmetic, with the "recent tails" rule | Update: windowed fine-tuning and experience replay, on the last 1, 3 and 6 data dumps |
| [No old data kept](scenarios.md#no-old-data-kept) | task arithmetic and the running merge, with the "current tail" rule; the newest task vector alone | Update: experience replay with a buffer of 10% of the old windows |
| [Conditions that come back](scenarios.md#conditions-that-come-back) | every method, on the test tails and the test block | Merge: the router picks the task vectors of the input's season |
| [A faulty data dump](scenarios.md#a-faulty-data-dump) | ETTh2's real fault, as an illustration | Update: on the faulty data dump, for every method that uses it; joint training without it. Merge: the faulty task vector left out, with and without tuning again |
| [Little history at the start](scenarios.md#little-history-at-the-start) | nothing: the original model is different | Base on a quarter of the base segment (half for Exchange rate), then Update and Merge from it; starting over ([below](#starting-over)) |
| [Labels for anomaly detection](scenarios.md#labels-for-anomaly-detection) | every method, with the "labels" rule | none |

### Starting over

A new original model is trained from scratch on all the data so far. Joint training already trains exactly that model at each update, so no new Base run is needed:

1. the joint training run saves its model after a third and after two thirds of the data dumps, rounded to the nearest whole one ([the numbers](protocol/segment-sizes.md#little-history));
2. an Update run takes that model as its original model, and fine-tunes it on the data dumps that follow;
3. a Merge run combines only the task vectors measured from the new original model.

## Every experiment is covered

| [Experiment](experiment-plan.md) | Kinds of run |
|---|---|
| 1. References and headroom | Tune, Base, Update (joint training; in anomaly detection, windowed and sequential fine-tuning too) |
| 2. Task-vector geometry | Update (separate fine-tuning), Analyze. The interference cost is read from the results table instead: the scores of the merge and of each task vector alone, in forecasting only, where every data dump has a test tail |
| 3. Strength and weights | Merge |
| 4. Forms of the methods | Merge; Update (sequential fine-tuning with L2-SP and EWC); in forecasting at all three cuts |
| 5. The scenarios | Base at the 90% and 80% cuts and, in forecasting, without per-window normalization; Update, Merge, and the runs of their own above |
| 6. Data dump size | Update and Merge, with each size, from the same original models |
| 7. Little history and starting over | Base, Update, Merge |
| 8. The second architecture | Base, Update, Merge, Analyze, with TimesNet |

- **Experiment 3** also asks whether the strength chosen on validation is close to the best one on test. So it scores the whole grid on test, after the last update only. Those scores answer that question and change nothing: the ranges of later experiments stay as they are, except for the one value that may be added beyond an end, on validation scores ([above](#choosing-a-setting-for-each-scenario)).
- **The library's reference run** of experiment 1 is the one thing outside this flow: it runs in an unmodified clone of the Time-Series-Library, and only its result enters the repository ([time-series-library.md](time-series-library.md)).
