# Training

**In one sentence:** the original model is tuned once per dataset on its own validation tail; every fine-tuning run, in every method, then gets the same budget; and each method's own setting, such as how strongly task vectors are added, is tuned on the validation tails the scenario allows.

- **Status:** chosen for the protocol.
- **Builds on:** [training neural networks](../../knowledge/learning/training-neural-networks.md), [model selection](../../knowledge/evaluation/model-selection.md), [model selection in time series](../../knowledge/time-series/evaluation/model-selection-in-time-series.md), [masked autoencoder](../../knowledge/models/masked-autoencoder.md), the [update methods](../update-methods.md).

## The original model

The masked autoencoder is tuned once per dataset, on the **base segment's validation tail only**, then fixed for every method. TimesNet isn't tuned ([below](#timesnet)).

- **In forecasting, tuning uses the cut at 80%** ([rolling origin](rolling-origin.md)), and its result serves all three cuts. That cut's base segment is the earliest, and lies before every held-out part of the other two, so no setting is chosen on data that another cut tests on.
- **In SMD, each machine is tuned on its own,** since each has its own original model.

The search starts from these settings and tries a few values around them, with one seed:

| Setting | Forecasting: starting point | Anomaly detection: starting point | Values tried |
|---|---|---|---|
| Encoder | 3 layers, width 128, 4 attention heads | 2 layers, width 128, 2 heads | 2 or 3 layers; width 64, 128 or 256 |
| Decoder | 2 layers, width 64, 4 heads | 1 layer, width 128, 2 heads | fixed |
| Patch length | 4 | 5 | fixed ([windows](windows.md#for-the-masked-autoencoder)) |
| Hidden patches | the 6 predicted ones | 80% of the patches, at random | fixed |
| Learning rate | 10⁻³ | 10⁻⁴ | the starting point, or 3 times smaller |
| Weight decay (AdamW) | 10⁻⁴ | 10⁻² | fixed |
| Batch size | 128 | 64 | fixed |
| Gradient clipping, global norm | 1.0 | 0.5 | fixed |
| Schedule | 10% warmup, then cosine decay | the same | fixed |
| Epochs, at most | 100 | 300 | fixed |
| Early stopping | after 15 epochs without improvement, keeping the best checkpoint | after 30 | fixed |

The concepts (AdamW, schedules, [gradient clipping](../../knowledge/learning/training-neural-networks.md#gradient-clipping), [early stopping](../../knowledge/learning/training-neural-networks.md#early-stopping)) are in the knowledge doc on training neural networks.

### TimesNet

TimesNet keeps the settings of the library's scripts ([RD-0004](../../decisions/RD-0004-second-architecture.md)), except how long it trains and how the learning rate falls:

| Setting | Forecasting | Anomaly detection |
|---|---|---|
| Layers, width, periods | the published ones ([models](../models.md#timesnet)) | the published ones |
| Learning rate | 10⁻⁴ | 10⁻⁴ |
| Batch size | 32 | 128 |
| Optimizer | Adam, without weight decay | the same |
| Schedule and gradient clipping | as the masked autoencoder | the same |
| Dropout | 0.1 | 0.1 |
| Epochs and early stopping | the same limits as the masked autoencoder | the same |

- **Why not the published epochs:** the scripts train for 10 epochs at most, 3 on PSM and SWaT, on a benchmark's whole training part. A base segment here is much smaller, so the same number of epochs would be far fewer training steps. Early stopping decides when to stop instead.
- **Why not the published schedule:** it halves the learning rate after every epoch, which would stop the training after about ten of them.
- **The library's reference run** keeps the published epochs ([time-series-library.md](../time-series-library.md)).

## Every fine-tuning run

The same budget for every method that fine-tunes: windowed fine-tuning, sequential fine-tuning and its forms, running-average fine-tuning, experience replay, and the fine-tuning that produces each task vector.

| Setting | Forecasting | Anomaly detection |
|---|---|---|
| Learning rate | a tenth of the original model's, unless the [check in e0001](../experiments/e0001-references-and-headroom.md#the-fine-tuning-learning-rate) finds a third or the whole better | the same rule |
| Epochs, at most | 30 | 50 |
| Early stopping | after 10 epochs without improvement, on the validation tail of the data it trains on | the same |

**One epoch** is one pass over the windows of the new data: the current data dump, or the pooled ones in windowed fine-tuning.

- **In experience replay** half of each batch is old data, so one pass over the new windows takes twice the steps of sequential fine-tuning: 8 instead of 4 on one ETTh1 data dump. The alternative, the same number of steps, would show it only half of the new windows. Both methods see the new data equally often; what replay costs more is shown in its [cost](metrics.md#cost).
- **The number of steps** and of windows processed is recorded for every run.

Everything else is as for the original model. Joint training uses the original model's recipe, on all the training parts kept, stopping on the average error of their validation tails, each tail counting the same.

## Each method's own settings

The methods and the full names of their forms are in [update methods](../update-methods.md#forms-of-the-methods).

Besides the training budget, most methods have a setting of their own, such as how strongly task vectors are added. It is chosen on the validation tails the scenario allows ([scenarios](../scenarios.md)): all of them when all data is kept, only the current data dump's when no old data is kept.

**Task arithmetic, standard form.** The merged model adds the task vectors to the original model, each with a weight:

$$\theta = \theta_0 + \alpha \sum_{i=1}^{n} w_i \tau_i, \qquad w_i \propto \gamma^{\,n-i}, \qquad \sum_i w_i = 1$$

- $\theta_0$ is the original model, $\tau_i$ the task vector of data dump $i$, and $n$ the newest one.
- $\alpha$ is the **total strength**: with $\alpha = 1$ the merge adds the weighted average of the task vectors; when they all weigh the same, $\alpha = n$ adds their plain sum.
- $\gamma$ is the **recency factor**: each task vector weighs $\gamma$ times the next, newer one; with $\gamma = 1$ they all weigh the same.

| Method | What is tuned | Values tried |
|---|---|---|
| Task arithmetic, standard form | total strength $\alpha$; recency factor $\gamma$ | 10 values of $\alpha$ from 0.1 to $n$, evenly spaced on a log scale; $\gamma$ = 1, 0.9, 0.7 or 0.5 |
| Running merge | total strength $\alpha$ | the same 10 strengths, with equal weights, so it gives the same models as the form with equal weights and is run only once: only the sum and the number of task vectors are stored, so they can't be weighed by age |
| TIES | total strength | keeps the 20% largest changes of each task vector, and tries the same 10 strengths as the standard form |
| TSV | total strength | keeps $1/n$ of each task vector's singular components, and tries 10 strengths from 0.1 to 3, evenly spaced on a log scale |
| OPCM | the projection threshold | 0.3, 0.5 or 0.7; it computes its own strength |
| The coefficient of BECAME | none: its formula gives the weight | — |
| DARE | the share of changes dropped, on top of the standard form | 0.3, 0.5, 0.7 or 0.9; it needs small changes in the weights, so the size of our task vectors is measured first ([yu2024language](../../literature/yu2024language.md)). It is tried even if they are larger, and the result says so |
| L2-SP and EWC | the strength $\lambda$ of the penalty | 0.001, 0.01, 0.1 or 1, one chain of models per value ([how it is chosen](../how-experiments-run.md#choosing-a-setting-for-each-scenario); [below](#the-penalty-and-the-importance-of-each-weight)) |
| Running-average fine-tuning | the weight $w$ of the newest model in the average | 0.2, 0.5 or 0.8; the higher, the more the average follows the latest data dump |
| Experience replay | none: half of each batch comes from the buffer, 10% of the old windows | — ([scenarios](../scenarios.md#the-limits-in-numbers)) |

### Where the merging values come from

- **TIES:** keeping 20% is the paper's recipe. Its changes are averaged, not summed, so a strength of 1 means about the same as in the standard form ([yadav2023ties](../../literature/yadav2023ties.md)).
- **TSV:** the share $1/n$ and the range up to 3 are the paper's ([gargiulo2025task](../../literature/gargiulo2025task.md)).
- **OPCM:** the paper uses 0.5 in every experiment and studies 0.1 to 1 ([tang2025merging](../../literature/tang2025merging.md)).

### The penalty and the importance of each weight

L2-SP and EWC add $\frac{\lambda}{2} \sum_j F_j (\theta_j - \theta_j^{\text{prev}})^2$ to the training error: the distance of each weight from the previous model, times that weight's importance $F_j$ ([regularization](../../knowledge/learning/continual-learning/regularization.md)).

- **In L2-SP** every importance is 1.
- **In EWC** it is the [Fisher information](../../knowledge/learning/continual-learning/model-merging/fisher-information.md), rescaled so that its average over the weights is 1. The same $\lambda$ then means about the same in both.
- **How the Fisher information is measured,** for EWC and BECAME: on up to 1,000 training windows of the data dump, drawn at random, the gradient of the error is taken one window at a time and squared, then averaged. BECAME uses it without rescaling.
- **With several data dumps,** EWC adds up the importances measured on the base segment and on every data dump seen so far, so only one sum is stored, then rescales it.
- **Why one chain per $\lambda$:** if every update started from the chain chosen last, the choice would change what is trained next, and every scenario, with its own validation tails, would need its own runs.
- **The range of $\lambda$ has no source:** it is this work's starting guess. It is checked on ETTh1 first, and extended by one value if the best is at an end ([the rule](../how-experiments-run.md#choosing-a-setting-for-each-scenario)).

### BECAME's coefficient, step by step

The paper merges a model trained from the previous merge into that merge ([li2025became](../../literature/li2025became.md), Eq. 20). Here the new model is the original one fine-tuned on the data dump, $\theta_0 + \tau_t$, so that it uses the same task vectors as the other forms. This is an adaptation, and is reported as one.

Starting from $\theta^{(0)} = \theta_0$, after each data dump $t$:

1. $\Delta_t = (\theta_0 + \tau_t) - \theta^{(t-1)}$: the way from the last merge to the new model.
2. $F_t$: the Fisher information of data dump $t$, measured at the new model $\theta_0 + \tau_t$.
3. $\Lambda_{t-1} = \sum_{i=0}^{t-1} F'_i$: the Fisher information of everything before, each measured at the merge of its own time, $\theta^{(i)}$. The first term, $F'_0$, is the **base segment's,** at $\theta_0$.
4. The coefficient: $$\lambda_t = \frac{\Delta_t^\top F_t \, \Delta_t}{\Delta_t^\top (F_t + \Lambda_{t-1}) \, \Delta_t}$$
5. The merge: $\theta^{(t)} = \theta^{(t-1)} + \lambda_t \Delta_t$.

- **Why the base segment counts as the first task:** without its term, $\Lambda_0$ would be zero and $\lambda_1 = 1$: the first merge would simply be the model fine-tuned on the first data dump, and the original model would be forgotten.
- **Two measurements per data dump:** $F_t$ at the new model, for step 4, and $F'_t$ at the merge, for the later sums. Both use the data dump while it is still there, so the form also works when no old data is kept.
- **$F$ is the diagonal only,** one number per weight, so each product is a sum over the weights of $F_j \Delta_j^2$.

In anomaly detection without labels, every choice is made on the reconstruction error of the validation tails; with a few labels, on how well those are found ([scenarios](../scenarios.md#labels-for-anomaly-detection)).

## Seeds

Which seeds are used, what each one controls and whether a run repeats exactly are in [seeds and repeatability](seeds.md).

## A limit: the model's size

The original model's size is tuned on the base segment, then used for every method, joint training included, which trains on several times more data. A larger model might serve joint training better, so its score may be a little lower than it could be. It is kept, because task vectors and joint training can be compared only on the same architecture.
