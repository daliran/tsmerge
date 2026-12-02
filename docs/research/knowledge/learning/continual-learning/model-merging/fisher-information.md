# Fisher information

**In one sentence:** Fisher information measures how sensitive a model is to each of its weights, that is, how sharply the loss curves around its trained value; it tells which weights matter, so merging can average the important ones carefully and continual learning can protect them.

- **Builds on:** nothing: a starting point.
- **Used by:** [Regularization](../regularization.md), [Model merging](model-merging.md), [Continual merging](continual-merging.md).

## Words used here

- **Gradient:** the list of slopes of the loss, one per weight: how fast the loss changes when that weight alone moves.
- **Curvature:** how fast the slope itself changes; for one weight it is the second derivative of the loss.
- **Likelihood:** the probability the model gives to the observed data. Training by minimizing a loss such as cross-entropy is maximizing the log-likelihood: the loss is the negative log-likelihood ([Kirkpatrick et al., 2017][ewc], Section 2).

## The idea

At the end of training, a model sits at the bottom of a valley of the loss ([loss landscape](loss-landscape.md)). Move one weight a little, and the loss goes up. How much depends on the weight:

- for some weights the valley is **sharp**: a small move costs a lot, because the model relies on that weight;
- for others it is **flat**: the weight can move freely without the model noticing.

A first sketch: near the minimum, the loss of one weight $w$ looks like a parabola, $L(w) \approx L(w^\star) + \frac{1}{2} h \, (w - w^\star)^2$, with $h$ the curvature. Moving the weight by 0.5 costs $\frac{1}{2} \times 8 \times 0.25 = 1$ when $h = 8$, and only $0.0625$ when $h = 0.5$.

![Left: two parabolas of the loss increase around a trained weight: a sharp one with curvature 8 and a flat one with curvature 0.5; moving the weight by 0.5 raises the loss by 1 on the sharp one and by 0.0625 on the flat one. Right: the squared gradient of a linear model's output for each of four inputs; weight 1 gets 4, 1, 9 and 4, mean 4.5; weight 2 gets at most 0.01, mean 0.005](assets/curvature.png)

- **Left:** the same move, sixteen times the cost; curvature is the "importance" of a weight.
- **Right:** how that importance is measured in practice, from gradients, worked out below.

## Measuring importance

The exact curvature of every weight, and of every pair of weights, is the **Hessian**, the "square matrix of second-order partial derivatives" of the loss ([Hessian matrix][wiki-hess]). With $d$ weights it has $d \times d$ entries: for a million weights, a million million. Too big to compute or store.

The **Fisher information** gives the same importance from first derivatives only. The name comes from statistics, where it measures "the amount of information that an observable random variable X carries about an unknown parameter θ" ([Fisher information][wiki-fisher]). For a network, three facts make it the practical choice ([Kirkpatrick et al., 2017][ewc], Section 2):

- it is "equivalent to the second derivative of the loss near a minimum": at a trained model it measures the curvature;
- it needs only gradients, "and is thus easy to calculate even for large models";
- it is never negative, so it always reads as an importance.

### How to compute it: the diagonal

In practice only one number per weight is kept, the **diagonal** of the Fisher matrix. It is the **average squared gradient** over $N$ inputs of the task ([Matena and Raffel, 2022][fisher], Section 2.3, Eq. 2):

$$\hat{F}_j = \frac{1}{N} \sum_{i=1}^{N} \big(g_{i,j}\big)^2$$

where $g_{i,j}$ is the gradient, with respect to weight $j$, of the log-probability the model gives to an answer for input $i$. The answers come from the model's own predicted distribution, not from the true labels ([Matena and Raffel, 2022][fisher], Section 2.3).

A common shortcut, the **empirical Fisher**, uses the true labels instead: the gradient of the training loss itself. It is "typically" used for EWC "to avoid additional backward passes" ([De Lange et al., 2021][delange], Eq. 3, p. 5). Both give one importance per weight; which one is used should be stated.

Step by step:

1. Take $N$ inputs of the task (a few hundred is typical: see Limits).
2. For each input, run the model, take an answer from its prediction (or the true label, for the empirical Fisher), and compute the gradient of its log-probability.
3. Square each weight's gradient, and average over the inputs.

**For regression with the squared error,** the same quantity is the squared gradient of the model's outputs with respect to the weights ($J^\top J$, with $J$ the matrix of those gradients) ([porrello2026dataless](../../../../literature/porrello2026dataless.md), p. 4). So it covers forecasting models as well as classifiers.

### A worked example

A linear model $y = w_1 x_1 + w_2 x_2$, trained with the squared error. The gradient of its output with respect to $w_j$ is just $x_j$, so the importance of $w_j$ is the average of $x_j^2$. Four inputs, as in the right panel above:

| Input | $x_1$ | $x_2$ | $x_1^2$ | $x_2^2$ |
|---|---|---|---|---|
| 1 | 2 | 0 | 4 | 0 |
| 2 | −1 | 0.1 | 1 | 0.01 |
| 3 | 3 | 0 | 9 | 0 |
| 4 | −2 | −0.1 | 4 | 0.01 |
| **Average (importance)** | | | **4.5** | **0.005** |

Weight 2 almost never affects the output, so it can move freely; weight 1 must be protected.

- **Cost:** one gradient per input, so roughly the cost of training on $N$ inputs ([Matena and Raffel, 2022][fisher], Section 2.3).
- **Storage:** one number per weight, the size of the model itself ([li2025became](../../../../literature/li2025became.md), p. 17).
- **What it drops:** how weights interact. A middle ground, **KFAC** (Kronecker-Factored Approximate Curvature), keeps the interactions inside each layer in a compact form ([porrello2026dataless](../../../../literature/porrello2026dataless.md), Eq. 6, p. 4).

## Use 1: merging models

Simple averaging treats every weight of every model as equally reliable. **Fisher merging** weights each model's value of each weight by that model's Fisher information for it ([Matena and Raffel, 2022][fisher], Section 2.4, Eq. 4):

$$\theta^\star_j = \frac{\sum_{i=1}^{M} \lambda_i \, F_{i,j} \, \theta_{i,j}}{\sum_{i=1}^{M} \lambda_i \, F_{i,j}}$$

with $\lambda_i$ an optional weight per model. With all Fisher values equal it reduces to the plain (weighted) average, which the authors call isotropic merging ([Matena and Raffel, 2022][fisher], Sections 2.1–2.2).

The reasoning: a weight a model is sensitive to is a confident guess of a good value, so it should count more ([Matena and Raffel, 2022][fisher], Sections 2.3–2.4).

### A worked example

Two models with two weights each, with diagonal Fisher information:

| | weight 1 | weight 2 | importance (Fisher) |
|---|---|---|---|
| model A | 1.0 | 2.0 | (9, 1): weight 1 matters |
| model B | 3.0 | 0.0 | (1, 9): weight 2 matters |

- **Simple average:** $(2.0, 1.0)$.
- **Fisher merge:** weight 1 is $(9 \times 1 + 1 \times 3) / (9 + 1) = 1.2$, weight 2 is $(1 \times 2 + 9 \times 0) / (1 + 9) = 0.2$: $(1.2, 0.2)$. Each weight stays close to the model that cares about it.
- **Cost of each,** measured with each model's quadratic loss $\frac{1}{2} \sum_j F_j (\theta_j - \theta_{i,j})^2$:
  - average: model A loses $\frac{1}{2}(9 \times 1 + 1 \times 1) = 5$, model B the same, total 10;
  - Fisher merge: model A loses $\frac{1}{2}(9 \times 0.04 + 1 \times 3.24) = 1.8$, model B 1.8, total 3.6.

For quadratic losses with diagonal curvature, the Fisher merge is exactly the point that minimizes the total, which is why it wins here; on real networks the quadratic is only an approximation.

![Left: contours of two elliptical losses over two weights. Model A at (1, 2) has an ellipse narrow along weight 1; model B at (3, 0) has one narrow along weight 2. The simple average (2, 1) has total loss 10; the Fisher merge (1.2, 0.2) has total loss 3.6. Right: after task A at (0, 0), with weight 1 important and weight 2 not, task B is best at (2, 2). Training on B alone reaches (2, 2) with task A loss 21.00. The same penalty on every weight stops at (0.33, 0.33), task A loss 0.58 and task B loss 2.78. A penalty weighted by Fisher stops at (0.18, 1.33), task A loss 0.61 and task B loss 1.88](assets/fisher-uses.png)

- **Left (merging):** the average lands where both models are unhappy; the Fisher merge moves each weight toward the model for which it matters.
- **Right (regularization), next section:** weighting the penalty by importance lets the unimportant weight move freely, so task B is learned better at almost no extra cost to task A.

## Use 2: protecting earlier tasks

When a model learns task B after task A, plain training can destroy what it knew about A ([forgetting](../forgetting.md)). **Elastic weight consolidation** (EWC) adds a penalty that pulls each weight back toward its value after task A, in proportion to its Fisher information for task A ([Kirkpatrick et al., 2017][ewc], Eq. 3):

$$L(\theta) = L_B(\theta) + \sum_i \frac{\lambda}{2} F_i \, (\theta_i - \theta^\star_{A,i})^2$$

- The penalty can be "imagined as a spring anchoring the parameters to the previous solution, hence the name elastic", and its stiffness "should be greater for those parameters that matter most" to task A ([Kirkpatrick et al., 2017][ewc], Section 2).
- $\lambda$ sets how much the old task counts against the new one ([Kirkpatrick et al., 2017][ewc], Section 2).

In the right panel above, with task A's importance $(10, 0.5)$ and task B's loss $\frac{1}{2}\|\theta - (2, 2)\|^2$: a uniform penalty keeps task A's loss at 0.58 but leaves task B's at 2.78; the Fisher-weighted penalty keeps task A at a similar 0.61 and brings task B down to 1.88. The method is described in [regularization](../regularization.md).

## Use 3: choosing a merging coefficient

The same curvature can decide how much of a new model to keep when merging it into an old one. **BECAME** (Bayesian continual learning with adaptive model merging) merges along the line from the previous model to the new one, $(1 - \lambda)\,\theta_{\text{old}} + \lambda \, \theta_{\text{new}}$, and computes $\lambda$ from Fisher information instead of tuning it ([li2025became](../../../../literature/li2025became.md), Eqs. 17, 20, p. 5).

Read it as a tug of war along the update from the old model to the new one: $\lambda$ is the new task's importance along that update, divided by the total importance of the new task and all earlier tasks. The more earlier tasks care about that direction, the smaller $\lambda$. The exact formula is in the [literature note](../../../../literature/li2025became.md); [continual merging](continual-merging.md) describes the method.

## Limits

- **Local:** Fisher information describes the loss near one point. Fisher merging "might be less performant when applied to models whose parameters are far apart in parameter space", so it is used for models trained from the same initialization ([Matena and Raffel, 2022][fisher], Section 2.4).
- **Approximate:** the diagonal ignores interactions between weights; KFAC keeps those within a layer only.
- **Needs data:** computing it takes inputs from the task, at least a few hundred; once computed, it can be shared instead of the data ([porrello2026dataless](../../../../literature/porrello2026dataless.md), p. 3, p. 18).
- **Near zero everywhere:** when no model is sensitive to a weight, the Fisher-weighted average divides by almost zero; one fix is to fall back to one model's value, which barely matters since that weight hardly affects the outputs ([Matena and Raffel, 2022][fisher], Section 2.4).

## Key points

- **Curvature** says how much the loss rises when a weight moves: high for important weights, low for free ones.
- The **Fisher information** measures the same sensitivity from first derivatives only; at a trained minimum it matches the curvature of the loss.
- In practice its **diagonal** is used: one importance per weight, the **average squared gradient** over a few hundred task inputs.
- **Fisher merging** averages each weight in proportion to how much each model relies on it; a plain average is the case of equal importances.
- **EWC** anchors each weight to its old value with a spring as stiff as its Fisher information; **BECAME** uses it to set the merging coefficient.
- It is **local** and **approximate**, and it needs some of the task's data to compute.

## Sources

- [Fisher information (Wikipedia)][wiki-fisher]: the definition from statistics. Read on 2026-12-02.
- [Hessian matrix (Wikipedia)][wiki-hess]: definition as the matrix of second derivatives describing local curvature. Read on 2026-12-02.
- Matena, M., Raffel, C. (2022), [Merging Models with Fisher-Weighted Averaging][fisher], arXiv:2111.09832: isotropic merging (Sections 2.1–2.2), the diagonal estimate, its answers drawn from the model, and its cost (Section 2.3), Fisher merging, its locality and numerical issues (Section 2.4). Read on 2026-12-02.
- Kirkpatrick, J., et al. (2017), [Overcoming catastrophic forgetting in neural networks][ewc], arXiv:1612.00796 (v2): the loss as negative log-likelihood, the three properties of the Fisher matrix, the EWC penalty and the spring analogy (Section 2, Eq. 3). Read on 2026-12-02.
- De Lange, M., et al. (2021), [A continual learning survey: Defying forgetting in classification tasks][delange], arXiv:1909.08383: the empirical Fisher used for EWC (Eq. 3, p. 5). Read on 2026-12-02.
- [porrello2026dataless](../../../../literature/porrello2026dataless.md): the Fisher matrix as $J^\top J$ for the squared loss, KFAC (pp. 3–4, Eq. 6), the amount of data needed (p. 18).
- [li2025became](../../../../literature/li2025became.md): the merging coefficient computed from the Fisher matrix (Eqs. 17, 20, p. 5), its storage (p. 17).
- The worked examples, the right panel of the first figure and the right panel of the second figure are computed for this doc on quadratic losses; they are illustrations, not published results.

[wiki-fisher]: https://en.wikipedia.org/wiki/Fisher_information
[wiki-hess]: https://en.wikipedia.org/wiki/Hessian_matrix
[fisher]: https://arxiv.org/abs/2111.09832
[ewc]: https://arxiv.org/abs/1612.00796
[delange]: https://arxiv.org/abs/1909.08383
