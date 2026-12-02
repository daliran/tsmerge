# lopezpaz2017gradient — Gradient Episodic Memory for Continual Learning

- **Status:** verified (2026-12-02): checked against the paper by an independent agent (about 180 claims, every table cell, equation and quote exact, the 1/T normalization finding confirmed by recomputation: 4 minor misstatements, 1 unmarked comment and 2 incomplete mismatch lists, fixed)
- **Reference:** Lopez-Paz, Ranzato; NIPS (Conference on Neural Information Processing Systems) 2017; arXiv 1706.08840 ([references.bib](references.bib))
- **Version read:** arXiv v6 (stamped 13 Sep 2022 in the margin of p. 1), 17 pages: main text pp. 1–8 (Sections 1–6), acknowledgements and references pp. 9–10, Appendix A (hyper-parameters) p. 11, Appendix B (full evaluation matrices) pp. 12–17
- **Read:** everything: main text, Algorithm 1, Figure 1, Tables 1–3, Appendices A and B (the 15 matrices of Appendix B read for their summary lines and recomputed from the PDF's text layer, see [Results](#results)); references skimmed
- **Code:** <https://github.com/facebookresearch/GradientEpisodicMemory> (p. 2)

## In one paragraph

The paper formalizes **continual learning**: a model observes, once and one by one, examples $(x_i, t_i, y_i)$ from a sequence of tasks, with a task descriptor $t_i$, and must predict for any task at any time (pp. 1–2).

It makes two contributions (p. 1):

- **an evaluation protocol and three metrics** built on an accuracy matrix $R \in \mathbb{R}^{T \times T}$, where $R_{i,j}$ is the test accuracy on task $t_j$ after learning task $t_i$: **average accuracy (ACC)**, **backward transfer (BWT)**, the influence of a task on earlier ones (large negative BWT is forgetting), and **forward transfer (FWT)**, the influence on later ones (Eqs. 2–4, p. 3);
- **Gradient Episodic Memory (GEM)**, which stores a few examples per task and, at each step, projects the gradient so that the loss on every earlier task's memory does not increase, solving a small quadratic program in its dual (Eqs. 6–11, pp. 3–4).

On MNIST (Modified National Institute of Standards and Technology) Permutations, MNIST Rotations and Incremental CIFAR100 (Canadian Institute For Advanced Research, 100 classes), 20 tasks each, single pass, GEM has the highest ACC of all methods, with near-zero or slightly positive BWT (Figure 1, p. 6; Appendix B, pp. 12–17).

On MNIST Rotations it matches the ACC of a model trained on shuffled iid (independently and identically distributed) data from all tasks (Table 3, p. 7).

## Problem

**Why** (p. 1): Empirical Risk Minimization (ERM) assumes iid examples from a fixed distribution and usually takes multiple passes over the training set.

Learning humans instead "observe data as an ordered sequence, seldom observe the same example twice, they can only memorize a few pieces of data, and the sequence of examples concerns different learning tasks"; straightforward ERM then leads to "catastrophic forgetting" (p. 1).

**The continuum of data** (Eq. 1, p. 1):

$$(x_1, t_1, y_1), \dots, (x_i, t_i, y_i), \dots, (x_n, t_n, y_n),$$

with $t_i \in \mathcal{T}$ a **task descriptor** identifying the task, and $(x_i, y_i) \sim P_{t_i}$ (p. 1).

- Examples are not iid from a fixed distribution over triplets, "since a whole sequence of examples from the current task may be observed before switching to the next task" (p. 1).
- The goal is a model $f : \mathcal{X} \times \mathcal{T} \to \mathcal{Y}$ that predicts $y$ for a test pair $(x, t)$ with $(x, y) \sim P_t$ (pp. 1–2), queried "at any time"; the test pair can belong to a past, the current, or a future task (p. 2).

**Challenges stated** (p. 2):

1. **Non-iid input data:** once tasks switch, a whole sequence from the new task may be observed.
2. **Catastrophic forgetting:** learning new tasks may hurt performance on previously solved tasks.
3. **Transfer learning:** related tasks give an opportunity for faster learning of new tasks and improvements on old ones.

**Assumption:** the continuum is **locally iid**: every triplet satisfies $(x_i, y_i) \overset{iid}{\sim} P_{t_i}(X, Y)$ (p. 2).

**Task descriptors** (p. 2): in the simplest case integers $t_i = i \in \mathbb{Z}$; more generally structured objects (e.g. a paragraph of natural language), which could enable zero-shot learning and disambiguate tasks where the same input needs different targets.

The paper leaves zero-shot learning to future research (p. 2) and uses integer descriptors (p. 3).

**The setting it targets, against most prior work** (p. 2):

| | Most prior work (Rusu et al., Fernando et al., Kirkpatrick et al., Rebuffi et al.) | This paper ("more human-like") |
|---|---|---|
| i) number of tasks | small | large |
| ii) examples per task | large | small |
| iii) passes over each task | several | one |
| iv) metrics | only average performance across tasks | transfer and forgetting |

## Evaluation protocol and metrics (pp. 2–3)

This is the part of the paper most used by later work.

**Training protocol** (p. 2):

- the learner gets one example at a time (or a small mini-batch), as a triplet $(x_i, t_i, y_i)$;
- it "never experiences the same example twice, and tasks are streamed in sequence";
- no order is imposed on tasks, "since a future task may coincide with a past task".

**Transfer, defined in words** (p. 3):

- **Backward transfer (BWT):** "the influence that learning a task $t$ has on the performance on a previous task $k \prec t$".
  - *Positive* when learning $t$ increases performance on some preceding task $k$; *negative* when it decreases it.
  - "Large negative backward transfer is also known as *(catastrophic) forgetting*."
- **Forward transfer (FWT):** "the influence that learning a task $t$ has on the performance on a future task $k \succ t$".
  - Positive forward transfer "is possible when the model is able to perform 'zero-shot' learning, perhaps by exploiting the structure available in the task descriptors".

**The accuracy matrix** (p. 3):

- There is a test set for each of the $T$ tasks.
- After the model finishes learning task $t_i$, its test performance is evaluated on **all $T$ tasks**.
- This builds $R \in \mathbb{R}^{T \times T}$, where $R_{i,j}$ is "the test classification accuracy of the model on task $t_j$ after observing the last sample from task $t_i$".
- $\bar{b}$ is "the vector of test accuracies for each task at random initialization".

So row $i$ is the model after task $i$; the diagonal $R_{i,i}$ is accuracy on a task just learned; entries above the diagonal ($j > i$) are tasks not yet seen; entries below ($j < i$) are past tasks.

**The three metrics** (Eqs. 2–4, p. 3):

$$\mathrm{ACC} = \frac{1}{T} \sum_{i=1}^{T} R_{T,i} \qquad (2)$$

$$\mathrm{BWT} = \frac{1}{T-1} \sum_{i=1}^{T-1} R_{T,i} - R_{i,i} \qquad (3)$$

$$\mathrm{FWT} = \frac{1}{T-1} \sum_{i=2}^{T} R_{i-1,i} - \bar{b}_i \qquad (4)$$

(Summands as printed, without parentheses; the sum is over the difference.)

- ACC: final-model accuracy averaged over all tasks.
- BWT: for each task but the last, accuracy at the end minus accuracy right after learning it.
- FWT: for each task but the first, accuracy just *before* learning it (after the previous task) minus accuracy at random initialization.

**How to read them** (p. 3):

- "The larger these metrics, the better the model."
- "If two models have similar ACC, the most preferable one is the one with larger BWT and FWT."
- "it is meaningless to discuss backward transfer for the first task, or forward transfer for the last task."

**Finer-grained evaluation** (p. 3): $R$ can have more rows than tasks, by evaluating more often; in the extreme, one row per continuum sample, with $R_{i,j}$ the test accuracy on task $t_j$ after the $i$-th example. "Plotting each column of $R$ results into a learning curve."

**In the appendix** (p. 12): each printed matrix has an extra first row, "the baseline test accuracy $\bar{b}$ before training starts", and entry $(i, j)$ is "the test accuracy of the $j$-th task just after finishing training the $i$-th task".

**Normalization of the printed summaries.** **Our reading:** recomputing the three metrics from the 15 matrices of Appendix B (pp. 12–17, numbers taken from the PDF's text layer and checked against the page images for the summary lines) gives:

- ACC equal to the printed "Final Accuracy" in all 15 cases (Eq. 2 as written);
- BWT and FWT equal to the printed "Backward" and "Forward" only when the sums of Eqs. 3–4 are divided by $T = 20$, not by $T - 1 = 19$ (14 of the 15 BWT values agree to the fourth decimal; B.1.1's sum over 20 is -0.19805, printed -0.1980; all 15 FWT values agree).
- With $1/(T-1)$ as printed in Eqs. 3–4, every nonzero BWT and FWT would be larger in magnitude by a factor 20/19; e.g. GEM on MNIST Rotations would have FWT 0.6997 instead of the printed 0.6647.

So the numbers reported in the paper use $1/T$, while the equations state $1/(T-1)$.

## Method: Gradient Episodic Memory (GEM)

### Episodic memory (p. 3)

- The main feature is an **episodic memory** $\mathcal{M}_t$ storing a subset of the observed examples from task $t$, indexed by integer task descriptors (p. 3).
- With integer descriptors, "one cannot expect significant positive forward transfer (zero-shot learning)"; GEM focuses on "minimizing negative backward transfer (catastrophic forgetting) by the efficient use of episodic memory" (p. 3).
- **Budget:** $M$ memory locations in total. If $T$ is known, $m = M/T$ per task; if not, $m$ can be reduced gradually as new tasks arrive (citing Rebuffi et al., 2017) (p. 3).
- **Filling:** "For simplicity, we assume that the memory is populated with the last $m$ examples from each task", although better strategies, such as a coreset per task, could be used (p. 3).

**Loss on a task's memory** (Eq. 5, p. 3), for a predictor $f_\theta$ with $\theta \in \mathbb{R}^p$:

$$\ell(f_\theta, \mathcal{M}_k) = \frac{1}{|\mathcal{M}_k|} \sum_{(x_i, k, y_i) \in \mathcal{M}_k} \ell(f_\theta(x_i, k), y_i). \qquad (5)$$

**Why constraints, not replay or distillation** (pp. 3–4):

- Minimizing the current loss together with (5) "results in overfitting to the examples stored in $\mathcal{M}_k$".
- Keeping past predictions invariant by distillation (Rebuffi et al., 2017) "would deem positive backward transfer impossible".
- Instead, the losses (5) are used as **inequality constraints**, "avoiding their increase but allowing their decrease", so the model "allows *positive* backward transfer", in contrast to Kirkpatrick et al. (2017) and Rebuffi et al. (2017) (pp. 3–4).

### The constrained problem (Eq. 6, p. 4)

On observing $(x, t, y)$:

$$\min_\theta \ \ell(f_\theta(x, t), y) \quad \text{subject to} \quad \ell(f_\theta, \mathcal{M}_k) \le \ell(f_\theta^{t-1}, \mathcal{M}_k) \ \text{ for all } k < t, \qquad (6)$$

where $f_\theta^{t-1}$ is the predictor at the end of learning task $t-1$ (p. 4).

### From loss constraints to gradient constraints (Eq. 7, p. 4)

Two observations (p. 4):

1. Old predictors need not be stored, "as long as we guarantee that the loss at previous tasks does not increase after each parameter update $g$".
2. Assuming the function is locally linear ("as it happens around small optimization steps") and the memory is representative of past tasks, an increase in a previous task's loss can be diagnosed from the angle between its loss gradient and the proposed update.

The constraints become (Eq. 7, p. 4):

$$\langle g, g_k \rangle := \left\langle \frac{\partial \ell(f_\theta(x, t), y)}{\partial \theta}, \frac{\partial \ell(f_\theta, \mathcal{M}_k)}{\partial \theta} \right\rangle \ge 0, \quad \text{for all } k < t. \qquad (7)$$

- If all hold, the update $g$ "is unlikely to increase the loss at previous tasks".
- If one or more is violated, at least one previous task would see its loss increase (p. 4).

### Projection (Eq. 8, p. 4)

When a constraint is violated, $g$ is projected to the closest gradient $\tilde{g}$ in squared $\ell_2$ norm that satisfies all of (7):

$$\min_{\tilde{g}} \ \frac{1}{2} \lVert g - \tilde{g} \rVert_2^2 \quad \text{subject to} \quad \langle \tilde{g}, g_k \rangle \ge 0 \ \text{ for all } k < t. \qquad (8)$$

### Solving it through the dual (Eqs. 9–11, p. 4)

**Generic Quadratic Program (QP)**, primal (Eq. 9) and dual (Eq. 10), with $C \in \mathbb{R}^{p \times p}$, $p \in \mathbb{R}^p$, $A \in \mathbb{R}^{(t-1) \times p}$, $b \in \mathbb{R}^{t-1}$ (notation as printed: $p$ is both the vector and the dimension):

$$\min_z \ \frac{1}{2} z^\top C z + p^\top z \quad \text{subject to} \quad Az \ge b, \qquad (9)$$

$$\min_{u, v} \ \frac{1}{2} u^\top C u - b^\top v \quad \text{subject to} \quad A^\top v - Cu = p, \ \ v \ge 0. \qquad (10)$$

If $(u^\star, v^\star)$ solves (10), there is a solution $z^\star$ to (9) with $Cz^\star = Cu^\star$ (citing Dorn, 1960) (p. 4).

**GEM primal** (p. 4):

$$\min_z \ \frac{1}{2} z^\top z - g^\top z + \frac{1}{2} g^\top g \quad \text{subject to} \quad Gz \ge 0,$$

with $G = (g_1, \dots, g_{t-1})$; the constant $g^\top g$ is discarded. This is a QP on $p$ variables, the number of network parameters, "which could be measured in the millions" (p. 4).

**GEM dual** (Eq. 11, p. 4):

$$\min_v \ \frac{1}{2} v^\top G G^\top v + g^\top G^\top v \quad \text{subject to} \quad v \ge 0, \qquad (11)$$

since $u = G^\top v + g$ and $g^\top g$ is constant.

- A QP on $t - 1 \ll p$ variables, the number of tasks observed so far (p. 4).
- The projected update is recovered as $\tilde{g} = G^\top v^\star + g$ (p. 4).
- **Bias toward positive backward transfer:** "In practice, we found that adding a small constant $\gamma \ge 0$ to $v^\star$ biased the gradient projection to updates that favoured benefitial backwards transfer" (spelling as printed, p. 4).

### Algorithm 1 (p. 5): training a GEM over an ordered continuum

```text
procedure TRAIN(f_θ, Continuum_train, Continuum_test)
  M_t ← {} for all t = 1, …, T
  R ← 0 ∈ R^{T×T}
  for t = 1, …, T:
    for (x, y) in Continuum_train(t):
      M_t ← M_t ∪ (x, y)
      g   ← ∇_θ ℓ(f_θ(x, t), y)
      g_k ← ∇_θ ℓ(f_θ, M_k) for all k < t
      g̃   ← PROJECT(g, g_1, …, g_{t−1}), see (11)
      θ   ← θ − α g̃
    R_{t,:} ← EVALUATE(f_θ, Continuum_test)
  return f_θ, R

procedure EVALUATE(f_θ, Continuum)
  r ← 0 ∈ R^T
  for k = 1, …, T:
    r_k ← 0
    for (x, y) in Continuum(k): r_k ← r_k + accuracy(f_θ(x, k), y)
    r_k ← r_k / len(Continuum(k))
  return r
```

- The pseudo-code includes the computation of $R$, "containing the sufficient statistics to compute the metrics ACC, FWT, and BWT" (p. 4).
- **Our reading:** Algorithm 1 adds every example to $\mathcal{M}_t$ and does not show the budget of $m$ per task described on p. 3; nor does it show the $\gamma$ term.

### A causal compression view (p. 5)

GEM can be read as learning "the subset of correlations common to a set of distributions (tasks)".

It "can (and will in our MNIST experiments) be used to predict target vectors associated to previous or new tasks without making use of task descriptors", a desired feature in causal inference since causal predictions are invariant across environments (p. 5).

## Experimental setup

### Datasets (p. 5)

| Dataset | How tasks differ (p. 5) | Tasks | Per task |
|---|---|---|---|
| MNIST Permutations (Kirkpatrick et al., 2017) | each task applies a fixed permutation of pixels; "the input distribution for each task is unrelated" | 20 | 1000 examples, 10 classes |
| MNIST Rotations | each task contains digits rotated by a fixed angle between 0 and 180 degrees | 20 | 1000 examples, 10 classes |
| Incremental CIFAR100 (Rebuffi et al., 2017) | each task a disjoint subset of $100/T$ classes; "the input distribution is similar for all tasks, but different tasks require different output distributions" | 20 | 2500 examples, 5 classes |

- "The model observes the tasks in sequence, and each example once." (p. 5)
- "The evaluation for each task is performed on the test partition of each dataset." (p. 5)

### Architectures and training (p. 5)

- **MNIST:** fully connected networks, two hidden layers of 100 ReLU (rectified linear unit) units.
- **CIFAR100:** a smaller ResNet18 (He et al., 2015) with three times fewer feature maps across all layers, and **a final linear classifier per task**, "one simple way to leverage the task descriptor" (p. 5).
- All networks and baselines trained with **plain SGD (stochastic gradient descent), mini-batches of 10 samples** (p. 5).
- "All hyper-parameters are optimized using a grid-search (see Appendix A), and the best results for each model are reported." (p. 5)
- $p = 1109240$ parameters for CIFAR100 (p. 7).

### Methods compared (p. 6)

1. **single:** one predictor trained across all tasks.
2. **independent:** one predictor per task, same architecture as single "but with $T$ times less hidden units"; each new one initialized at random or as a clone of the last trained predictor (decided by grid search).
3. **multimodal:** same architecture as single, with a dedicated input layer per task (MNIST only).
4. **EWC** (Elastic Weight Consolidation; the paper uses only the acronym), Kirkpatrick et al. (2017): "the loss is regularized to avoid catastrophic forgetting".
5. **iCaRL** (Incremental Classifier and Representation Learning, per its title in the references, p. 10), Rebuffi et al. (2017): a class-incremental learner classifying with a nearest-exemplar algorithm and using an episodic memory; it "requires the same input representation across tasks", so it runs only on CIFAR100.

"GEM, iCaRL and EWC have the same architecture as 'single', plus episodic memory." (p. 6)

### Hyper-parameter grids (Appendix A, p. 11)

Best values in parentheses: rot = MNIST Rotations, perm = MNIST Permutations, cifar = CIFAR-100 incremental.

| Method | Hyper-parameter | Grid (best) |
|---|---|---|
| single | learning rate | 0.001, 0.003 (rot), 0.01, 0.03 (perm), 0.1, 0.3, 1.0 (cifar) |
| independent | learning rate | 0.001, 0.003, 0.01, 0.03 (perm), 0.1 (rot), 0.3 (cifar), 1.0 |
| | finetune | no, yes (rot, perm, cifar) |
| multimodal | learning rate | 0.001, 0.003, 0.01, 0.03, 0.1 (rot, perm), 0.3, 1.0 |
| EWC | learning rate | 0.001, 0.003, 0.01 (rot), 0.03, 0.1 (perm), 0.3, 1.0 (cifar) |
| | regularization | 1 (cifar), 3 (perm), 10, 30, 100, 300, 1000 (rot), 3000, 10000, 30000 |
| iCARL | learning rate | 0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 1.0 (cifar) |
| | regularization | 0.1, 0.3, 1 (cifar), 3, 10, 30 |
| | memory size | 200, 1280, 2560, 5120 (cifar) |
| GEM | learning rate | 0.001, 0.003, 0.01, 0.03, 0.1 (rot, perm, cifar), 0.3, 1.0 |
| | memory size | 5120 (rot, perm, cifar) |
| | $\gamma$ | 0.0, 0.1, …, 0.5 (rot, perm, cifar), …, 1.0 |

The appendix spells the method "iCARL"; the main text uses both "iCARL" and "iCaRL" (pp. 6–7, 11).

## Results

### Main results: ACC, BWT, FWT (Figure 1 left, p. 6; Appendix B, pp. 12–17)

Figure 1 shows the three metrics as bars; the exact values are the summary lines printed under each matrix in Appendix B ("Final Accuracy", "Backward", "Forward"), copied here. $T = 20$; accuracies are fractions.

| Dataset | Method | ACC | BWT | FWT | Page |
|---|---|---|---|---|---|
| MNIST Permutations | single | 0.6018 | -0.1980 | 0.0093 | 12 |
| | independent | 0.4523 | 0.0000 | 0.0000 | 12 |
| | multimodal | 0.7561 | -0.0275 | 0.0059 | 13 |
| | EWC | 0.6185 | -0.1653 | 0.0054 | 13 |
| | GEM | **0.8260** | 0.0247 | 0.0088 | 13 |
| MNIST Rotations | single | 0.5307 | -0.0896 | 0.4254 | 14 |
| | independent | 0.6241 | 0.0000 | 0.0000 | 14 |
| | multimodal | 0.7585 | -0.0243 | 0.0177 | 14 |
| | EWC | 0.5461 | -0.2047 | 0.5524 | 15 |
| | GEM | **0.8607** | 0.0048 | 0.6647 | 15 |
| CIFAR-100 incremental | single | 0.4631 | -0.1226 | -0.0006 | 15 |
| | independent | 0.4235 | 0.0000 | 0.0000 | 16 |
| | iCARL | 0.5462 | -0.0830 | 0.0000 | 16 |
| | EWC | 0.4984 | -0.0799 | -0.0077 | 16 |
| | GEM | **0.6783** | 0.0042 | -0.0078 | 17 |

As noted under [the metrics](#evaluation-protocol-and-metrics-pp-23), the printed BWT and FWT correspond to dividing by $T$, not $T-1$ (**our reading**, from recomputation).

**What the authors draw** (p. 7):

- "Overall, GEM performs similarly or better than the multimodal model (which is very well suited to the MNIST tasks)."
- "GEM minimizes backward transfer, while exhibiting negligible or positive forward transfer." (As printed; **our reading:** the BWT values show it minimizes *negative* backward transfer.)
- Figure 1 (right) shows the test accuracy on the first task as more tasks are learned: "GEM exhibits minimal forgetting, and positive backward transfer in CIFAR100" (p. 7).
- "GEM performs significantly better than other continual learning methods like EWC, while spending less computation (Table 1)" (p. 7). **Our reading:** no significance test is reported.

**Figure 1 right** (p. 6), qualitatively: on MNIST Permutations GEM stays near 0.8 on task 1 through 20 tasks while single and EWC fall toward about 0.5; independent stays flat near 0.2 (**our reading:** its task-1 predictor is not trained again after task 1).

On MNIST Rotations single and EWC fall to about 0.2–0.3; on CIFAR-100 the curves are noisy, with GEM highest.

**Our reading** of the full matrices: independent has BWT and FWT exactly 0 because each task's column is frozen after its own task and unchanged before it (pp. 12, 14, 16); the large FWT of single, EWC and GEM on MNIST Rotations (0.43–0.66) comes from nearby rotation angles, which a model trained on earlier angles already partly solves.

### Training time (Table 1, p. 6)

CPU (central processing unit) training time in seconds, MNIST experiments:

| task | single | independent | multimodal | EWC | GEM |
|---|---|---|---|---|---|
| permutations | 11 | 11 | 14 | 179 | 77 |
| rotations | 11 | 16 | 13 | 169 | 135 |

- GEM's efficiency comes from optimizing over $T = 20$ variables instead of $p$ parameters (p. 7).
- "GEM's bottleneck is the necessity of computing previous task gradients at each learning iteration." (p. 7)

### Memory size (Table 2, p. 7)

ACC on CIFAR100 as a function of episodic memory size:

| memory size | 200 | 1,280 | 2,560 | 5,120 |
|---|---|---|---|---|
| GEM | 0.487 | 0.579 | 0.633 | 0.654 |
| iCARL | 0.436 | 0.494 | 0.500 | 0.508 |

- GEM's final ACC "is an increasing function of the size of the episodic memory, eliminating the need to carefully tune this hyper-parameter" (p. 7).
- "GEM outperforms iCARL for a wide range of memory sizes." (p. 7)
- **Our reading:** GEM at 5,120 here is 0.654, while Appendix B.3.5 with the same selected memory size (Appendix A) prints 0.6783 (p. 17); likewise iCARL at 5,120 is 0.508 here and 0.5462 in Appendix B.3.3 (p. 16); the paper does not explain the difference.

### Number of passes and the iid oracle (Table 3, p. 7)

ACC/BWT on MNIST Rotations, varying the number of epochs per task:

| method | 1 epoch | 2 epochs | 5 epochs |
|---|---|---|---|
| single, shuffled data | 0.83/ | 0.87/ | 0.89/ |
| single | 0.53/-0.08 | 0.49/-0.25 | 0.43/-0.40 |
| independent | 0.56/-0.00 | 0.64/-0.00 | 0.67/-0.00 |
| multimodal | 0.76/-0.02 | 0.72/-0.11 | 0.59/-0.28 |
| EWC | 0.55/-0.19 | 0.59/-0.17 | 0.61/-0.11 |
| GEM | 0.86/+0.05 | 0.88/+0.02 | 0.89/-0.02 |

- With multiple epochs, each model sees the examples of a task several times "(in random order) before switching to the next task" (p. 7), except the first row.
- "Multiple training passe exacerbate the catastrophic forgetting problem" (as printed, p. 7): memory-less methods (single, multimodal) show more negative BWT and lower ACC.
- Memory-based EWC and GEM gain ACC with more passes; GEM "suffers less negative BWT than EWC, leading to a higher ACC" (p. 7).
- **The first row** is single trained "with iid data from all tasks", which "mimics usual multi-task learning, where each mini-batch contains examples taken from a random selection of tasks" (p. 7).
  - "By comparing the first and last row of Table 3, we see that GEM matches the 'oracle performance upper-bound' ACC provided by iid learning, and minimizes negative BWT." (p. 7)

**Our reading:** the 1-epoch column does not exactly match Appendix B for the same dataset: independent ACC 0.56 vs 0.6241 (p. 14), single BWT -0.08 vs -0.0896 (p. 14), GEM BWT +0.05 vs 0.0048 (p. 15), EWC BWT -0.19 vs -0.2047 (p. 15); the paper does not say whether Table 3 comes from separate runs.

## Assumptions and limitations

- **Task boundaries and identities known:** every example carries its task descriptor $t_i$ (p. 1), the memory is indexed by task (p. 3), and the constraints are one per past task (Eq. 7, p. 4).
  - On MNIST GEM predicts without using descriptors (p. 5), but training still uses them to fill and index the memories.
- **Locally iid** examples within a task (p. 2).
- **Stored data:** GEM keeps raw examples of every past task (p. 3); $M = 5120$ selected for all three datasets (Appendix A, p. 11), varied from 200 to 5,120 in Table 2 (p. 7).
- **Local linearity:** the gradient constraints (7) stand in for the loss constraints (6) only "around small optimization steps" and if the memory is representative (p. 4); the projected update is "unlikely" (not guaranteed) to increase past losses (p. 4).
- **Cost:** one backward pass per past task at each iteration (pp. 7–8); the QP size grows with the number of tasks (p. 4).
- **Classification only:** $R$ is defined with test classification accuracy (p. 3); all experiments are image classification with 20 tasks (p. 5).
- **Hyper-parameter selection:** by grid search, reporting "the best results for each model" (p. 5); the paper does not say on which split.
  - **Our reading:** no validation set is described, so selection appears to be on the test results; no number of runs, seeds or variance is reported.
- **Metric normalization:** the printed BWT and FWT use $1/T$ while Eqs. 3–4 state $1/(T-1)$ (**our reading**, from recomputing Appendix B).
- **$\bar{b}$ is accuracy at random initialization** (p. 3), so FWT measures transfer relative to an untrained model, not to a model trained on the task alone.
- **Stated by the authors** (p. 8), three points for improvement:
  1. GEM does not use structured task descriptors, which could give positive forward transfer (zero-shot learning).
  2. Advanced memory management (e.g. coresets of tasks) was not investigated.
  3. "each GEM iteration requires one backward pass per task, increasing computation time".

## Relevance to this thesis

**Our reading:**

- **The evaluation protocol to adopt:** our data arrive in periods, which play the role of tasks.
  - After training on period $i$, evaluate on the test split of every period $j$, giving a $T \times T$ matrix $R$ (p. 3).
  - Every strategy (sequential fine-tuning, task arithmetic merging, joint training, replay) yields one such matrix, so ACC, BWT and FWT compare them on equal terms.
  - This is the matrix of [transfer-matrix.md](../knowledge/learning/continual-learning/transfer-matrix.md) and the forgetting of [forgetting.md](../knowledge/learning/continual-learning/forgetting.md).
- **Adapting the metrics to our tasks:**
  - Forecasting reports errors (lower is better) and anomaly detection reports scores such as F1 or VUS (volume under the surface); the metrics' sign convention ("larger is better", p. 3) has to be fixed per metric, e.g. by negating errors or reporting differences so that forgetting stays negative.
  - The paper's metrics average raw differences; across periods or datasets of different scale, a relative version may be needed. That is our choice, not the paper's.
- **The normalization must be stated:** the paper's own numbers divide by $T$ while its equations divide by $T - 1$. With few periods (e.g. $T = 4$), the factor $T/(T-1)$ is 1.33, so our protocol doc must say which one we use, and comparisons with published BWT values must check theirs.
- **The baseline $\bar{b}$:** at random initialization (p. 3). For merging from a shared pre-trained model, the natural reference is the pre-trained model's score on each period; FWT relative to it measures what earlier periods add. This is a different quantity from the paper's FWT and must be named differently or documented.
- **Joint training as the oracle:** Table 3's "single, shuffled data" (p. 7) is the paper's "oracle performance upper-bound", i.e. joint training on all tasks. It supports treating joint training as the reference in our comparison, while showing that a continual method can match it in ACC (GEM, 0.86 vs 0.83 at 1 epoch, 0.89 vs 0.89 at 5 epochs).
- **GEM as a continual baseline:** a replay-based method with a constraint instead of a loss term.
  - It needs stored data from past periods and per-period gradients at every step, which task arithmetic does not; it fits a protocol where keeping a small buffer per period is allowed.
  - Its loss (Eq. 5) is generic, so it applies to forecasting losses or reconstruction losses for anomaly detection; the paper tests only classification.
- **A link to interference in weight space:** GEM forbids updates whose inner product with a past task's gradient is negative (Eq. 7, p. 4); merging methods based on orthogonality or projection reason about task vectors in a similar geometric way. A useful contrast for the knowledge docs on interference, not a claim of equivalence.
- **Epochs matter:** more passes per task increase forgetting for memory-less methods (Table 3, p. 7). Our fine-tuning per period is multi-epoch, so sequential fine-tuning should be expected to forget more than in single-pass results; the number of epochs must be fixed and reported.
- **Reporting:** the paper prints the full matrices (Appendix B, pp. 12–17), which made the normalization check above possible. Keeping the full $R$ for every run, not only the summaries, is worth copying.

## Quotes worth keeping

> "we study the problem of *continual learning*, where the model observes, once and one by one, examples concerning a sequence of tasks." (p. 1)

> "These metrics characterize models not only by their test accuracy, but also in terms of their ability to transfer knowledge across tasks." (p. 1)

> "Importantly, examples are not drawn iid from a fixed probability distribution over triplets $(x, t, y)$, since a whole sequence of examples from the current task may be observed before switching to the next task." (p. 1)

> "Large negative backward transfer is also known as *(catastrophic) forgetting*." (p. 3)

> "we construct the matrix $R \in \mathbb{R}^{T \times T}$, where $R_{i,j}$ is the test classification accuracy of the model on task $t_j$ after observing the last sample from task $t_i$." (p. 3)

> "The larger these metrics, the better the model. If two models have similar ACC, the most preferable one is the one with larger BWT and FWT. Note that it is meaningless to discuss backward transfer for the first task, or forward transfer for the last task." (p. 3)

> "Instead, we will use the losses (5) as *inequality constraints*, avoiding their increase but allowing their decrease." (pp. 3–4)

> "If violations occur, we propose to project the proposed gradient $g$ to the closest gradient $\tilde{g}$ (in squared $\ell_2$ norm) satisfying all the constraints (7)." (p. 4)

> "Multiple training passe exacerbate the catastrophic forgetting problem." (p. 7)

> "By comparing the first and last row of Table 3, we see that GEM matches the 'oracle performance upper-bound' ACC provided by iid learning, and minimizes negative BWT." (p. 7)

> "Third, each GEM iteration requires one backward pass per task, increasing computation time." (p. 8)
