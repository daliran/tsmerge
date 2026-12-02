# Model merging

**In one sentence:** model merging combines several trained models into a single model by combining their weights, not their outputs, so the result runs as fast as one model; it works for models of the same architecture fine-tuned from the same pre-trained model, and its rules differ in how they weigh, filter or project the models' changes.

- **Builds on:**
  - [Parameter isolation](../parameter-isolation.md)
  - [Loss landscape](loss-landscape.md)
  - [Fisher information](fisher-information.md)
  - [Task arithmetic](task-arithmetic.md)
- **Used by:** [Interference reduction](interference-reduction.md), [Continual merging](continual-merging.md), [Co-observation](../co-observation.md).

## The idea

Fine-tuning one pre-trained model on many tasks leaves many specialists: one copy of the model per task. Keeping them all is costly, and so is choosing which one to run. There are two ways to turn them into one system:

- **Ensemble:** run every model and average their outputs. It costs as many models as there are, at every prediction ([Wortsman et al., 2022][soups], Table 2).
- **Merge:** combine the weights into one set of weights, and run that single model. The cost at prediction time is that of one model ([Wortsman et al., 2022][soups], Table 2).

Merging is usually done "without performing additional training" ([Yadav et al., 2023][ties], abstract), and many rules need neither the training data nor more than a small validation set.

![Diagram: a pre-trained model θ₀ is fine-tuned into three models, on tasks A, B and C. An ensemble runs all three and averages their outputs, keeping and running 3 models. A merging rule combines their weights, using θ₀ as the start for rules on task vectors, into one merged model, kept and run alone](assets/merging-vs-ensemble.png)

*Source: [assets/merging-vs-ensemble.mmd](assets/merging-vs-ensemble.mmd)*

- **Both start from the same place:** the three specialists share the pre-trained model, which is what makes their weights comparable.
- **Rules on task vectors** work on the differences from the pre-trained model, so they need it too.

## What merging needs

- **The same architecture:** weights are combined entry by entry, so every model must have the same weights in the same places ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 8).
- **The same starting point:** merging is "generally only feasible when the models being averaged share a common architecture and initialization" ([Matena and Raffel, 2022][fisher], Section 1). Models fine-tuned from one pre-trained model sit in one basin of the [loss landscape](loss-landscape.md), so the points between them stay good; from different random starts, they don't.
- **Matching outputs:** a model with a task-specific output layer has weights the others lack. Common practice freezes the output layers, or keeps one per task and merges only the shared body ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 3; [tang2025merging](../../../../literature/tang2025merging.md), p. 3).

## The families of rules

Write $\theta_0$ for the pre-trained weights, $\theta_1, \dots, \theta_T$ for the fine-tuned ones, and $\tau_t = \theta_t - \theta_0$ for the task vectors.

| Family | Rule, in short | Needs | Doc |
|---|---|---|---|
| **Simple averaging** (uniform soup) | $\frac{1}{T} \sum_t \theta_t$ | the models | below |
| **Greedy soup** | add models to the average one by one, keep each only if validation accuracy doesn't drop | validation data | below |
| **Task arithmetic** | $\theta_0 + \lambda \sum_t \tau_t$ | $\theta_0$; validation data for $\lambda$ | [task arithmetic](task-arithmetic.md) |
| **Importance-weighted** | weigh each weight of each model by its Fisher information (Fisher merging), or by its inputs' statistics (RegMean, solving a least-squares problem per layer) | some data per model | [Fisher information](fisher-information.md) |
| **Interference-reducing** | filter, rescale or project the task vectors before adding them: TIES, DARE, Iso-C, TSV | $\theta_0$; often validation data | [interference reduction](interference-reduction.md) |
| **Continual** | merge models one at a time as they arrive, keeping only the merged one | $\theta_0$, the running merged model | [continual merging](continual-merging.md) |
| **Merging-aware fine-tuning** | change the fine-tuning so the task vectors add up better, e.g. linearized fine-tuning, or a curvature penalty | the fine-tuning itself | [task arithmetic](task-arithmetic.md#why-it-works-weight-disentanglement) |

(RegMean as described in [Yadav et al., 2023][ties], Section 5; the merging-aware rows from [ortizjimenez2023task](../../../../literature/ortizjimenez2023task.md), pp. 6–7, and [porrello2026dataless](../../../../literature/porrello2026dataless.md), pp. 1–5.)

### Simple averaging and model soups

The plainest rule is the average of the weights. Its first use for fine-tuned models was to combine runs of the **same** task with different hyperparameters (learning rate, data augmentation, training length): a **model soup** ([Wortsman et al., 2022][soups], Section 2).

On ImageNet, with 72 fine-tunings of one CLIP (Contrastive Language-Image Pre-training) image model ([Wortsman et al., 2022][soups], Section 3.3.1, Table 3):

| Model | ImageNet accuracy (%) |
|---|---|
| best single fine-tuned model | 80.38 |
| uniform soup (average of all 72) | 79.97 |
| greedy soup | 81.03 |
| ensemble of all (runs every model) | 81.19 |

- The **greedy soup** sorts the models by validation accuracy and adds each to the average only if validation accuracy doesn't drop, so it "can be no worse than the best individual model on the held-out validation set" ([Wortsman et al., 2022][soups], Section 2).
- The uniform soup is hurt by poor members; greedy selection skips models that may lie in another basin ([Wortsman et al., 2022][soups], Sections 1–2).
- The soup gets close to the ensemble at the cost of one model.

### From the same task to different tasks

Averaging models of **different** tasks is harder: each task vector pulls the weights its own way, and the merged model is a compromise. The simple average is task arithmetic with $\lambda = 1/T$; task arithmetic lets $\lambda$ be tuned, and the other families change what is added.

## How the families compare

On one benchmark, the same image tasks merged with several rules (a CLIP image model with a ViT-B/16 (Vision Transformer) encoder, from [Marczak et al., 2025][iso], Table 1):

![Average accuracy against the number of image tasks merged, 8, 14 and 20. One fine-tuned model per task: 94.6, 92.8, 93.2. Iso-CTS: 91.1, 86.4, 82.4. Iso-C: 90.6, 84.8, 79.6. TSV-M: 89.0, 84.6, 80.6. TIES: 79.7, 73.2, 68.2. Task arithmetic: 75.4, 70.5, 65.8. Weight averaging: 72.2, 69.5, 65.3. The pre-trained model alone: 55.3, 61.3, 59.7](assets/merging-methods.png)

- **Every rule loses accuracy as tasks are added,** while separate models don't: more tasks, more interference.
- **Rules that look at the structure of each layer's update** (TSV-M, Iso-C, Iso-CTS) close much of the gap that averaging and task arithmetic leave: at 8 tasks, 91.1% against 75.4%.
- **Simple averaging and task arithmetic are close,** and TIES, which filters each weight's changes, sits between them and the structural rules.

Against training one model on all tasks at once, on 8 image tasks with a ViT-B/32 model ([Yadav et al., 2023][ties], Table 1):

| Model | Average accuracy (%) |
|---|---|
| one fine-tuned model per task | 90.5 |
| one model trained on all tasks together | 88.9 |
| TIES | 73.6 |
| task arithmetic | 70.1 |
| Fisher merging | 68.3 |
| simple averaging | 65.8 |

(The merging rules here use a validation set to set their coefficients, except simple averaging.)

## Limits

- **The gap grows with the number of tasks,** and stays below training on all the data, as the tables show.
- **Shared start and architecture are required;** models trained from different random starts don't merge this way ([loss landscape](loss-landscape.md)).
- **Coefficients usually need validation data,** so merging is free of training data but rarely of all data ([task arithmetic](task-arithmetic.md)).
- **Not everything an ensemble gives:** soups don't improve calibration, the match between confidence and accuracy, as ensembles do ([Wortsman et al., 2022][soups], Section 5).
- **Gains depend on pre-training:** soups help less on a model pre-trained on a smaller dataset ([Wortsman et al., 2022][soups], Section 5).

## Key points

- **Merging** combines models' weights into one model, running at the cost of one; an **ensemble** combines their outputs, at the cost of all.
- It needs the **same architecture** and the **same pre-trained start**, so the models share a basin of the loss landscape.
- The **families:** simple averaging and soups, task arithmetic, importance-weighted (Fisher merging, RegMean), interference-reducing (TIES, DARE, Iso-C, TSV), continual merging, and fine-tuning made for merging.
- Every rule **loses accuracy as tasks are added**; the best ones work on the structure of each layer's update.
- Merged models stay **below joint training** on all the data: 73.6% against 88.9% for the best rule in one comparison on 8 tasks.

## Sources

- Wortsman, M., et al. (2022), [Model soups: averaging weights of multiple fine-tuned models improves accuracy without increasing inference time][soups], arXiv:2203.05482 (v3): ensembles and soups and their cost (Table 2), uniform and greedy soups (Section 2), ImageNet results (Section 3.3.1, Table 3), different basins (Section 1), calibration and smaller pre-training (Section 5). Read on 2026-12-02.
- Yadav, P., et al. (2023), [TIES-Merging: Resolving Interference When Merging Models][ties], arXiv:2306.01708: merging without additional training (abstract), RegMean and the other baselines (Section 5), the comparison with multi-task training (Table 1). Read on 2026-12-02.
- Matena, M., Raffel, C. (2022), [Merging Models with Fisher-Weighted Averaging][fisher], arXiv:2111.09832: merging needs a common architecture and initialization (Section 1). Read on 2026-12-02.
- Marczak, D., et al. (2025), [No Task Left Behind: Isotropic Model Merging with Common and Task-Specific Subspaces][iso], arXiv:2502.04959 (v3): the comparison of merging rules on 8, 14 and 20 tasks (Table 1). Read on 2026-12-02.
- [ilharco2023editing](../../../../literature/ilharco2023editing.md): same architecture (p. 8), frozen heads (p. 3).
- [tang2025merging](../../../../literature/tang2025merging.md): task-specific heads kept apart from the merged body (p. 3).
- [ortizjimenez2023task](../../../../literature/ortizjimenez2023task.md), [porrello2026dataless](../../../../literature/porrello2026dataless.md): fine-tuning designed for merging.

[soups]: https://arxiv.org/abs/2203.05482
[ties]: https://arxiv.org/abs/2306.01708
[fisher]: https://arxiv.org/abs/2111.09832
[iso]: https://arxiv.org/abs/2502.04959
