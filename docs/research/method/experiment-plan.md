# Experiment plan

Which experiments this work runs, which [sub-question](research-questions.md#the-sub-questions) each one answers, and in which order. The kinds of run, and what they reuse from each other, are in [how experiments run](how-experiments-run.md); the rules they follow are in the [protocol](protocol/README.md); each experiment gets its own doc when it runs ([method](README.md)).

## The plan at a glance

Eight experiments. Each one uses what the earlier ones found:

| # | Experiment | Answers | In one line |
|---|---|---|---|
| 1 | [References and headroom](#1-references-and-headroom) | anomaly detection: is there room to improve? | the original model and joint training, the two ends every method sits between |
| 2 | [Task-vector geometry](#2-task-vector-geometry) | 1 | how alike the task vectors are, against images and against chance |
| 3 | [Strength and weights](#3-strength-and-weights) | 2 | how strongly to add the task vectors, and whether validation finds it |
| 4 | [Forms of the methods](#4-forms-of-the-methods) | 3 | which form of task arithmetic, and of sequential fine-tuning, goes forward |
| 5 | [The scenarios](#5-the-scenarios) | 4, 7, 8, 9 | every method in every deployment: the core of the results |
| 6 | [Data dump size](#6-data-dump-size) | 5 | how the size of a data dump changes the answers |
| 7 | [Little history and starting over](#7-little-history-and-starting-over) | 6 | when a new original model pays off |
| 8 | [The second architecture](#8-the-second-architecture) | 10 | whether the answers hold for TimesNet too |

**Sub-question 11, "can the results be trusted?"**, isn't a separate experiment. Every experiment answers it through the protocol:

- paired runs and the sign test ([when a difference is real](protocol/comparing.md));
- three cuts of the series ([rolling origin](protocol/rolling-origin.md));
- the reproduction of published numbers (experiment 1);
- the normalization variant (experiment 5).

**For anomaly detection,** two questions come first:

- whether there is room to improve on the original model, answered by experiment 1;
- whether a merged model can be tuned without labels, answered by the scenario [labels for anomaly detection](scenarios.md#labels-for-anomaly-detection), part of experiment 5.

### The order of the datasets

**SWaT runs last,** after every experiment is done on the other datasets. It is the most expensive one, about a third of all the GPU (graphics processing unit) hours ([compute](../../engineering/compute-and-storage.md#swat-runs-last)), and no other dataset waits for its results.

1. Its first runs are experiment 1 only: the original model against joint training, windowed and sequential fine-tuning.
2. If that shows no room to improve, SWaT stops there and is reported so, as for any anomaly-detection dataset ([references and headroom](#1-references-and-headroom)).
3. If there is room, its other experiments run with the hours left.

## The experiments

**Cuts and seeds:** one cut and 5 seeds, unless an experiment says otherwise; only the final forecasting comparisons of experiment 5 use 3 cuts × 3 seeds, and experiment 4 prepares them by choosing a form at each cut.

Each experiment says what it asks, what runs, what is looked at, and what it passes on.

### 1. References and headroom

- **Doc:** [e0001](experiments/e0001-references-and-headroom.md).
- **Asks:** what does no update score, what does retraining on everything score, and is there anything between them to win?
- **Runs:**
  - on every dataset, the original model and joint training, with the masked autoencoder; in anomaly detection, windowed and sequential fine-tuning too;
  - a check of the fine-tuning learning rate ([e0001](experiments/e0001-references-and-headroom.md#the-fine-tuning-learning-rate));
  - TimesNet in an unmodified clone of the Time-Series-Library, with the library's own split ([time-series-library.md](time-series-library.md)).
- **Looks at:**
  - the two reference scores, for every later comparison;
  - in anomaly detection, the [headroom](../knowledge/learning/continual-learning/headroom.md): if neither joint training, nor windowed or sequential fine-tuning, is really better than the original model ([when a difference is real](protocol/comparing.md)), the dataset is reported as having shown no room to improve ([why](experiments/e0001-references-and-headroom.md#why-joint-training-alone-isnt-enough));
  - whether the library reproduces TimesNet's published numbers;
  - in anomaly detection, the original model with and without per-window normalization, on five SMD machines no other experiment uses: if it detects the labeled anomalies really better without it, anomaly detection runs without it ([RD-0006](../decisions/RD-0006-per-window-normalization.md)).
- **Passes on:** the references, the list of anomaly-detection datasets worth continuing with, and whether anomaly detection uses per-window normalization.

### 2. Task-vector geometry

- **Asks:** sub-question 1. Are the task vectors of different data dumps alike, and how does that compare with images?
- **Runs:** one fine-tuning per data dump, from the original model, at the default cut, on every dataset. No merging.
- **Looks at:** the [analyses](#the-analyses) below, side by side with:
  - the image numbers in the literature, where task vectors of different tasks are close to orthogonal, with cosine similarity mostly between 0.01 and 0.06 ([ilharco2023editing](../literature/ilharco2023editing.md));
  - what two random directions of the same size would give.
- **Passes on:** the task vectors themselves, reused by experiments 3 and 4, and the size check DARE (Drop And REscale) needs.

### 3. Strength and weights

- **Asks:** sub-question 2. How strongly should each task vector be added?
- **Runs:** standard task arithmetic at every point of its grid: total strength $\alpha$ and recency factor $\gamma$ ([training](protocol/training.md#each-methods-own-settings)).
- **Looks at:**
  - where the best $\alpha$ and $\gamma$ are, and how flat the score is around them;
  - whether the values chosen on validation are close to the best on test.
- **Passes on:** nothing that changes a later experiment, except one case: if the best $\alpha$ on validation is at an end of its range, one more value is added beyond it ([the rule](how-experiments-run.md#choosing-a-setting-for-each-scenario)). The test scores of the grid only answer the question: narrowing the range because it looked flat on test would be a choice made on test.

### 4. Forms of the methods

- **Asks:** sub-question 3. Do the merging methods developed for images beat plain task arithmetic? And do L2-SP (L2 penalty toward the starting point) or EWC (elastic weight consolidation) help sequential fine-tuning?
- **Runs:** every form against its standard method ([update methods](update-methods.md#forms-of-the-methods)), in the scenario where all data is kept and only fine-tuning is allowed: 5 seeds at the 100% cut, where the forms are compared with each other, and 3 seeds at the 90% and 80% cuts, only to choose the form those cuts use. Two forms belong to a scenario of their own and are compared there: the running merge in [no old data kept](scenarios.md#no-old-data-kept), starting over in experiment 7.
- **Looks at:** which forms beat their standard method by the [comparison rule](protocol/comparing.md), and the [analyses](#the-analyses) that explain why.
- **Passes on:** the best form of each method, which goes into the final comparisons. It is chosen on validation scores ([why and how](how-experiments-run.md#choosing-the-best-form)).

### 5. The scenarios

- **Asks:** sub-questions 4, 7, 8 and 9. How close does task arithmetic get to joint training, does choosing, weighting or removing task vectors help, are specialists better than one merge, and under which constraints is task arithmetic the right choice?
- **Runs:** in every [scenario](scenarios.md), every method it allows, with the forms from experiment 4. The final forecasting comparisons use 3 cuts × 3 seeds ([rolling origin](protocol/rolling-origin.md)).
- **Also runs:** the final comparisons of the main model again without per-window normalization, with a model tuned for it ([RD-0006](../decisions/RD-0006-per-window-normalization.md)), to see how much the results depend on it.
- **Looks at:** in each scenario, the winner, or "no clear difference".
- **Passes on:** the core of the results, read scenario by scenario.

### 6. Data dump size

- **Asks:** sub-question 5. Does it matter how large each data dump is?
- **Runs:** standard task arithmetic, sequential fine-tuning, running-average fine-tuning and experience replay, with joint training as the reference, at every size of the sweep, on the datasets that have one (ETTh1, ETTh2, Weather, Exchange rate, Traffic, PSM), in the scenario where all data is kept and only fine-tuning is allowed ([segment sizes](protocol/segment-sizes.md#the-size-of-a-data-dump)); and once more with the number of data dumps fixed instead.
- **Looks at:** how each method's score changes with the size, and separately with the number, of data dumps: on the test block, and as the gap to joint training at the same size ([why not on the test tails](protocol/segment-sizes.md#the-size-of-a-data-dump)).

### 7. Little history and starting over

- **Asks:** sub-question 6. When should a new original model be trained instead of adding more task vectors?
- **Runs:** the [little history at the start](scenarios.md#little-history-at-the-start) scenario, starting over after a third or after two thirds of the data dumps ([exactly when](protocol/segment-sizes.md#little-history)), against never starting over.
- **Looks at:** whether task arithmetic still works from a weak original model, and from how many data dumps a new one pays off.

### 8. The second architecture

- **Asks:** sub-question 10. Do the answers depend on the model?
- **Runs:** experiments 2 and 3, and the two scenarios named "all data kept", with and without retraining, again with TimesNet ([models](models.md#timesnet)), on every dataset except Traffic ([why](models.md#why-not-on-traffic)).
- **Looks at:** whether the geometry, the best strength and the ranking of the methods are the same for both architectures.

## The analyses

Measures taken on the task vectors themselves. They explain why a merge works or fails, and are computed in experiment 2 and again whenever a result needs explaining.

A task vector $\tau_i$ is the weights fine-tuned on data dump $i$ minus the original model's weights ([models](models.md#which-weights-make-a-task-vector)). Each measure is taken over all the weights at once, and for each weight matrix separately, since layers can behave differently.

### Size: how far fine-tuning moved the model

- **Relative size:** $\lVert \tau_i \rVert / \lVert \theta_0 \rVert$, the task vector's length as a share of the original model's ([the norm](../knowledge/learning/continual-learning/model-merging/weight-space-geometry.md#length-the-norm)).
- **The spread of its entries:** the deciles of $|\tau_i|$, and the share of entries larger than 0.002.
- **Why it matters:** DARE was found to work only when changes are small, within about 0.002 ([yu2024language](../literature/yu2024language.md)).

### Similarity: how alike two task vectors are

- **Between every pair** of a dataset's task vectors: the cosine similarity $\cos(\tau_i, \tau_j)$, shown as a matrix ordered by time ([cosine similarity](../knowledge/learning/continual-learning/model-merging/weight-space-geometry.md#angle-dot-product-and-cosine-similarity)).
- **Between each task vector and their sum:** how much each one points the same way as the merge.
- **Against chance:** two random directions with as many weights as the model have a cosine similarity of about $\pm 1/\sqrt{d}$ ([random directions](../knowledge/learning/continual-learning/model-merging/weight-space-geometry.md#in-many-dimensions-random-directions-are-nearly-orthogonal)), so a small similarity means something only if it is well above that.

### Sign conflicts: how often task vectors pull a weight in opposite directions

One of the kinds of interference TIES (TrIm, Elect Sign & merge) removes ([interference reduction](../knowledge/learning/continual-learning/model-merging/interference-reduction.md)), measured as the TIES paper does ([yadav2023ties](../literature/yadav2023ties.md)):

1. keep in each task vector only its 20% of entries largest in size;
2. among the weights kept in at least two task vectors, count the share whose kept values don't all have the same sign;
3. repeat with 2, 3, … task vectors, to see how the share grows as more are merged.

### Interference cost: what the other task vectors cost each data dump

For each data dump $i$: the error of the merged model on its test tail, minus the error there of the original model with its own task vector $\tau_i$ alone ([interference](../knowledge/learning/continual-learning/interference.md#the-merging-view-adding-a-finished-update)). Positive means the other task vectors hurt it. It is measured in forecasting only: in anomaly detection, data dumps have no test tail.
