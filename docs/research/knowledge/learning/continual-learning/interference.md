# Interference

**In one sentence:** interference is what happens to one task when updates learned for another are applied to the same weights, by training together, in sequence or by merging: aligned updates help each other (constructive interference), conflicting ones harm each other (destructive interference), and the angle between the updates is the first measure of which one to expect.

- **Builds on:** [Forgetting](forgetting.md), [Weight-space geometry](model-merging/weight-space-geometry.md), [Task arithmetic](model-merging/task-arithmetic.md).
- **Used by:** [Interference reduction](model-merging/interference-reduction.md).

## Words used here

- **Update:** the change made to the weights, by one training step (a step along the gradient) or by a whole fine-tuning (a [task vector](model-merging/task-arithmetic.md)).
- **Gradient of a task:** the direction in which that task's loss rises fastest; a training step moves the weights the opposite way.
- **Cosine similarity:** the cosine of the angle between two updates, from +1 (same direction) through 0 (orthogonal) to −1 (opposite) ([weight-space geometry](model-merging/weight-space-geometry.md#angle-dot-product-and-cosine-similarity)).

## The idea

One model, two tasks, one set of shared weights. Whatever is done for task B moves weights that task A also uses, so B's learning always has some effect on A. The question is which way:

- **Constructive:** B's update also helps A. Two tasks that need the same features, e.g. recognizing cats and recognizing dogs, both push the early layers towards edge and fur detectors.
- **Destructive:** B's update undoes what A needs. One paper's example: "learning how to drive on the right side of the road may be difficult while also learning how to drive on the left side of the road, because of the nature of the tasks involved" ([Rolnick et al., 2019][clear], p. 4, footnote).

The same effect shows up in three ways of combining tasks:

| Combining by… | Where the interference happens | What it looks like |
|---|---|---|
| **Training together** ([joint training](../joint-training.md)) | inside every step: the step follows the sum of the tasks' gradients | one task's progress slows or reverses the other's; called negative transfer when the shared model ends worse than separate ones |
| **Training in sequence** ([sequential fine-tuning](sequential-fine-tuning.md)) | every step on B changes A's loss | A's score drifts down while B is learned: [forgetting](forgetting.md) |
| **Merging finished models** ([task arithmetic](model-merging/task-arithmetic.md)) | adding B's task vector moves A away from where it was fine-tuned | the merged model is worse at A than A's own model |

### Interference is not forgetting

The two words are sometimes used for the same thing, but one study separates them on purpose ([Rolnick et al., 2019][clear], p. 3):

- **Interference** "occurs when two or more tasks are incompatible (destructive interference) or mutually helpful (constructive interference) within the same model".
- **Catastrophic forgetting** "occurs when a task's performance goes down not because of incompatibility with another task but because the second task overwrites it within the model".

The test is to train the same tasks **together**: interference still shows there, forgetting doesn't. In the study's three tasks from DeepMind Lab (a set of 3D game environments), training together scored about as well as separate networks, slightly better on all three, while training in sequence lost a large part of every task (figure below). The authors read this as "minimal interference", with "slight constructive interference", and dramatic forgetting ([Rolnick et al., 2019][clear], pp. 4–5).

So a sequence can forget even tasks that don't conflict at all: nothing in the loss asks the model to keep them ([forgetting](forgetting.md#why-it-happens)). Interference is about whether the tasks **can** live in the same weights; forgetting is about whether training **keeps** them there.

## The gradient view: one step on B, seen from A

How much does one training step on B change A's loss? For a small step of size $\eta$ along B's gradient $g_B$, to a first approximation:

$$\Delta L_A \approx -\eta \; g_A \cdot g_B$$

- **Inputs:** the two tasks' gradients at the current weights, $g_A$ and $g_B$, and the step size $\eta$.
- **Output:** the expected change of A's loss: negative means A improves.
- **Reading it:** only the dot product matters, and its sign is the sign of the cosine. Aligned gradients (cosine above 0): A improves. Orthogonal (cosine 0): no first-order effect. Opposed (cosine below 0): A gets worse.

This is why one method checks for interference by "computing the angle between their loss gradient vector and the proposed update" ([Lopez-Paz and Ranzato, 2017][gem], p. 4), and another defines two gradients as conflicting "if they point away from one another, i.e., have a negative cosine similarity" ([Yu et al., 2020][pcgrad], p. 1).

### A worked example

At the current weights, task A's gradient is $g_A = (2, 1)$. Three possible gradients for task B, each followed by one step with $\eta = 0.1$:

| B's gradient | $g_A \cdot g_B$ | Cosine | B's step $-\eta\, g_B$ | Change of A's loss, first order | Kind |
|---|---|---|---|---|---|
| $(1, 2)$ | $2 + 2 = 4$ | $4 / (2.24 \times 2.24) = 0.80$ | $(-0.1, -0.2)$ | $-0.1 \times 4 = -0.40$ | constructive |
| $(-1, 2)$ | $-2 + 2 = 0$ | $0$ | $(0.1, -0.2)$ | $0$ | neither |
| $(-2, 0.5)$ | $-4 + 0.5 = -3.5$ | $-3.5 / (2.24 \times 2.06) = -0.76$ | $(0.2, -0.05)$ | $-0.1 \times (-3.5) = +0.35$ | destructive |

**Training together** with the conflicting pair follows the sum, $g_A + g_B = (0, 1.5)$:

- A's loss changes by $-0.1 \times g_A \cdot (0, 1.5) = -0.15$, instead of $-0.1 \times g_A \cdot g_A = -0.50$ when training A alone.
- B's loss changes by $-0.1 \times g_B \cdot (0, 1.5) = -0.075$, instead of $-0.1 \times g_B \cdot g_B = -0.425$.
- Both still improve, but each at a fraction of its own pace: destructive interference slows joint training down.

### Removing the conflicting part

When two gradients conflict, one fix is to drop the part of one that points against the other. **PCGrad** (projecting conflicting gradients) does this: "if the gradients between two tasks are in conflict, i.e. their cosine similarity is negative, we project the gradient of each task onto the normal plane of the gradient of the other task" ([Yu et al., 2020][pcgrad], p. 3):

$$g_B \leftarrow g_B - \frac{g_B \cdot g_A}{\|g_A\|^2} \, g_A \qquad \text{only when } g_B \cdot g_A < 0$$

- **Inputs:** the two gradients. **Output:** B's gradient without its component against A.
- **In the example:** $g_B = (-2, 0.5)$, $g_B \cdot g_A = -3.5$, $\|g_A\|^2 = 5$, so $g_B \leftarrow (-2, 0.5) + 0.7 \times (2, 1) = (-0.6, 1.2)$. Check: $(-0.6, 1.2) \cdot (2, 1) = 0$. A step along the new $g_B$ no longer changes A's loss, to first order.
- Gradients that don't conflict are left unchanged, "allowing for constructive interaction" ([Yu et al., 2020][pcgrad], Figure 2, p. 4).

The same projection is used across time. **GEM** (Gradient Episodic Memory) keeps a few examples of each old task, computes their gradients, and requires each new step to satisfy $g \cdot g_k \geq 0$ for every old task $k$, projecting the step when it doesn't: the old tasks' losses may go down, but not up ([Lopez-Paz and Ranzato, 2017][gem], Eqs. 6–8, p. 4; [replay](replay.md#replay-that-constrains-the-step)). The projection itself is described in [weight-space geometry](model-merging/weight-space-geometry.md#projection-the-part-along-and-the-part-orthogonal).

### When conflict really hurts

Conflicting gradients alone are not the problem: "simply averaging task gradients should provide the correct solution to descend the multi-task objective" ([Yu et al., 2020][pcgrad], p. 3). The same paper names three conditions that make conflict harmful together, the "tragic triad" ([Yu et al., 2020][pcgrad], pp. 1–3):

1. **Conflicting gradients:** negative cosine.
2. **Very different magnitudes:** the larger gradient dominates the sum, so the other task's needs are drowned.
3. **High curvature:** the loss bends sharply along the update, so the first-order estimate above misjudges the real change: the dominant task's gain is overestimated, the other's loss underestimated.

## The merging view: adding a finished update

Merging adds whole task vectors, not small steps. Each fine-tuned model sits near the bottom of its own task's loss, where the gradient is about zero, so the first-order rule says nothing. What decides the harm is how sharply A's loss curves along the direction of B's update ([loss landscape](model-merging/loss-landscape.md), [Fisher information](model-merging/fisher-information.md)):

$$\text{extra loss on A} \approx \tfrac{1}{2} \sum_i h_i \, \tau_{B,i}^2$$

- **Inputs:** B's task vector $\tau_B$, one number per weight, and the curvature $h_i$ of A's loss along each weight (how sensitive A is to it).
- **Output:** how much A's loss rises when $\tau_B$ is added on top of A's model.
- **A worked example:** A's loss is sharp along weight 1 ($h_1 = 4$) and nearly flat along weight 2 ($h_2 = 0.25$). Two candidate task vectors for B, of the same length:
  - $\tau_B = (0.5, 2)$: extra loss $\frac{1}{2}(4 \times 0.25 + 0.25 \times 4) = 1.0$;
  - $\tau_B = (2, 0.5)$: extra loss $\frac{1}{2}(4 \times 4 + 0.25 \times 0.25) = 8.03$.
  The same amount of change costs A eight times more when it moves the weights A is sensitive to.

The cosine between task vectors is a shortcut to this. If A's own task vector lies along the weights A is sensitive to, a B update orthogonal to it mostly moves weights A doesn't care about. That is the reasoning behind the expectation that near-orthogonal task vectors interfere less ([weight-space geometry](model-merging/weight-space-geometry.md#orthogonality)); one paper puts the intuition as: the part of a new update parallel to earlier ones "is thus more likely to cause interference, while the orthogonal component points in a novel direction and is less likely to conflict with past knowledge" ([anon2026quasi](../../../literature/anon2026quasi.md), p. 4). When A's loss is curved in every direction, orthogonality buys nothing, as the right panel below shows.

Another paper measures interference directly in the outputs: adding B's task vector changes the representations task A relies on, a **representation drift** measured on A's inputs; for a linearized model this drift is again a curvature-weighted size of B's update, which can be computed once per task and shared instead of the data ([porrello2026dataless](../../../literature/porrello2026dataless.md), pp. 1–4).

## Computed examples

![Left: the change of task A's loss after one step of size 0.1 on task B, against the angle between the two gradients, both of length 2.24; first order from −0.50 at 0 degrees to +0.50 at 180, exact from −0.475 to +0.525, crossing zero just before 90 degrees; negative (green) is constructive, positive (red) destructive. Middle: 300 pairs of random tasks on a small network; the cosine between the tasks' gradients against the change of A's loss after 10 steps on B: points go from about +0.5 to +1.0 at cosine −1 down to about −0.5 to −1.2 at cosine +1, with the sign predicted correctly for 88% of pairs. Right: the extra loss on A after adding an update of length 2 at each angle to A's own update: 2.0 at every angle when A's loss is equally curved in every direction; from 2.0 at 0 and 180 degrees down to 0.1 at 90 degrees when it is curved along A's own direction only](assets/interference-toy.png)

- **Left, one step on a simple quadratic loss:** the change of A's loss follows the cosine. The exact curve sits slightly above the first-order one, because curvature always adds a small cost; it crosses zero just before 90 degrees.
- **Middle, a small network at its random start:** for 300 random pairs of tasks, the cosine of the two gradients predicts whether 10 training steps on B help or hurt A in 88% of the pairs. Strongly aligned gradients help most, strongly opposed ones hurt most. In this computation the cosine is a good first measure, but not a perfect one.
- **Right, adding a finished update:** when A's loss curves only along A's own update, an orthogonal update costs A almost nothing (0.1) and an aligned or opposed one the most (2.0). When A's loss curves equally in every direction, the angle doesn't matter at all: every update of that length costs 2.0.

## What it looks like in published results

![Left: final cumulative scores on three DeepMind Lab tasks. Separate networks 29.2, 8.8, 19.9; one network trained on the tasks together 32.4, 8.8, 20.6; one network trained in sequence 18.0, 5.0, 10.9. Right: average accuracy on 8 image tasks with a ViT-B/32 model: pre-trained 48.4; 8 task vectors added from ordinary fine-tuning with coefficients 1, 32.0, with the best coefficient 73.5; from linearized fine-tuning with coefficients 1, 76.7; linearized with a curvature penalty (TAK), 85.8; one fine-tuned model per task 90.9](assets/interference-published.png)

- **Left, together against in sequence** ([Rolnick et al., 2019][clear], Figure 3, p. 5): training the three tasks together scores at or above separate networks (32.35 against 29.24 on the first task): mild constructive interference. In sequence, the same network drops to 17.99: that loss is forgetting, not interference.
- **Right, adding task vectors** ([porrello2026dataless](../../../literature/porrello2026dataless.md), Table 1, p. 6): adding 8 task vectors at full strength, with all coefficients 1, falls to 32.0%, below the pre-trained model's 48.4%: destructive interference. Scaling them down to the best coefficient recovers 73.5%. Fine-tuning in a way that keeps each task vector's effect on its own inputs (a linearized model, 76.7%) and adding a penalty on the curvature of the other tasks (TAK, Task Arithmetic with KFAC regularization, KFAC being Kronecker-Factored Approximate Curvature, 85.8%) bring it close to the 90.9% of one model per task. The reasoning behind these methods is in [task arithmetic](model-merging/task-arithmetic.md#why-it-works-weight-disentanglement).
- **More tasks, more interference:** adding two task vectors keeps 98.9% of the separate models' accuracy on average, adding eight keeps 91.2% ([ilharco2023editing](../../../literature/ilharco2023editing.md), p. 5). Naive merging "can overwrite or negate essential knowledge from earlier tasks", and the harm grows with the number of tasks ([anon2026quasi](../../../literature/anon2026quasi.md), pp. 1–2).

## What makes it worse or better

- **How related the tasks are:** tasks that need the same features share aligned updates; tasks with opposite rules, like the two driving sides, can't be served by the same weights at all.
- **Capacity:** destructive interference "might result from incompatible behaviors or from insufficient model capacity" ([Rolnick et al., 2019][clear], p. 5). A larger model has more room for the two tasks to use different weights.
- **Magnitude and curvature:** a large update along a sharp direction of another task's loss is the worst case ([Yu et al., 2020][pcgrad], p. 3).
- **The remedies** act on these quantities: project conflicting gradients away while training (PCGrad, GEM), or filter, rescale and project task vectors when merging ([interference reduction](model-merging/interference-reduction.md)).

## Key points

- **Interference:** the effect that an update learned for one task has on another task that shares the weights; **constructive** when it helps, **destructive** when it harms.
- **Not the same as forgetting:** interference shows even when tasks are trained together; forgetting comes from training in sequence and can happen without any conflict.
- **The gradient view:** one step on B changes A's loss by about $-\eta \, g_A \cdot g_B$, so the cosine between gradients tells which way; PCGrad and GEM remove the conflicting part.
- **The merging view:** the harm of adding B's task vector to A's model depends on how much it moves the weights A is sensitive to; orthogonality to A's update helps only insofar as it avoids those.
- **It grows with the number of tasks and the size of the updates;** adding 8 image task vectors at full strength can fall below the pre-trained model.

## Sources

- Rolnick, D., Ahuja, A., Schwarz, J., Lillicrap, T. P., and Wayne, G. (2019), [Experience Replay for Continual Learning][clear], NeurIPS 2019; arXiv:1811.11682 (v2): the definitions of interference and forgetting (Section 4.1, p. 3), the driving example (p. 4, footnote), separate, simultaneous and sequential training and their reading (pp. 4–5, Figure 3). Read on 2026-12-02.
- Lopez-Paz, D., and Ranzato, M. (2017), [Gradient Episodic Memory for Continual Learning][gem], NIPS 2017; arXiv:1706.08840 (v6): the angle between gradients as a test for interference and the constraint on old tasks' losses (Eqs. 6–8, p. 4). Read on 2026-12-02.
- Yu, T., Kumar, S., Gupta, A., Levine, S., Hausman, K., and Finn, C. (2020), [Gradient Surgery for Multi-Task Learning][pcgrad], NeurIPS 2020; arXiv:2001.06782 (v4): conflicting gradients (p. 1, Definition 1, p. 3), the tragic triad (pp. 1–3), the PCGrad projection (Section 2.3, Algorithm 1 and Figure 2, pp. 3–4). Read on 2026-12-02.
- [ilharco2023editing](../../../literature/ilharco2023editing.md): normalized accuracy of two and eight added task vectors (p. 5).
- [anon2026quasi](../../../literature/anon2026quasi.md): interference at consolidation (pp. 1–2), the parallel and orthogonal parts of an update (p. 4).
- [porrello2026dataless](../../../literature/porrello2026dataless.md): representation drift as interference, its curvature form (pp. 1–4), adding 8 task vectors with and without curvature regularization (Table 1, p. 6).
- The worked examples and the first figure are computed for this doc (quadratic losses, and a small network on random tasks with a fixed seed); they are illustrations, not published results.

[clear]: https://arxiv.org/abs/1811.11682
[gem]: https://arxiv.org/abs/1706.08840
[pcgrad]: https://arxiv.org/abs/2001.06782
