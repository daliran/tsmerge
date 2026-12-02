# Continual learning in time series

**In one sentence:** a time series becomes a continual-learning problem when it is learned piece by piece (consecutive periods of one series, several series one after another, or a stream learned step by step), and it differs from the textbook case because the pieces are correlated, drift between them, may come back, carry no task labels, change their normalization statistics and are joined by windows.

- **Builds on:**
  - [Continual learning](../../learning/continual-learning/continual-learning.md)
  - [Forgetting](../../learning/continual-learning/forgetting.md)
  - [Plasticity](../../learning/continual-learning/plasticity.md)
  - [Transfer matrix](../../learning/continual-learning/transfer-matrix.md)
  - [Sequential fine-tuning](../../learning/continual-learning/sequential-fine-tuning.md)
  - [Replay](../../learning/continual-learning/replay.md)
  - [Joint training](../../learning/joint-training.md)
  - [Continual merging](../../learning/continual-learning/model-merging/continual-merging.md)
  - [Drift in time series](../drift/drift-in-time-series.md)
  - [Splitting](../data-preparation/splitting.md)
- **Used by:** the [method](../../../method/README.md).

The generic ideas (scenarios, forgetting, the families of methods, the yardsticks, the transfer matrix) are explained in [continual learning](../../learning/continual-learning/continual-learning.md) and the docs it links to. This doc covers what changes when the data are a time series.

## Words used here

- **Period** (chunk, experience): one stretch of data learned as a unit; in continual-learning terms, one task.
- **Regime:** a stretch in which the series follows one rule, e.g. one daily rhythm; a new regime is a [drift](../drift/drift-in-time-series.md).
- **Task boundary:** the moment one task ends and the next begins. **Task-free** learning is told no boundaries.
- **Online learning:** learning from a stream one step (or a few) at a time, each step seen once.
- **Warm-up:** an initial stretch of the stream used to train the model and fix settings before online learning begins.

## The idea

A deployed forecaster or anomaly detector keeps receiving new stretches of its series: the general problem, and the ways to handle it, are in [continual learning](../../learning/continual-learning/continual-learning.md). This doc covers what changes when the data are time series.

An online forecasting paper frames it this way: batch training "requires the whole training dataset to be made available a priori and implies the relationship between the input and outputs remains static throughout", while in real applications "data arrives in a stream and the input-output relationship can change over time" ([Pham et al., 2023][fsnet], p. 1). A survey of continual learning for sensor series puts the link plainly: real-world series "may have a non-stationary data distribution that may lead to Deep Learning models facing the problem of catastrophic forgetting" ([Ao and Fayek, 2023][ao], Abstract).

## Three ways a series becomes a continual problem

The same generic setting (data arriving in chunks, one model updated after each) fits a series in three ways.

![Three panels. (a) One 800-step series cut into four consecutive periods of 200 steps, each a task, the level and rhythm changing from one to the next. (b) Three separate series, from buildings A, B and C, arriving one after another, each with its own rhythm and level. (c) A stream learned step by step: from a look-back window the model predicts the next step, sees the true value, records the error and learns from it](assets/settings.png)

| Setting | What a task is | Boundaries known? | Told the task at test time? | Generic scenario |
|---|---|---|---|---|
| **(a) Consecutive periods of one series** | a period, e.g. a month | yes: where the series was cut | usually not | domain-incremental; data-incremental if the periods look alike |
| **(b) Several series or datasets** | one series, machine or dataset | yes | sometimes: the series' name may be known | domain-incremental; task-incremental if it is named; class-incremental if new classes arrive |
| **(c) A stream, step by step** | a stretch where one regime holds | no | no | task-free online learning |

- **(a) Periods.** The question stays the same (forecast the next steps, flag what is abnormal) while the behavior of the series changes: that is the domain-incremental case: the task stays the same while the inputs change ([continual learning](../../learning/continual-learning/continual-learning.md#the-scenarios)). If the series does not drift, the periods are chunks of roughly one distribution, close to the data-incremental case; unlike its random chunks, though, consecutive periods are correlated (below).
- **(b) Several series.** Each series arrives as a task: clinical data from "multiple clinical sites with various sensors" ([Ao and Fayek, 2023][ao], Section 3.2), or activities recognized "across users" (Section 3.1). In classification, new classes can also appear: "the emergence of new disease classification in healthcare or the addition of new activities in human activity recognition" ([Qiao et al., 2024][tscil], p. 1), the class-incremental case.
- **(c) Online.** FSNet (Fast and Slow learning Networks) formulates "online time series forecasting as an online, task-free continual learning problem" ([Pham et al., 2023][fsnet], p. 2): a series "can be split into a sequence of stationary segments", forecasting each segment is a task, and "the task-changing points are not provided" (pp. 3–4). With a single segment, it "reduces to online learning in stationary environments" (p. 4).

The scenario column for (a) and (b) is a reading of the generic definitions, not a label the sources give; settings (a) and (b) can also be learned online, step by step.

## What makes the time-series case special

The generic benchmarks split a dataset of independent images into tasks. A series breaks several of the assumptions behind them.

### Consecutive periods are correlated

Images in task 2 have nothing to do with the last image of task 1. A series runs on: the first steps of a period continue the last steps of the previous one. FSNet relies on this "temporal smoothness" to adapt quickly ([Pham et al., 2023][fsnet], p. 2).

Two consequences follow, in our reading:

- **Neighbors transfer for free.** A model trained up to the end of period $k$ has just seen data very like the start of period $k + 1$, so forward transfer to the next period is easy, and says little.
- **Held-out parts are not independent of training.** A test part cut at the end of a period sits next to the training part before it and the next period after it; it measures the model on nearby data, not on an unrelated sample.

### Drift between periods, and regimes that come back

Periods differ because the series [drifts](../drift/drift-in-time-series.md). A drift can also be **recurring**: "An old concept may reoccur after some time" ([lu2018learning](../../../literature/lu2018learning.md), p. 3), as seasons do ([kinds of drift](../../drift/kinds-of-drift.md)).

Recurrence is what makes forgetting costly. A forecaster need not predict last winter again, but "it is more important to predict the electricity consumption this winter, assuming that it is likely to have the same pattern as the last one" ([Pham et al., 2023][fsnet], p. 4). Deep networks, through forgetting, "cannot retain prior knowledge and result in inefficient learning of recurring patterns" ([Pham et al., 2023][fsnet], pp. 1–2). For anomaly detection, a model that kept only the newest normal behavior "may trigger a large number of false positives when recurring patterns are presented" ([Faber et al., 2024][lad], p. 5).

![Top: a series of four 800-step periods in regimes A, B, A and C (oscillations with periods of 24, 8, 24 and 4 steps), each split into a training part and a held-out part. Bottom: three transfer matrices of mean squared error, rows after each period, columns the held-out part of each period. Sequential fine-tuning: period 1's error goes 0.15, 2.35, 0.11, 9.86; last-row mean 4.52. Replay: 0.15, 0.39, 0.12, 0.43; last-row mean 0.44. Joint training: last-row mean 0.26](assets/regimes-transfer.png)

The figure learns a series whose regime changes and comes back (A, B, A, C), one period at a time, with a linear forecaster of the next step from the last 8. Lower is better: the cells are errors, not accuracies.

- **Sequential fine-tuning forgets A when it learns B** (column 1: 0.15, then 2.35), relearns it when A returns (0.11), and forgets it again after C (9.86).
- **Replay** keeps 100 stored windows of each past period in training: column 1 stays between 0.12 and 0.43.
- **The cost of forgetting shows when A comes back:** before training on period 3, the model left by period 2 scores 1.58 with sequential fine-tuning, 0.25 with replay and 0.10 with joint training (printed by the figure script).
- **Joint training is not best everywhere:** its error on period 4 (0.44) is above sequential fine-tuning's (0.10). In our reading, one linear model can't fit all three rhythms at once, so it compromises.

### No task labels at test time

A forecaster at work receives a look-back window, not a note saying which period or regime it comes from. Methods that need the task identity, such as a separate model or head per period ([parameter isolation](../../learning/continual-learning/parameter-isolation.md)), must guess it from the data. The time-series class-incremental benchmark evaluates "without being provided with a task identifier" ([Qiao et al., 2024][tscil], p. 3), and in the lifelong anomaly-detection scenarios, an upper reference with one expert per concept is called "an unrealistic setting", since it needs concept identifiers that real scenarios lack ([Faber et al., 2024][lad], p. 9).

### The normalization statistics change

A scaler fitted on the training data ([normalization in time series](../data-preparation/normalization.md#once-or-for-every-window)) is fitted on data the continual learner has seen. Under drift, three choices exist:

| Statistics from | Allowed? | Problem |
|---|---|---|
| **The whole series, before splitting** | no: it uses future periods | "Many TSCIL studies apply Z-score normalization before task split and use the statistics calculated on the entire dataset ... This practice violates the fundamental principle of CL as the full dataset is not accessible prior to training" ([Qiao et al., 2024][tscil], p. 4) |
| **The first period (warm-up), then frozen** | yes | later periods drift away from them; FSNet uses this, computing "the mean and standard deviation to normalize online training samples" in the warm-up ([Pham et al., 2023][fsnet], p. 7) |
| **Each window, or each input** | yes | removes level and spread; the time-series class-incremental benchmark uses an instance-wise normalization layer ([Qiao et al., 2024][tscil], p. 4); in online forecasting, instance normalization "can impede the model's ability to quickly adapt to new distributions in certain scenarios" ([Zhang et al., 2023][onenet], p. 10) |

(TSCIL: time series class-incremental learning; CL: continual learning.)

![Left: four 300-step chunks whose level rises from 0 to 6 and spread from 1 to 2.5, scaled with the first chunk's mean and standard deviation: chunk means 0.0, 2.0, 3.8 and 6.0, with 0, 28, 65 and 89% of the values beyond plus or minus 3. Right: windows of 24 steps cut with stride 1 near a boundary between two chunks; the 23 that contain steps of both chunks are marked red](assets/chunk-normalization.png)

- **Left:** scaled with the first chunk's statistics, chunk 4 sits 6 standard deviations up, and 89% of its values fall beyond ±3, a range almost never seen in training.
- **Right:** the boundary problem, below.

Normalization inside the network matters as well: in the class-incremental benchmark, replacing batch normalization with layer normalization helped most replay methods so much that "it can overshadow the choice of the algorithm itself" ([Qiao et al., 2024][tscil], p. 7).

### Windows must not cross period boundaries

Models read [windows](../data-preparation/windows.md). A window that starts in period $k$ and ends in period $k + 1$ belongs to neither: trained on in period $k$, it leaks the next period ([splitting](../data-preparation/splitting.md)); trained on in period $k + 1$, it brings back old data. Cutting windows inside each period avoids both, at the cost of the windows that straddle a boundary.

**A worked example.** A series of 3,200 steps in four periods of 800, windows of $W = 24$ steps, stride 1. Using the window count $\lfloor (T - W)/S \rfloor + 1$ ([windows](../data-preparation/windows.md#the-two-parameters-window-size-and-stride)):

- cut over the whole series: $3200 - 24 + 1 = 3177$ windows;
- cut inside each period: $4 \times (800 - 24 + 1) = 4 \times 777 = 3108$ windows;
- the difference, $69 = 3 \times 23$, is the $W - 1 = 23$ windows straddling each of the 3 boundaries, about 2% here, more with long windows and short periods.

## How it is evaluated

A continual forecaster or detector can be asked different questions, and each evaluation answers one ([splitting](../data-preparation/splitting.md#mitigations) shows the schemes):

| Evaluation | How | Answers |
|---|---|---|
| **Final test block** | train on all periods, test once on the end of the series | does the final model predict what comes next? |
| **Prequential** (test-then-train) | score each new piece before learning from it; average the errors | how well did the model do along the way, as deployed? |
| **Transfer matrix over periods** | after each period, test on a held-out part of every period | what is kept, what is forgotten, how ready is it for the next? |

- **Online forecasting uses prequential evaluation.** "There is no separation of training and evaluation"; the model "is commonly evaluated by its accumulated errors throughout learning" ([Pham et al., 2023][fsnet], pp. 2–3), and so "we do not need a separate test set for evaluation" (p. 4).
- **One test block can mislead:** in FSNet's runs, drifts "appear at the early stage of learning, mostly in the first 40% of data", which "shows that the traditional batch training is often too optimistic by only testing the model on the last data segment" ([Pham et al., 2023][fsnet], p. 8).
- **The transfer matrix is used for periods and concepts too:** lifelong anomaly detection evaluates "on all testing sets $E_j$ from all concepts (previous, current, and future)", filling a matrix $R$ of AUROC (area under the receiver operating characteristic curve) values from which it computes backward and forward transfer ([Faber et al., 2024][lad], p. 7; [transfer matrix](../../learning/continual-learning/transfer-matrix.md)).

![Grouped bars of mean squared error, log scale, for the run in the figure above. Final test block (last period only): sequential fine-tuning 0.10, replay 0.24, joint training 0.44. Prequential (each period before training on it): 1.84, 1.57, 1.05. Every period (transfer matrix, last row): 4.52, 0.44, 0.26](assets/three-questions.png)

The same three runs, scored three ways:

- **Final test block:** sequential fine-tuning wins, since it fits the newest regime best.
- **Every period:** it loses by a factor of 10 to replay, since it forgot regimes A and B.
- **Prequential:** the same ranking as every period, with a smaller gap (1.84 against 1.57); here each period's held-out part is scored before training on it (periods 2 to 4: period 1 would meet an untrained model), and the cost of meeting A again shows up.

In this computation, joint training is fitted exactly by least squares, while the other two take 300 gradient steps per period; that is part of why joint training loses on the final block.

So a result means little without saying which question it answers.

## Published approaches

A short map. Each belongs to one of the generic [families](../../learning/continual-learning/continual-learning.md#the-families-of-methods), sometimes with fast adaptation added.

| Approach | Problem it targets | Family | What it shows |
|---|---|---|---|
| **FSNet** ([Pham et al., 2023][fsnet]) | online forecasting under new and recurring patterns, without task boundaries | architecture: a per-layer adapter for fast learning, plus an associative memory that stores and recalls past adaptations (pp. 2, 4) | on a synthetic series of abrupt, recurring autoregressive regimes, cumulative MSE (mean squared error) at horizon 24 of 1.299, against 3.375 for experience replay and 3.904 for plain online training (Table 1, p. 7) |
| **Experience replay and variants in online forecasting** (in [Pham et al., 2023][fsnet]) | the same | replay | "strong competitors" that "significantly improve over the simple TCN strategies", but "still cannot work well under multiple task switches" (p. 7); and "storing the original data may not apply in many domains" (p. 8). (TCN: temporal convolutional network.) |
| **OneNet** (Online Ensembling Network; [Zhang et al., 2023][onenet]) | online forecasting under concept drift, when the best model changes over time | several models combined: one models time, one models the links between variables, with weights updated online (p. 3) | "neither of the two data assumptions holds true for the entire time series", so "online time series forecasting should go beyond parameter updating" (p. 2); average cumulative MSE 53.1% lower than the state of the art (p. 3) |
| **Time-series class-incremental benchmark** ([Qiao et al., 2024][tscil]) | classification with new classes per task | replay and regularization compared | replay methods "stably outperform" regularization ones (p. 6); layer normalization instead of batch normalization "significantly alleviates the stability-plasticity dilemma" (p. 9) |
| **Lifelong anomaly detection** ([Faber et al., 2024][lad]) | anomaly detection whose normal behavior evolves and recurs | replay (against a naive update and one expert per concept) | scenarios by what is known: concept identity and boundaries, boundaries only, or neither (p. 6); replay beat the naive update in AUROC in 54 of 60 cases (p. 11) |
| **Survey of continual learning on sensor series** ([Ao and Fayek, 2023][ao]) | forecasting, classification and anomaly detection on sensor data | all three classic families | EWC (elastic weight consolidation) and online EWC for fault prediction and anomaly detection in manufacturing; generative replay for network anomaly detection (Section 3.1) |

The families line up with the [generic ones](../../learning/continual-learning/continual-learning.md#the-families-of-methods): [replay](../../learning/continual-learning/replay.md), [regularization](../../learning/continual-learning/regularization.md), [parameter isolation](../../learning/continual-learning/parameter-isolation.md); combining whole models, as OneNet does at the level of predictions, has a weight-space counterpart in [continual merging](../../learning/continual-learning/model-merging/continual-merging.md). Placing FSNet under architecture and OneNet under combined models is our reading; the papers describe them in their own terms.

Two notes on the anomaly-detection sources:

- **Their concepts are not consecutive periods.** The lifelong anomaly-detection scenarios are built by clustering a dataset into concepts and pairing each with anomalies (pp. 7–8), on network-traffic and energy-plant data (p. 8).
- **Online anomaly detection usually accepts forgetting:** "the underlying assumption is that only the most recent information is required", and forgetting "is a desirable property that allows the model to prevent obsolescence" ([Faber et al., 2024][lad], p. 4). Lifelong learning questions that assumption when old conditions recur.

## Limits of current practice

As the sources state them:

- **Little work outside classification.** "With most recent research focusing on the CL applications for classification tasks, this lack of attention may hinder time series applications like renewable energy forecasting" ([Ao and Fayek, 2023][ao], Section 3). For anomaly detection, lifelong learning "is mainly dedicated to proposing new model update strategies in image classification and reinforcement learning domains" ([Faber et al., 2024][lad], p. 1).
- **Inconsistent protocols.** Time-series class-incremental studies differ in "datasets, learning protocols, evaluation schemes and backbones", and some practices "related to data normalization and hyperparameter tuning even violate the fundamental principles of CIL" (class-incremental learning) ([Qiao et al., 2024][tscil], p. 3).
- **Normalization is unsettled.** Instance normalization helps robustness but can slow adaptation, which "prompts further exploration of whether there exists a normalization technique that can mitigate distribution shifts while enabling rapid adaptation" ([Zhang et al., 2023][onenet], p. 10).
- **Stored data are not always allowed.** Replay is the strongest family in these benchmarks, but series tied to people raise privacy limits ([Qiao et al., 2024][tscil], p. 3; [Pham et al., 2023][fsnet], p. 8).
- **Scale.** Many works "may not often consider the scalability issue in potential applications, which may have a very large number of sub-tasks" ([Ao and Fayek, 2023][ao], Section 3).

## Key points

- **Three framings:** consecutive periods of one series (domain-incremental, or data-incremental without drift), several series in turn (domain-, task- or class-incremental), and step-by-step online learning (task-free).
- **What is special:** correlated neighboring periods, drift between them, regimes that recur (where forgetting costs most), no task labels at test time, normalization statistics that move, and windows that must stay inside a period.
- **Statistics come from the past only:** the whole-series z-score leaks the future; warm-up statistics go stale; per-window normalization can slow adaptation.
- **Evaluation:** a final test block asks "what comes next?", prequential evaluation asks "how did it do along the way?", the transfer matrix over periods asks "what is kept?"; one method can win the first and lose the last.
- **Published work** maps onto the generic families: replay is strong and simple, FSNet adds fast adaptation and a memory of recurring patterns, OneNet combines models; anomaly detection and forecasting are less studied than classification.

## Sources

- Pham, Q., Liu, C., Sahoo, D., and Hoi, S. C. H. (2023), [Learning Fast and Slow for Online Time Series Forecasting][fsnet], ICLR 2023; arXiv:2202.11672 (v2): batch versus streaming data and recurring patterns (pp. 1–2), the task-free online formulation and stationary segments (pp. 2–4), prequential evaluation (pp. 2–4), the adapter and memory (pp. 2, 4), warm-up and normalization (p. 7), results and baselines (Table 1, p. 7), drifts early in the data and the cost of storing data (p. 8). Read on 2026-12-02.
- Zhang, Y.-F., Wen, Q., Wang, X., Chen, W., Sun, L., Zhang, Z., Wang, L., Jin, R., and Tan, T. (2023), [OneNet: Enhancing Time Series Forecasting Models under Concept Drift by Online Ensembling][onenet], NeurIPS 2023; arXiv:2309.12659 (v1): the motivation (p. 2), the two models and the 53.1% figure (p. 3), instance normalization and adaptation (pp. 9–10). Read on 2026-12-02.
- Qiao, Z., Pham, Q., Cao, Z., Le, H. H., Suganthan, P. N., Jiang, X., and Ramasamy, S. (2024), [Class-incremental Learning for Time Series: Benchmark and Evaluation][tscil], KDD 2024; arXiv:2402.12035 (v2): new classes in time-series classification (p. 1), evaluation without task identifiers, privacy and inconsistent practices (p. 3), whole-dataset normalization and the instance-wise alternative (p. 4), replay versus regularization (p. 6), batch versus layer normalization (pp. 7, 9). Read on 2026-12-02.
- Faber, K., Corizzo, R., Sniezynski, B., and Japkowicz, N. (2024), [Lifelong Continual Learning for Anomaly Detection: New Challenges, Perspectives, and Insights][lad], IEEE Access; arXiv:2303.07557 (v2): the gap in research (pp. 1–2), forgetting accepted in online anomaly detection (p. 4), false positives on recurring patterns (p. 5), the three scenarios (p. 6), the scenario design and the evaluation matrix (p. 7), the clustered concepts and the datasets (p. 8), the experts upper bound (p. 9), replay results (p. 11). Read on 2026-12-02.
- Ao, S.-I., and Fayek, H. (2023), [Continual Deep Learning for Time Series Modeling][ao], Sensors 23(16), 7167 (survey; read in full text on Europe PMC): non-stationarity and forgetting (Abstract), the classic families on sensor series, the anomaly-detection examples and users (Section 3.1), clinical sites (Section 3.2), the focus on classification and scalability (Section 3). Read on 2026-12-02.
- [lu2018learning](../../../literature/lu2018learning.md): recurring concepts (p. 3).

[fsnet]: https://arxiv.org/abs/2202.11672
[onenet]: https://arxiv.org/abs/2309.12659
[tscil]: https://arxiv.org/abs/2402.12035
[lad]: https://arxiv.org/abs/2303.07557
[ao]: https://doi.org/10.3390/s23167167
