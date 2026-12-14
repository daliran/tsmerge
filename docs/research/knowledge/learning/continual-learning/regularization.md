# Regularization

**In one sentence:** regularization methods protect earlier chunks by adding a term to the loss of the new one: either a penalty on changing the weights that mattered before (elastic weight consolidation, EWC) or a penalty on changing the old model's answers (learning without forgetting, LwF); they store no old data, but they trade learning the new chunk against keeping the old.

- **Builds on:** [Training neural networks](../training-neural-networks.md), [Continual learning](continual-learning.md), [Forgetting](forgetting.md), [Fisher information](model-merging/fisher-information.md), [Sequential fine-tuning](sequential-fine-tuning.md).
- **Used by:** the [method](../../../method/README.md).

## The idea

[Sequential fine-tuning](sequential-fine-tuning.md) forgets because the loss of the new chunk is all that training sees. Instead of bringing old data back ([replay](replay.md)), regularization adds one more term to that loss, one that grows when the model drifts away from what it was:

$$L(\theta) = L_{\text{new}}(\theta) + \lambda \cdot \text{(how far the model has moved from the old one)}$$

The survey that names the family says it "avoids storing raw inputs, prioritizing privacy, and alleviating memory requirements", introducing "an extra regularization term ... in the loss function, consolidating previous knowledge when learning on new data" ([De Lange et al., 2021][delange], p. 4).

"How far the model has moved" can be measured in two places:

| Measured on… | Family | Example | What it stores |
|---|---|---|---|
| **The weights** | prior-focused | EWC: each weight pulled back to its old value, harder for the important ones | the old weights and one importance per weight |
| **The outputs** | data-focused | LwF: the old model's answers on the new inputs must not change | the old model, or its answers on the new data |

(Families from [De Lange et al., 2021][delange], Section 3.2, p. 4.)

The strength $\lambda$ is the stability knob: zero is plain fine-tuning, very large freezes the model ([plasticity](plasticity.md#the-stabilityplasticity-trade-off)).

## Elastic weight consolidation (EWC)

Not every weight matters equally to the old task. Many weight settings solve a task, so there is likely a solution for the new task "close to the previously found solution" for the old one ([Kirkpatrick et al., 2017][ewc], Section 2). EWC looks for it by letting unimportant weights move freely and holding the important ones in place.

### The penalty

After learning task A, with weights $\theta^\star_A$, task B is learned by minimizing ([Kirkpatrick et al., 2017][ewc], Eq. 3):

$$L(\theta) = L_B(\theta) + \sum_i \frac{\lambda}{2} \, F_i \, (\theta_i - \theta^\star_{A,i})^2$$

- **Inputs:** the old weights $\theta^\star_A$, one importance $F_i$ per weight, the strength $\lambda$, and task B's usual loss.
- **Output:** a loss to train on task B as usual; the penalty is zero at the old weights and grows with every move, in proportion to the weight's importance.
- **Reading it:** "a spring anchoring the parameters to the previous solution, hence the name elastic", whose stiffness "should be greater for those parameters that matter most" to task A; $\lambda$ "sets how important the old task is compared to the new one" ([Kirkpatrick et al., 2017][ewc], Section 2).

### How the importance is estimated

$F_i$ is the diagonal of the Fisher information of task A ([Kirkpatrick et al., 2017][ewc], Section 2): how sharply the old task's loss rises when weight $i$ moves. In practice it is "typically approximated by the empirical FIM" (Fisher information matrix) "to avoid additional backward passes": the average squared gradient of task A's loss, with its true labels, over task A's examples ([De Lange et al., 2021][delange], Eq. 3, p. 5):

$$F_i = \text{average over task A's examples of } \left( \frac{\partial L_A}{\partial \theta_i} \right)^2$$

- **Inputs:** the trained model and task A's training examples, computed once, at the end of task A.
- **Output:** one number per weight, the size of the model; stored with $\theta^\star_A$.
- A weight whose gradient is large on many examples is one the task relies on. Why this measures curvature, and the exact definition, are in [Fisher information](model-merging/fisher-information.md).

With more tasks, EWC keeps the weights close to the old solutions of all of them, "either with two separate penalties, or as one by noting that the sum of two quadratic penalties is itself a quadratic penalty" ([Kirkpatrick et al., 2017][ewc], Section 2).

### A worked example

Two weights. After task A: $\theta^\star_A = (1.0, 2.0)$, importances $F = (9, 0.1)$: task A depends on weight 1, hardly on weight 2. Take $\lambda = 1$. Training on B proposes to move to $(1.5, 3.0)$:

- **EWC penalty:** $\frac{1}{2}\left(9 \times 0.5^2 + 0.1 \times 1.0^2\right) = \frac{1}{2}(2.25 + 0.1) = 1.175$. Almost all of it comes from the small move of weight 1.
- **The same penalty without importances** (an L2 penalty, $F = (1, 1)$): $\frac{1}{2}(0.25 + 1.0) = 0.625$, mostly from weight 2, the one task A doesn't care about.

EWC pushes back where task A would be hurt and lets the other weight go; the plain penalty does the opposite. That is why a penalty with "the same coefficient" for every weight is "too severe": the network can "only remember task A at the expense of not learning task B" ([Kirkpatrick et al., 2017][ewc], Figure 1).

![Left: losses of two tasks over two weights of a logistic regression. Task A's extra loss (blue) rises steeply along weight 1 and hardly along weight 2; task B (orange) is best at about (−0.1, 2.9). From task A's solution at about (3.0, 0.0), fine-tuning on B (red) goes all the way to B's best; the same penalty on both weights, strength 1 (gray), barely moves; EWC, strength 10 (green), keeps weight 1 near 2 and moves weight 2 up to about 2.9. Right: sweeping the penalty's strength from 0.1 to 1000, extra loss on old task A against extra loss on new task B. Fine-tuning: B 0, A 0.50. The EWC curve lies below the L2 curve everywhere: for the same extra loss on B, EWC keeps A's extra loss lower](assets/regularization-ewc.png)

- **Left, three paths from the same start:** task A depends on weight 1 only (its loss lines are vertical), task B mostly on weight 2. Fine-tuning moves both weights and loses A. The equal penalty holds both and doesn't learn B. EWC moves weight 2, which A doesn't need, much further than weight 1.
- **Right, the whole trade-off:** each point is one strength of the penalty. For any amount of extra loss accepted on B, EWC keeps A's loss lower than the equal penalty: its curve dominates.

## Learning without forgetting (LwF)

EWC protects the weights; LwF protects the answers. The idea: whatever the weights do, the old task is safe if the model gives the same outputs as before on the inputs that matter. Old inputs are not stored, so LwF uses the new task's inputs as stand-ins ([Li and Hoiem, 2017][lwf], Section 3, pp. 4–5):

1. **Before training on the new task,** run the old model on the new task's inputs and record its outputs for the old task(s), the "responses" $y_o$.
2. **While training,** minimize the new task's loss plus a **distillation** loss that keeps the current model's old-task outputs close to the recorded ones:

$$L = \lambda_o \, L_{\text{old}}(y_o, \hat{y}_o) + L_{\text{new}}(y_n, \hat{y}_n)$$

- **Inputs:** the new task's inputs and labels $y_n$, the recorded old outputs $y_o$, the current outputs $\hat{y}_o$ and $\hat{y}_n$, and the balance $\lambda_o$ (1 in most of the paper's experiments).
- **$L_{\text{old}}$:** a cross-entropy between the recorded and the current output probabilities, $-\sum_j y_o^{(j)} \log \hat{y}_o^{(j)}$, computed after softening both distributions with a temperature (the paper uses $T = 2$) ([Li and Hoiem, 2017][lwf], Eqs. 2–4, p. 4).
- Increasing $\lambda_o$ "will favor the old task performance over the new task's" ([Li and Hoiem, 2017][lwf], p. 5).

### A worked example

One new-task image; the old model gave the old classes the probabilities $y_o = (0.7, 0.2, 0.1)$. During training, the current model gives $\hat{y}_o = (0.4, 0.4, 0.2)$ (no temperature, for simplicity):

- $L_{\text{old}} = -(0.7 \ln 0.4 + 0.2 \ln 0.4 + 0.1 \ln 0.2) = 0.641 + 0.183 + 0.161 = 0.986$.
- Had the current model matched the old one exactly, $L_{\text{old}} = -(0.7 \ln 0.7 + 0.2 \ln 0.2 + 0.1 \ln 0.1) = 0.802$, its minimum.
- The extra 0.184 is the price of drifting; its gradient pulls the old-task outputs back towards $(0.7, 0.2, 0.1)$.

### When it works and when it doesn't

LwF needs no old data and no importance estimates. On its image tasks it "performs similarly to multitask learning that uses original task data we assume unavailable" ([Li and Hoiem, 2017][lwf], abstract, p. 1).

Its weak spot is the stand-in. The new inputs say little about the old task when the two distributions differ: the strategy "is vulnerable to domain shift between tasks" ([De Lange et al., 2021][delange], p. 4), and "distribution shifts with respect to the previously learned tasks can result in a gradual error build-up to the prior tasks as more dissimilar tasks are added" ([De Lange et al., 2021][delange], p. 5). In the original paper, adapting a scene classifier to a very different task (bird species) cost the old task 8.4% with fine-tuning, 3.8% with LwF and 1.5% with joint training ([Li and Hoiem, 2017][lwf], p. 7).

## A computed comparison

![Bar chart of average accuracy after four tasks in sequence, with backward transfer (BWT). Same inputs for every task: fine-tuning 80 (BWT −25), EWC 95 (−3), LwF 98 (0), joint training 99. Each task in its own region of the plane: fine-tuning 73 (−33), EWC 89 (−2), LwF 80 (−21), joint training 97](assets/regularization-toy.png)

The four-task toy of [sequential fine-tuning](sequential-fine-tuning.md#a-computed-example), three seeds, with EWC (strength 1) and LwF (weight 1):

- **When every task draws its inputs from the same square,** both work: EWC reaches 95%, LwF 98%, close to joint training's 99%. LwF's stand-in inputs are exactly the old tasks' inputs here.
- **When each task lives in its own region,** the new task's inputs say nothing about the old regions. LwF falls to 80%, with almost as much forgetting as fine-tuning (−21 against −33 points), while EWC, whose importances come from the old task's own data, still reaches 89% with −2 points of forgetting.
- In this toy, as in the survey's warning, distillation needs inputs that overlap the old ones; the weight penalty doesn't.

## Variants and relatives

| Method | Importance of a weight, or what is kept | Note |
|---|---|---|
| **EWC** | squared gradients of the loss, after each task | the first of the weight-space methods ([De Lange et al., 2021][delange], p. 4) |
| **L2-SP** (L2 penalty toward the starting point) | the same importance for every weight, with the model fine-tuning started from as the anchor: $\Omega(w) = \frac{\alpha}{2} \lVert w - w^0 \rVert_2^2$ | proposed for transfer learning, where the authors "recommend using L2-SP as the standard baseline"; their Fisher-weighted version, L2-SP-Fisher, is EWC's penalty ([Li et al., 2018][l2sp], p. 1; Eq. 2, p. 3; p. 4) |
| **SI** (Synaptic Intelligence) | estimated online, during training, from how much each weight's movement lowered the loss | no separate phase after the task ([De Lange et al., 2021][delange], p. 5) |
| **MAS** (Memory Aware Synapses) | gradients of the size of the model's output, no labels needed | importance can be computed on unlabeled data ([De Lange et al., 2021][delange], p. 6) |
| **LwF** | the old model's outputs on the new inputs | function space; weak under distribution shift |
| **Curvature penalties for merging** | the curvature of the other tasks' losses, shared instead of their data | used while fine-tuning each task so that task vectors can later be added with little [interference](interference.md) ([porrello2026dataless](../../../literature/porrello2026dataless.md), pp. 1–5) |

On ten tasks from Tiny ImageNet, with the same network and with each method's strength set by the same procedure, the survey reports these average accuracies at the end ([De Lange et al., 2021][delange], pp. 8–9):

| Method | Average accuracy | Average forgetting |
|---|---|---|
| Fine-tuning | 21.30% | 26.90% |
| SI | 33.93% | 15.77% |
| LwF | 41.91% | |
| EWC | 42.43% | 7.51% |
| MAS | 46.90% | 1.58% |
| Joint training | 55.70% | |

(The text gives no forgetting value for LwF.) Regularization closes much of the gap between fine-tuning and joint training here, but not all of it.

## Limits

- **The trade-off doesn't go away:** regularization methods "potentially suffer from the tradeoff between the performances on new and old tasks" ([Shin et al., 2017][dgr], p. 8). The strength must be tuned, and tuning it on all tasks' validation data breaks the continual rules; the survey sets it with only the new task's data ([De Lange et al., 2021][delange], Section 4, p. 4).
- **Weak when the task must be guessed:** EWC almost matches joint training when the task is given at test time, but is no better than fine-tuning when the task must be inferred ([continual learning](continual-learning.md#how-much-the-scenario-matters)).
- **Importance measured at the end of a task is small:** after training, the gradients are close to zero, which gives "very little regularization" unless the strength is high ([De Lange et al., 2021][delange], p. 5).
- **Fixed structure:** a per-weight penalty requires the network to "maintain the same structure throughout all tasks" ([Shin et al., 2017][dgr], p. 8).
- **Storage still grows a little:** EWC keeps an anchor and one importance per weight (or one combined penalty); LwF keeps the old model or its recorded outputs ([De Lange et al., 2021][delange], p. 14).

## Key points

- **Regularization** adds a term to the new task's loss that grows as the model moves away from the old one; no old data is stored.
- **EWC** pulls each weight back to its old value with a spring as stiff as its importance: the average squared gradient on the old task. Unimportant weights stay free to learn the new task.
- **LwF** keeps the old model's answers on the new inputs, by distillation; it needs no importances, but fails when the new inputs don't resemble the old ones.
- **The strength $\lambda$** is the stability–plasticity knob: zero is fine-tuning, very large is freezing.
- **They help most** when the task is known at test time and the tasks share inputs; they close part, not all, of the gap to joint training.

## Sources

- Kirkpatrick, J., et al. (2017), [Overcoming catastrophic forgetting in neural networks][ewc], arXiv:1612.00796 (v2): solutions close to the old one, the penalty and the spring, the diagonal Fisher information, several tasks (Section 2, Eq. 3), the equal penalty that is too severe (Figure 1; Section 2.1). Read on 2026-12-02.
- Li, Z., and Hoiem, D. (2017), [Learning without Forgetting][lwf], arXiv:1606.09282 (v3): results similar to joint training (abstract, p. 1), the method, loss and temperature (Section 3, Eqs. 1–4, pp. 4–5), the loss balance (p. 5), dissimilar tasks (p. 7). Read on 2026-12-02.
- De Lange, M., et al. (2021), [A continual learning survey: Defying forgetting in classification tasks][delange], arXiv:1909.08383 (v3): the regularization family, data-focused and prior-focused methods, domain shift (Section 3.2, p. 4), setting the strength (Section 4, p. 4), LwF's error build-up, EWC's empirical Fisher and its small values, SI (Section 5.2, p. 5), MAS (p. 6), results on Tiny ImageNet (pp. 8–9), storage (Section 6.7, p. 14). Read on 2026-12-02.
- Shin, H., Lee, J. K., Kim, J., and Kim, J. (2017), [Continual Learning with Deep Generative Replay][dgr], NIPS 2017; arXiv:1705.08690 (v3): the trade-off and fixed structure of regularization (Section 5, p. 8). Read on 2026-12-02.
- Li, X., Grandvalet, Y., and Davoine, F. (2018), [Explicit Inductive Bias for Transfer Learning with Convolutional Networks][l2sp], ICML 2018; arXiv:1802.01483 (v2): L2-SP recommended as the standard baseline (Section 1, p. 1), its penalty (Section 3, Eq. 2, p. 3), L2-SP-Fisher built on EWC (Section 3, p. 4). Read on 2026-12-14.
- [porrello2026dataless](../../../literature/porrello2026dataless.md): a curvature penalty that makes task vectors addable without other tasks' data (pp. 1–5).
- The worked examples and both figures are computed for this doc (a logistic regression and a small network on synthetic data, fixed seeds); they are illustrations, not published results.

[ewc]: https://arxiv.org/abs/1612.00796
[lwf]: https://arxiv.org/abs/1606.09282
[delange]: https://arxiv.org/abs/1909.08383
[dgr]: https://arxiv.org/abs/1705.08690
[l2sp]: https://arxiv.org/abs/1802.01483
