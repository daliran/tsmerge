# Task arithmetic

**In one sentence:** the change fine-tuning makes to a pre-trained model's weights, the task vector, can be treated as a direction to move along: adding several task vectors to the pre-trained weights gives one model for several tasks, scaling sets how far to move, and subtracting one makes the model worse at that task.

- **Builds on:** [Pretraining and fine-tuning](../../pretraining-and-fine-tuning.md), [Parameter-efficient fine-tuning](../../parameter-efficient-fine-tuning.md), [Weight-space geometry](weight-space-geometry.md).
- **Used by:**
  - [Interference](../interference.md)
  - [Model merging](model-merging.md)
  - [Interference reduction](interference-reduction.md)
  - [Continual merging](continual-merging.md)

## Words used here

- **Task vector** $\tau$: fine-tuned weights minus pre-trained weights, $\tau_t = \theta^t_{\text{ft}} - \theta_{\text{pre}}$ ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 2). It has one entry per weight of the model.
- **Scaling coefficient** $\lambda$: how much of a task vector, or of a sum of them, is applied.
- **Control task:** a task the edit should leave alone, checked to make sure nothing else broke.

## The idea

Fine-tune one pre-trained model on task A and, separately, on task B. Each fine-tuning moves the weights from the same starting point; each move is an arrow in [weight space](weight-space-geometry.md). "A task vector specifies a direction in the weight space of a pre-trained model, such that movement in that direction improves performance on the task" ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 1).

If directions can be followed, they can be combined: follow both arrows and you may get a model good at both tasks, with no extra training and without the tasks' data. Follow an arrow backwards and you may remove what it added.

The edit is always the same operation, element by element on the weights ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 2):

$$\theta_{\text{new}} = \theta_{\text{pre}} + \lambda \, \tau_{\text{new}}$$

With a single task vector and $\lambda = 1$, this gives back the fine-tuned model exactly ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 2).

## The operations

| Operation | $\tau_{\text{new}}$ | Effect studied |
|---|---|---|
| **Addition** | $\tau_1 + \tau_2 + \dots + \tau_T$ | one model for several tasks |
| **Negation** | $-\tau$ | worse on the target task, little change on control tasks |
| **Analogy** | $\tau_C + (\tau_B - \tau_A)$ | better on a fourth task D, "A is to B as C is to D", with little or no data for D |

(From [ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 3.)

An example of an analogy: a sentiment task vector learned on one product-review site, plus the difference between plain language-modeling task vectors of a second site and of the first, gives a sentiment model for the second site without its labels ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 6).

### A worked example

A model with two weights, pre-trained at $\theta_{\text{pre}} = (1, 1)$:

1. Fine-tuned on A it reaches $(3, 1.5)$, so $\tau_A = (2, 0.5)$; fine-tuned on B it reaches $(0.5, 3)$, so $\tau_B = (-0.5, 2)$.
2. **Addition with $\lambda = 1$:** $(1, 1) + (1.5, 2.5) = (2.5, 3.5)$.
3. **Addition with $\lambda = 0.5$:** $(1, 1) + 0.5 \times (1.5, 2.5) = (1.75, 2.25)$, which is exactly the average of the two fine-tuned models, $((3 + 0.5)/2, (1.5 + 3)/2)$.
4. **Negation of A:** $(1, 1) - (2, 0.5) = (-1, 0.5)$.
5. **Angle:** $\tau_A \cdot \tau_B = -1 + 1 = 0$, so the two task vectors are orthogonal.

Step 3 holds in general: adding two task vectors with $\lambda = 0.5$ is the plain average of the two fine-tuned models ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 19). Task arithmetic is a linear combination of the pre-trained and fine-tuned weights ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 18).

![A plane with axes weight 1 and weight 2. From the pre-trained point (1, 1), task vector A reaches (3, 1.5) and task vector B reaches (0.5, 3), at right angles. Their sum with λ = 1 reaches (2.5, 3.5); with λ = 0.5 it reaches (1.75, 2.25), the average of A and B; negating A reaches (−1, 0.5)](assets/task-vector-operations.png)

- **Green:** all additions lie on one line from the pre-trained point; $\lambda$ chooses where on it.
- **Red:** negation goes the other way from the pre-trained point, away from what task A taught.

## Choosing the scaling coefficient λ

$\lambda$ is chosen on held-out validation data ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 2):

- **For addition:** one $\lambda$ for the whole sum, searched over $0, 0.05, 0.1, \dots, 1.0$. A coefficient per task vector "could improve performance", but trying all combinations is impractical beyond a few tasks ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 24).
- **For negation:** the largest $\lambda$ whose model keeps at least 95% of the pre-trained model's accuracy on the control task ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 19).

What was found:

- the best $\lambda$ varies, so it needs tuning case by case; values from 0.3 to 0.5 are close to best in many cases;
- the best $\lambda$ tends to decrease as more task vectors are added;
- past the best value, accuracy drops faster the more task vectors are added, so with many tasks a wrong $\lambda$ costs more ([ilharco2023editing](../../../../literature/ilharco2023editing.md), pp. 25–26, Figure 15).

In practice: search $\lambda$ on validation data every time, and expect a smaller best value, and a less forgiving one, as tasks are added.

## How well it works

![Left: normalized accuracy on 8 image tasks: one fine-tuned model per task 100; the sum of 2 task vectors 98.9 on average over pairs; the sum of all 8, 91.2; one model fine-tuned jointly on all 8, 99.4. Right: average accuracy on 8 tasks for one image model: from the pre-trained start, 48.4 without task vectors and 71.4 with the sum of the 8 task vectors; from a random start, 5.3 and 5.5, although each random-start model scores 48.5 on its own task](assets/ta-published.png)

- **Left, addition:** pairs keep 98.9% of the separate models' accuracy on average; all 8 together keep 91.2%; training one model on all 8 tasks at once reaches 99.4% ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 5, p. 25).
- **Right, the start matters:** from pre-trained weights, adding task vectors raises accuracy from 48.4% to 71.4%; from random weights, the models learn their tasks (48.5% each) but their sum stays at chance, 5.5% ([ortizjimenez2023task](../../../../literature/ortizjimenez2023task.md), Tables 1 and 3, pp. 4, 9).

**Normalized accuracy** compares each task's accuracy with that of the model fine-tuned on that task alone: a task's accuracy divided by its fine-tuned model's accuracy ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 5). For example, 80% on a task whose own fine-tuned model reaches 90% is $80 / 90 = 0.889$. One fine-tuned model per task therefore scores 1.0, i.e. 100%.

**Negation** works too: on the largest image model, subtracting the task vectors lowered accuracy on the target tasks from 64.8% to 19.0% on average, while accuracy on the control task, ImageNet, went from 75.5% to 72.9%. A random vector of the same size lowered the target accuracy only to 60.9%, with the same 72.9% on the control task ([ilharco2023editing](../../../../literature/ilharco2023editing.md), Table 1, p. 4).

## Why it works: weight disentanglement

Adding task vectors works when each task vector changes the model's outputs only on its own task's inputs, and leaves other inputs alone. This property is called **weight disentanglement**: "distinct directions in weight space govern separate, localized regions in function space associated with the tasks" ([Ortiz-Jimenez et al., 2023][ortiz], abstract; [ortizjimenez2023task](../../../../literature/ortizjimenez2023task.md), p. 5). In the authors' words, a model has the property "if adding τ_t does not modify the output of the model outside D_t", the inputs of task $t$ ([ortizjimenez2023task](../../../../literature/ortizjimenez2023task.md), p. 3).

What the authors found about it:

- **It is not linearity.** Image models of the CLIP (Contrastive Language-Image Pre-training) family don't fine-tune as linear functions of their weights, and the decomposition "does not imply linearity" ([ortizjimenez2023task](../../../../literature/ortizjimenez2023task.md), pp. 3–5).
- **It holds near the pre-trained weights:** the disentanglement error is small for small coefficients and grows beyond 1, which fits a best $\lambda$ "typically being less than 1" ([ortizjimenez2023task](../../../../literature/ortizjimenez2023task.md), p. 5).
- **It comes from pre-training:** from random initialization the disentanglement error is high everywhere, which explains the failure on the right of the figure; "task arithmetic is a property acquired during pre-training" ([ortizjimenez2023task](../../../../literature/ortizjimenez2023task.md), p. 9).
- **It can be strengthened:** fine-tuning a linearized model, i.e. the pre-trained model's first-order approximation around its weights, gives task vectors that add up to 5.8 points better, at about twice the training cost ([ortizjimenez2023task](../../../../literature/ortizjimenez2023task.md), p. 7, pp. 19–20).

The near-orthogonality of task vectors (cosine similarities mostly 0.01–0.06) was the first explanation offered, as a speculation ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 7); [weight-space geometry](weight-space-geometry.md) explains why it is suggestive but not sufficient.

## Limits

- **Same architecture and same pre-trained start:** the operations are element-wise on the weights ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 8).
- **No new parameters:** in the original experiments the classification heads were frozen, so every fine-tuned model has the same weights to combine; merging models with new task-specific heads was left open ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 3).
- **Interference grows with the number of tasks:** the gap to separate models, and to joint training (91.2% against 99.4% on 8 tasks), widens ([ilharco2023editing](../../../../literature/ilharco2023editing.md), pp. 25–26). Rules that reduce it are in [interference reduction](interference-reduction.md).
- **Not data-free in practice:** the operations need no training data, but choosing $\lambda$ needs validation data from the tasks.
- **Learning rate:** large fine-tuning learning rates hurt the added model more than the separate ones ([ilharco2023editing](../../../../literature/ilharco2023editing.md), Figure 6, p. 8).

## Key points

- A **task vector** is fine-tuned minus pre-trained weights; adding $\lambda \tau$ to the pre-trained weights applies it, and $\lambda = 1$ gives back the fine-tuned model.
- **Adding** task vectors gives one multi-task model, **negating** one removes a skill, **analogies** transfer a relation between tasks.
- **λ** is chosen on validation data; its best value shrinks, and its sensitivity grows, with the number of tasks. With two task vectors, $\lambda = 0.5$ is the plain average.
- On 8 image tasks, the sum keeps 91.2% of the separate models' accuracy, against 99.4% for joint training.
- It works because of **weight disentanglement**, a property of pre-trained models: from random weights, adding task vectors gives chance accuracy.

## Sources

- [ilharco2023editing](../../../../literature/ilharco2023editing.md): task vectors and the operations (pp. 1–3), analogies (p. 6), choosing λ (pp. 2, 19, 24–26), normalized accuracy and results (pp. 4–5, 25), the average as a special case (pp. 18–19), near-orthogonality (p. 7), learning rate and limits (p. 8).
- [ortizjimenez2023task](../../../../literature/ortizjimenez2023task.md): weight disentanglement (pp. 3, 5), linearized fine-tuning and its cost (p. 7, pp. 19–20), task addition from random initialization (Table 3, p. 9), results (Table 1, p. 4).
- Ortiz-Jimenez, G., Favero, A., Frossard, P. (2023), [Task Arithmetic in the Tangent Space: Improved Editing of Pre-Trained Models][ortiz], arXiv:2305.12827: the definition of weight disentanglement (abstract). Read on 2026-12-02.

[ortiz]: https://arxiv.org/abs/2305.12827
