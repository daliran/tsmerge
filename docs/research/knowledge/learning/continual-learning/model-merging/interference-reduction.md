# Interference reduction

**In one sentence:** when task vectors are added, they get in each other's way, through small redundant changes, changes of opposite sign on the same weight, and a few shared directions that drown out the rest; interference-reducing rules clean the task vectors before or while adding them, by trimming and voting on signs (TIES), randomly dropping and rescaling (DARE), or rebalancing each layer's main directions (Iso-C, TSV).

- **Builds on:** [Interference](../interference.md), [Weight-space geometry](weight-space-geometry.md), [Task arithmetic](task-arithmetic.md), [Model merging](model-merging.md).
- **Used by:** [Continual merging](continual-merging.md).

## The problem

[Task arithmetic](task-arithmetic.md) adds the task vectors as they are. Each task vector is a long list of changes, one per weight, and when they are summed:

- **Small changes add noise:** most entries of a task vector are tiny and barely matter to its task; summed over many tasks, they still move the weights ([Yadav et al., 2023][ties], Section 3).
- **Opposite signs cancel:** one task pushes a weight up, another pushes it down, and the sum keeps neither; such conflicts "occur even when merging only 2 models" and become more likely with more models ([Yadav et al., 2023][ties], Section 3).
- **Shared directions dominate:** within a layer, the sum is ruled by a few directions that several tasks share, and tasks that use other directions are underrepresented ([Marczak et al., 2025][iso], Section 4.1).

The rules below each attack one of these. They share the output of task arithmetic, $\theta_0 + \lambda \, \tau_{\text{merged}}$; they change how $\tau_{\text{merged}}$ is built.

| Rule | Works on | What it does |
|---|---|---|
| **TIES** (TrIm, Elect Sign & merge) | each weight | keep each task's largest changes, elect a sign per weight, average only the changes that agree |
| **DARE** (Drop And REscale) | each weight | drop most changes at random, scale the rest up to compensate |
| **Iso-C** (Isotropic merging in Common subspace) | each layer's matrix | sum the task matrices, then give all their singular directions the same strength |
| **TSV** (Task Singular Vectors), TSV-M (TSV-Merge) | each layer's matrix | keep each task's main singular directions, make the tasks' directions orthogonal, then sum |

## TIES: trim, elect sign, merge

TIES works weight by weight, in three steps ([Yadav et al., 2023][ties], Section 4.2, Algorithm 1):

1. **Trim:** in each task vector, keep the top $k\%$ of entries by size and reset the rest to 0.
2. **Elect sign:** for each weight, add up the trimmed changes of all tasks; the sign of the total is the elected sign, i.e. "the sign with the highest total magnitude across all relevant models".
3. **Disjoint merge:** for each weight, average only the trimmed changes whose sign agrees with the elected one; zeros are ignored.

The merged model is $\theta_0 + \lambda \, \tau_{\text{merged}}$. Without a validation set, the recipe is $k = 20\%$ and $\lambda = 1$ ([Yadav et al., 2023][ties], Section 5).

Why trimming is safe: keeping only the largest 20% of each task vector's entries did not lower the tasks' average performance ([Yadav et al., 2023][ties], Figure 3).

### A worked example

Three task vectors of six weights, keeping the top 3 of 6 entries (50%, to keep the example small):

| | w1 | w2 | w3 | w4 | w5 | w6 |
|---|---|---|---|---|---|---|
| task 1 | +0.5 | −0.1 | +0.4 | +0.05 | −0.3 | +0.02 |
| task 2 | +0.3 | +0.6 | −0.5 | +0.02 | +0.1 | −0.04 |
| task 3 | −0.2 | +0.4 | +0.3 | −0.6 | +0.05 | +0.03 |

1. **Trim:** task 1 keeps w1, w3, w5; task 2 keeps w1, w2, w3; task 3 keeps w2, w3, w4.
2. **Elect sign:** w1: $0.5 + 0.3 = +0.8$, positive; w3: $0.4 - 0.5 + 0.3 = +0.2$, positive; w4: $-0.6$, negative; w6: nothing left, 0.
3. **Disjoint merge:** w1: mean of 0.5 and 0.3 = 0.4; w3: task 2's −0.5 disagrees, so the mean of 0.4 and 0.3 = 0.35; w4: −0.6 alone.

Result: $(0.4, 0.5, 0.35, -0.6, -0.3, 0)$. Compare:

- **the plain sum**, $(0.6, 0.9, 0.2, -0.53, -0.15, 0.01)$: on w3 the conflict cancels most of the change, leaving 0.2;
- **the plain average**, $(0.2, 0.3, 0.07, -0.18, -0.05, 0.00)$: task 3's large change on w4 is diluted to a third.

![Four heat maps over six weights. 1: the three task vectors. 2: after trimming, each task keeps its three largest entries and the rest are 0. 3–4: elected signs + + + − − 0 and the TIES result +0.4, +0.5, +0.35, −0.6, −0.3, 0. For comparison: the plain sum +0.6, +0.9, +0.2, −0.53, −0.15, +0.01 and the plain average +0.2, +0.3, +0.07, −0.18, −0.05, about 0](assets/ties-steps.png)

- **w3:** the sign vote keeps the two tasks that agree, instead of letting the third cancel them.
- **w4:** a change that only one task makes keeps its full size, since the zeros of the others are ignored.
- **w6:** small changes are gone, instead of adding up to noise.

## DARE: drop and rescale

DARE treats each task vector separately, before any merging rule ([Yu et al., 2024][dare], Section 3.1):

1. **Drop:** set each entry to 0 with probability $p$, the drop rate.
2. **Rescale:** multiply the remaining entries by $1 / (1 - p)$.

Why rescale: a layer computes sums like $\sum_j w_j x_j$. Each change is kept with probability $1 - p$ and then multiplied by $1/(1 - p)$, so on average it contributes exactly what it did before; the authors show that the expected output is unchanged ([Yu et al., 2024][dare], Section 3.1).

**A worked example:** the changes $(0.004, -0.002, 0.001, 0.003, -0.001)$ with $p = 0.5$. Suppose the second and fourth are dropped: the rest are doubled, giving $(0.008, 0, 0.002, 0, -0.002)$. With all inputs equal to 1, the original change of the output was $0.005$; this draw gives $0.008$; averaged over all possible draws, it is $0.005$ again.

![Histograms of the change in one output caused by 1,000 small weight changes after DARE, over 5,000 random drops: with drop rate 50% the values cluster around +0.031 with spread ±0.030; with 90% the spread is ±0.091; with 99% it is ±0.303. In all three cases the mean stays at about +0.031, the value without dropping](assets/dare.png)

- **The average is kept,** whatever the drop rate: the dashed line, the output change without dropping, sits at the center of every histogram.
- **The spread grows with the drop rate:** each single draw is noisier, which is why the drop rate must suit the size of the changes.
- This figure is a computation made for this doc on random numbers, not a published result.

What was found, on language models:

- fine-tuning changes are typically tiny, "within 0.002", and DARE "can effortlessly eliminate 90% or even 99% of them" without hurting the fine-tuned model ([Yu et al., 2024][dare], abstract);
- it fails when the changes are large: after extra pre-training the changes "can rapidly reach around 0.03, making DARE infeasible", and dropping only 10% of them destroyed a model's performance ([Yu et al., 2024][dare], Section 1 and Section 4.6);
- as a step before merging, it makes the task vectors sparse, so they overlap less; it can be put in front of any rule, e.g. task arithmetic or TIES ([Yu et al., 2024][dare], Section 3.2).

## Iso-C: give every direction the same strength

Iso-C works on each layer's matrix of changes, its **task matrix** $\Delta_t$, through the SVD (singular value decomposition) described in [weight-space geometry](weight-space-geometry.md#matrices-singular-directions) ([Marczak et al., 2025][iso], Section 4.1, Algorithm 1):

1. **Sum** the task matrices, as task arithmetic does: $\Delta_{\text{TA}} = \sum_t \Delta_t$.
2. **Decompose:** $\Delta_{\text{TA}} = U \Sigma V^\top$, with singular values $\sigma_1, \dots, \sigma_r$.
3. **Flatten:** replace every singular value by their mean, $\bar\sigma = \frac{1}{r} \sum_i \sigma_i$: $\Delta_{\text{Iso-C}} = \bar\sigma \, U V^\top$.
4. **Apply:** $\theta_0 + \alpha \, \Delta_{\text{Iso-C}}$, layer by layer, with $\alpha$ chosen on validation data.

The motivation: the spectrum of the sum is "concentrated in the first few singular values", which favors the tasks that share those directions; flattening it gives every direction the same strength ([Marczak et al., 2025][iso], Section 4.1).

**A worked example:** two tasks share one direction of a 2 × 2 layer, with strengths 2 and 1.5, and a third task uses the other direction with strength 0.5. The sum has singular values 3.5 and 0.5: the shared direction is seven times stronger. Their mean is 2, so Iso-C makes both directions 2: the third task's direction is four times stronger than in the sum, the shared one weaker.

![Bar chart of the singular values of the sum of 8 synthetic task matrices, from strongest: the first is about 2.6, the next ones about 1.1, 1.0, 0.95, then decreasing to about 0.15 at the 17th; Iso-C replaces all of them with their mean, 0.64, a flat line](assets/spectrum.png)

- **The sum:** three of the eight synthetic tasks share one direction, which becomes the strongest of the sum by far.
- **Iso-C:** all 17 directions get the same strength, so the tasks that don't share the dominant direction are no longer drowned out.
- This figure is a computation made for this doc on random matrices, not a published result.

What was found:

- **The cosine similarity of a task vector with the sum doesn't predict a task's gain** from merging; how much of each task's main subspace the merged matrix covers does, with a Pearson correlation of 0.94 ([Marczak et al., 2025][iso], Sections 3.2–3.3, Figure 3).
- **Iso-CTS** (Iso-C with task-specific subspaces) keeps the top directions of the sum and fills the rest with each task's own main directions, projected away from the common ones; it helps most with many tasks, by up to 2.8 points at 14 and 20 tasks ([Marczak et al., 2025][iso], Sections 4.2 and 5.1).

## TSV: task singular vectors

TSV also works per layer, but decomposes each task's matrix separately ([Gargiulo et al., 2025][tsv], Sections 3–4, Algorithm 1):

1. **Decompose each task matrix:** $\Delta_t = U_t \Sigma_t V_t^\top$; its singular vectors are the **task singular vectors**.
2. **Keep the top $1/T$ of each:** with $T$ tasks, each keeps a $T$-th of its singular directions, the strongest.
3. **Stack** all tasks' kept directions side by side, $U = [U_1 \cdots U_T]$ and $V = [V_1 \cdots V_T]$.
4. **Make them orthogonal:** replace $U$ (and $V$) by the closest matrix with orthonormal columns, $U_\perp = P Q^\top$ from the SVD $U = P D Q^\top$, which is the same as whitening, $U (U^\top U)^{-1/2}$ ([Gargiulo et al., 2025][tsv], Section 4.2, Proposition 4.1).
5. **Rebuild** the layer, $U_\perp \Sigma V_\perp^\top$, and add it to the pre-trained weights.

Two findings make it work:

- **Task matrices are low-rank:** keeping only 3% of each task's singular components lowered mean accuracy by only 1.5% ([Gargiulo et al., 2025][tsv], Section 3.2). So dropping all but a $T$-th of each costs little, and leaves room for all tasks.
- **Overlap between tasks' directions predicts interference:** their measure of interference is large when singular vectors of different tasks overlap ([Gargiulo et al., 2025][tsv], Section 3.3). Making the directions orthogonal removes that overlap.

**A worked example** of step 4: two tasks, one direction each, $u_1 = (1, 0)$ and $u_2 = (0.6, 0.8)$, with cosine 0.6 (53° apart). The closest orthonormal pair is $(0.95, -0.32)$ and $(0.32, 0.95)$: each direction turns by the same 18.4°, away from the other, and they end at 90°.

![Two dashed arrows, u₁ = (1, 0) and u₂ = (0.6, 0.8), 53 degrees apart, and two solid arrows, (0.95, −0.32) and (0.32, 0.95), at 90 degrees: each turned away from the other by the same angle](assets/tsv-example.png)

- **No direction is favored:** both move by the same amount, the smallest change that makes them orthogonal.

With TSV-M, the coefficient needs no tuning: it "consistently achieves the best results with α = 1.0" ([Gargiulo et al., 2025][tsv], Section 6.3). Both steps matter: on 8, 14 and 20 tasks, keeping fewer directions alone did slightly worse than task arithmetic, while the two together reached 92.3%, 87.9% and 84.3% normalized accuracy, against 76.5%, 72.1% and 66.8% for task arithmetic, with a ViT-B/32 (Vision Transformer) model ([Gargiulo et al., 2025][tsv], Table 4).

## How they compare

Average accuracy on the same image tasks, CLIP (Contrastive Language-Image Pre-training) ViT-B/16 ([Marczak et al., 2025][iso], Table 1):

| Rule | 8 tasks | 14 tasks | 20 tasks |
|---|---|---|---|
| one fine-tuned model per task | 94.6 | 92.8 | 93.2 |
| task arithmetic | 75.4 | 70.5 | 65.8 |
| TIES | 79.7 | 73.2 | 68.2 |
| TSV-M | 89.0 | 84.6 | 80.6 |
| Iso-C | 90.6 | 84.8 | 79.6 |
| Iso-CTS | 91.1 | 86.4 | 82.4 |

- **Rules on whole layers** (TSV-M, Iso-C, Iso-CTS) gain far more than rules weight by weight (TIES).
- **DARE** isn't in this table: it was tested on language models, as a step in front of other rules ([Yu et al., 2024][dare], Section 4).
- The ordering depends on how the task vectors were made: with curvature-regularized fine-tuning, plain task arithmetic already beat TIES, TSV and Iso-C in one study ([porrello2026dataless](../../../../literature/porrello2026dataless.md), Table 4, p. 20, p. 8).

## Limits

- **Coefficients:** TIES and Iso-C still need a scaling coefficient chosen on validation data; TSV-M was found to work with 1.0 ([Gargiulo et al., 2025][tsv], Section 6.3).
- **Assumptions about the changes:** DARE assumes small changes; trimming assumes most entries are redundant.
- **All tasks at once:** these rules see all task vectors together; with models arriving one by one, the sign vote and the SVD of the sum must be recomputed or approximated, which [continual merging](continual-merging.md) addresses.
- **Still below separate models:** at 20 tasks, the best rule above is about 11 points under one model per task.

## Key points

- Adding task vectors suffers from **redundant small changes**, **sign conflicts** and **dominant shared directions**.
- **TIES** trims each task vector to its largest entries, elects a sign per weight, and averages only the agreeing changes.
- **DARE** drops most entries at random and scales the rest by $1/(1-p)$, keeping outputs right on average; it needs small changes.
- **Iso-C** sums the layer's task matrices and sets all their singular values to the mean, so no direction dominates.
- **TSV-M** keeps each task's main singular directions, makes them orthogonal across tasks, and works without tuning the coefficient.
- Rules that work on **whole layers** (TSV-M, Iso-C) close far more of the gap than rules working **weight by weight**.

## Sources

- Yadav, P., et al. (2023), [TIES-Merging: Resolving Interference When Merging Models][ties], arXiv:2306.01708: redundant parameters and sign conflicts (Section 3, Figures 3–4), the three steps (Section 4.2, Algorithm 1), the recipe without validation (Section 5). Read on 2026-12-02.
- Yu, L., et al. (2024), [Language Models are Super Mario: Absorbing Abilities from Homologous Models as a Free Lunch][dare], arXiv:2311.03099 (ICML 2024 version): DARE, its expectation argument (Section 3.1), use before merging (Section 3.2), the size of fine-tuning changes and when DARE fails (abstract, Sections 1, 4.6). Read on 2026-12-02.
- Marczak, D., et al. (2025), [No Task Left Behind: Isotropic Model Merging with Common and Task-Specific Subspaces][iso], arXiv:2502.04959 (v3): cosine similarity and subspace alignment (Sections 3.2–3.3, Figure 3), Iso-C (Section 4.1, Algorithm 1), Iso-CTS (Section 4.2), results (Table 1, Section 5.1). Read on 2026-12-02.
- Gargiulo, A. A., et al. (2025), [Task Singular Vectors: Reducing Task Interference in Model Merging][tsv], arXiv:2412.00081 (v3): task singular vectors and low rank (Sections 3.1–3.2), interference from overlapping singular vectors (Section 3.3), TSV-M and whitening (Section 4.2, Proposition 4.1, Algorithm 1), ablation (Table 4), the coefficient (Section 6.3). Read on 2026-12-02.
- [porrello2026dataless](../../../../literature/porrello2026dataless.md): TIES, TSV and Iso-C on regularized task vectors (Table 4, p. 20, p. 8).
- The TIES, Iso-C and TSV examples are worked out for this doc; the DARE and spectrum figures are computations on random numbers, not published results.

[ties]: https://arxiv.org/abs/2306.01708
[dare]: https://arxiv.org/abs/2311.03099
[iso]: https://arxiv.org/abs/2502.04959
[tsv]: https://arxiv.org/abs/2412.00081
