# Training

**In one sentence:** the original model is tuned once per dataset on its own validation tail; every fine-tuning run, in every method, then gets the same budget; and each method's own setting, such as how strongly task vectors are added, is tuned on the validation tails the scenario allows.

- **Status:** chosen for the protocol.
- **Builds on:** [training neural networks](../../knowledge/learning/training-neural-networks.md), [model selection](../../knowledge/evaluation/model-selection.md), [model selection in time series](../../knowledge/time-series/evaluation/model-selection-in-time-series.md), [masked autoencoder](../../knowledge/models/masked-autoencoder.md), the [update methods](../update-methods.md).

## The original model

The masked autoencoder is tuned once per dataset, on the **base segment's validation tail only**, then fixed for every method. TimesNet keeps its published settings ([RD-0004](../../decisions/RD-0004-second-architecture.md)).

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

## Every fine-tuning run

The same budget for every method that fine-tunes: windowed fine-tuning, sequential fine-tuning and its forms, running-average fine-tuning, experience replay, and the fine-tuning that produces each task vector.

| Setting | Forecasting | Anomaly detection |
|---|---|---|
| Learning rate | a tenth of the original model's | the same rule |
| Epochs, at most | 30 | 50 |
| Early stopping | after 10 epochs without improvement, on the validation tail of the data it trains on | the same |

Everything else is as for the original model. Joint training uses the original model's recipe, on all the training parts kept, stopping on all their tails together.

## Each method's own settings

Besides the training budget, most methods have a setting of their own, such as how strongly task vectors are added. It is chosen on the validation tails the scenario allows ([scenarios](../scenarios.md)): all of them when all data is kept, only the current data dump's when no old data is kept.

**Task arithmetic, standard form.** The merged model adds the task vectors to the original model, each with a weight:

$$\theta = \theta_0 + \alpha \sum_{i=1}^{n} w_i \tau_i, \qquad w_i \propto \gamma^{\,n-i}, \qquad \sum_i w_i = 1$$

- $\theta_0$ is the original model, $\tau_i$ the task vector of data dump $i$, and $n$ the newest one.
- $\alpha$ is the **total strength**: with $\alpha = 1$ the merge adds the average of the task vectors, with $\alpha = n$ their plain sum.
- $\gamma$ is the **recency factor**: each task vector weighs $\gamma$ times the next, newer one; with $\gamma = 1$ they all weigh the same.

| Method | What is tuned | Values tried |
|---|---|---|
| Task arithmetic, standard form | total strength $\alpha$; recency factor $\gamma$ | 10 values of $\alpha$ from 0.1 to $n$, evenly spaced on a log scale; $\gamma$ = 1, 0.9, 0.7 or 0.5 |
| TIES, TSV, OPCM, BECAME's coefficient | each its own strength | a grid around the values its paper uses: a strength means something different in each, since TIES averages the changes that agree while task arithmetic adds them ([yadav2023ties](../../literature/yadav2023ties.md); [gargiulo2025task](../../literature/gargiulo2025task.md)) |
| DARE | the share of changes dropped, on top of the standard form | 0.3, 0.5, 0.7 or 0.9; it needs small changes in the weights, so the size of our task vectors is measured first ([yu2024language](../../literature/yu2024language.md)) |
| L2-SP and EWC | the strength of the penalty | 4 values, a factor of 10 apart; chosen anew at each update, so on the tails available then |
| Running-average fine-tuning | the weight $w$ of the newest model in the average | 0.2, 0.5 or 0.8; the higher, the more the average follows the latest data dump |
| Experience replay | none: half of each batch comes from the buffer | — ([scenarios](../scenarios.md#the-limits-in-numbers)) |

In anomaly detection without labels, every choice is made on the reconstruction error of the validation tails; with a few labels, on how well those are found ([scenarios](../scenarios.md#labels-for-anomaly-detection)).

## Seeds

The same seed fixes the starting weights, the order of the batches and the hidden patches. Five seeds for single-cut comparisons and in anomaly detection; three per cut in the final forecasting comparisons ([when a difference is real](comparing.md)).
