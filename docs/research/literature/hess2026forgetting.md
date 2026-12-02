# hess2026forgetting — Forgetting, Plasticity, and Co-observation: A Third Facet of Continual Learning

- **Status:** verified (2026-12-02): checked against the paper by an independent agent (about 260 claims, every table cell, equation and quote exact: 7 minor misstatements, page attributions or unflagged inferences, fixed)
- **Reference:** Hess, Jha, van de Ven, Tuytelaars; 5th Conference on Lifelong Learning Agents (CoLLAs), 2026; arXiv 2608.18803 ([references.bib](references.bib))
- **Version read:** arXiv v1 (stamped 19 Aug 2026 in the margin of p. 1), 21 pages: main text pp. 1–10 (Sections 1–8), acknowledgments p. 11, references pp. 11–14, appendix pp. 15–21 (A–F)
- **Read:** everything: main text, Figures 1–8, appendices A–F with Tables 1–4; references skimmed (only titles used below)
- **Code:** <https://github.com/TimmHess/Co-ob> (p. 2, footnote)

## In one paragraph

The paper argues that the gap between naive sequential training and offline joint training is not fully explained by catastrophic forgetting and loss of plasticity, and names a third factor: **co-observation**, the benefit of seeing training data together (p. 1).

A model trained on one data partition at a time favors local shortcuts and never needs features shared across partitions, so even a learner with perfect stability and plasticity can't recover them (Section 2.1, p. 3).

To isolate the effect, it compares four baselines with linear probing (LP) of frozen features (p. 3):

- **joint (offline)** training on all data;
- **incremental joint** training on all data seen so far;
- an **ensemble** that concatenates frozen copies of the backbone saved after every stage, so nothing is forgotten by construction;
- **naive sequential** training.

The ensemble minus naive measures forgetting, joint minus incremental joint measures loss of plasticity, and incremental joint minus ensemble is attributed to co-observation (Figure 2, p. 4).

On data-incremental "chunking" scenarios (the training set split uniformly at random into identically distributed chunks), with supervised (ResNet-18, a residual network, on CIFAR-100 and ImageNet-100) and self-supervised training (Barlow Twins and I-JEPA, Image-based Joint-Embedding Predictive Architecture, on ImageNet-100), incremental joint training consistently beats the ensemble (Figure 4, p. 6; Tables 1–4, pp. 20–21).

Experience replay closes part of that gap only with large buffers (about 30% of each chunk), while distillation (LwF, CaSSLe) matches the ensemble but not incremental joint training: distillation retains knowledge, replay also restores co-observation (Section 4.2, pp. 7–8).

## Problem

**Question:** does perfectly managing stability and plasticity close the gap between sequential training and joint training? (p. 1)

- Continual learning (CL) is usually assessed against two reference points: naive sequential training as the lower target and offline joint training as the upper target (p. 1).
  - This "forwards the implicit assumption that perfectly managing stability and plasticity during sequential training would close the gap to joint training" (p. 1).
- The authors hypothesize that "even a model with perfect stability and plasticity would still underperform a jointly trained model in terms of its generalization properties" (p. 1).
- They split the challenge of sequential training into two parts (p. 2):
  - the **temporal aspect**, behind forgetting and plasticity;
  - **separate training**, "whereby cross-partition dependencies remain hidden"; its influence is the *co-observation effect*.
- The intuition is linked to multi-task learning theory (Caruana, 1997): simultaneous training gives a mutually beneficial inductive bias (p. 1).

**Setting:** separate training on data subsets $\mathcal{D}_1, \mathcal{D}_2, \ldots, \mathcal{D}_T$; at stage $t$ the model sees only $\mathcal{D}_t$, unless a CL mechanism keeps a memory buffer (Section 2.2, p. 3).

- The experiments use data-incremental "chunking" (Lee & Storkey, 2023): no macroscopic distribution shift, "arguably making it one of the hardest settings to show this effect" (p. 2).
- End-to-end evaluation is avoided because it mixes co-observation with stability-plasticity effects and with confounders such as task-recency bias and class imbalance (p. 3).

## Method

### Conceptual argument (Section 2.1, p. 3)

- A global distribution is partitioned into sequential observations $\mathcal{D}_1$ and $\mathcal{D}_2$.
- Assume a set of generalizable features $Z_{\mathrm{shared}}$ improves prediction across the joint distribution; by multi-task learning theory (Baxter, 2000) its discovery is facilitated by minimizing risk across multiple data variations simultaneously.
- Trained only on $\mathcal{D}_1$, networks favor simpler functions (simplicity bias, Shah et al., 2020) and rely on task-specific shortcuts $Z_{\mathrm{local}}$.
- Since $Z_{\mathrm{shared}}$ was never needed to minimize the loss on $\mathcal{D}_1$, it "becomes unidentifiable from the frozen parameters $\theta_1$".
- An ideal learner moving to $\mathcal{D}_2$ with zero forgetting and full plasticity keeps $\theta_1$, but $\theta_1$ does not encode $Z_{\mathrm{shared}}$, and training on $\mathcal{D}_2$ alone again favors local shortcuts.
- Conclusion: finding $Z_{\mathrm{shared}}$ "fundamentally requires updating features based on their simultaneous performance across both distributions"; "even a model that perfectly retains all past parameter states cannot necessarily synthesize cross-distribution dependencies".

The paper states this argument in words; it gives no formal theorem.

### Evaluation by linear probing (Section 2.2, p. 3; Appendix B.3, p. 16)

- The model is split into a feature extractor (backbone) and a classifier (head); the analysis is entirely on the backbone (p. 3).
- After each stage the backbone is frozen and a **new linear classifier** is trained on its frozen representations using **all available training data** $\bigcup_{t=1}^{T} \mathcal{D}_t$ (p. 3).
  - Evaluating the representation globally means differences "reflect its generalizability, rather than artifacts of a continually shifting decision boundary" (p. 3).
- The head is $\mathbf{W} \in \mathbb{R}^{C \times d_{\mathrm{in}}}$, with $C$ the number of downstream classes and $d_{\mathrm{in}}$ the feature dimension (p. 16).
- Training-set features are computed once and cached; the probe is trained with cross-entropy and SGD (stochastic gradient descent) with momentum and a multi-step or cosine schedule, following Fini et al. (2022); it is evaluated on the test set by top-1 accuracy (p. 16).

### Four baselines (Section 2.3, pp. 3–4; Figure 2, p. 4)

| Baseline | Training | Forgetting mitigated | Co-observation | Plasticity |
|---|---|---|---|---|
| Joint (offline) | one model, all data $\bigcup_{i=1}^{T} \mathcal{D}_i$ at once, from scratch | ✓ | ✓ | ✓ |
| Incremental joint | at stage $t$, all data so far $\bigcup_{i=1}^{t} \mathcal{D}_i$, continued from the previous stage | ✓ | ✓ | ✗ |
| Ensemble | naive sequential training; a frozen copy of the backbone stored after every stage | ✓ | ✗ | ✗ |
| Naive sequential | each stage on $\mathcal{D}_t$ only, initialized from the previous stage's final checkpoint | ✗ | ✗ | ✗ |

Columns 3–5 are Figure 2(c) (p. 4); the training descriptions are from pp. 3–4.

- **Incremental joint** is the "upper target" used for fair comparison: like other CL approaches it is subject to loss of plasticity from repeated optimization; offline joint is included to visualize that degradation (pp. 3–4).
- **Ensemble** is "the most controlled approximation for a perfect-retention baseline"; it is used as "an analytical device", not as a practical CL method (p. 4).

The expected decomposition (Figure 2(b), p. 4), at the last chunk:

- **forgetting** = ensemble − naive;
- **co-observation** = incremental joint − ensemble (the focus of the paper);
- **loss of plasticity** = joint − incremental joint.

### Ensemble construction (Appendix B.1–B.2, p. 16; Section 2.4, p. 4)

- After training on experience $t$, a frozen copy $f_{\theta_t}$ of the backbone is appended to a buffer $\mathcal{B} = \{ f_{\theta_1}, f_{\theta_2}, \ldots, f_{\theta_t} \}$ and never updated (p. 16).
- An input $\mathbf{x}$ goes through all $|\mathcal{B}|$ backbones; the features are concatenated along the channel dimension into $\mathbf{z} \in \mathbb{R}^{|\mathcal{B}| \cdot d}$, with $d$ the feature dimension of one backbone (p. 16).
- **Capacity control:** the dimension grows linearly with the number of stages ($T \times d$, p. 4), so an optional PCA (principal component analysis) reduces $\mathbf{z}$ to $d' = d$ (p. 16).
  - The PCA is fitted only on the representations of the downstream training set, keeping the $d'$ components of largest variance; the fitted projection is then applied unchanged to the evaluation set, "to prevent information leakage" (p. 16).
  - It is applied only to the ensemble (p. 16).
  - It "does not perfectly simulate a single model that has mitigated forgetting, but corrects for differences due to architectural bloat" (p. 4).
- **Known confound:** the ensemble lacks the "seamless consolidation of knowledge via forward and backward transfer" of an ideal single model; ablated in Appendix C and found "minor" (p. 4). Appendix C.2 adds that its checkpoints come from a naive sequential learner (p. 17).

### Continual learning mechanisms (Appendix D, p. 18)

Implementation builds on the Avalanche CL library, the CaSSLe framework, and the official I-JEPA codebase (p. 18).

**Experience replay** (D.1, p. 18).

- A buffer $\mathcal{M}$ stores $m$ samples per observed task.
- During experience $t$ it is concatenated to the current data: $\mathcal{D}_t^{+} = \mathcal{D}_t \cup \mathcal{M}$; mini-batches of size $B$ are sampled uniformly from $\mathcal{D}_t^{+}$.
- The expected fraction of buffer samples in a batch is therefore

$$\frac{|\mathcal{M}|}{|\mathcal{D}_t| + |\mathcal{M}|},$$

which "naturally mirrors the data balance observed during cumulative joint training" (p. 18).

**Learning without Forgetting (LwF)**, supervised (D.2, p. 18).

- After experience $t$, a frozen copy of the model $\theta^{t-1}$ is saved as the teacher; its soft predictions on previously seen classes are targets for the student at experience $t+1$.
- With $\mathbf{z}$ and $\mathbf{z}^{\mathrm{prev}}$ the student and teacher logits, the distillation loss for a previous task $\tau$ is the Kullback-Leibler (KL) divergence (Eq. 1, p. 18):

$$\mathcal{L}^{\tau}_{\mathrm{KD}} = \mathrm{KL}\left( \sigma\left( \mathbf{z}^{\mathrm{prev}}_{\mathcal{A}_\tau} / T \right) \,\middle\|\, \sigma\left( \mathbf{z}_{\mathcal{A}_\tau} / T \right) \right)$$

- $\sigma(\cdot)$ is the softmax, $T = 2$ the temperature (as proposed by the original authors), $\mathcal{A}_\tau$ the set of active class indices for task $\tau$ (here $T$ is the temperature, not the number of stages).
- The total loss is a weighted sum of the cross-entropy on the current experience and the distillation loss over all previous tasks; the weight is not given (p. 18).

**CaSSLe**, self-supervised with Barlow Twins (D.3, p. 18): the self-supervised continual-learning distillation framework of Fini et al. (2022), in its decorrelative variant.

- Barlow Twins drives the empirical cross-correlation matrix $\mathbf{C}$ of two augmented views toward the identity: an invariance term (diagonal) and a redundancy-reduction term (off-diagonal).
- At the end of experience $t$, the encoder $f_{\tilde{\theta}}$ and projector $h_{\tilde{\psi}}$ are frozen as the teacher.
- During experience $t+1$, a lightweight, randomly initialized MLP (multilayer perceptron) predictor $g_\phi$ is added to the student; the student gives predictions $\mathbf{P}$, the teacher gives target projections $\tilde{\mathbf{Z}}$ of the same input.
- Distillation loss, over the two views $A$ and $B$ (Eq. 2, p. 18):

$$\mathcal{L}_{\mathrm{distill}} = \frac{1}{2} \left[ \mathcal{L}_{\mathrm{BT}}(\mathbf{P}^A, \tilde{\mathbf{Z}}^A) + \mathcal{L}_{\mathrm{BT}}(\mathbf{P}^B, \tilde{\mathbf{Z}}^B) \right]$$

- The predictor is on the student only: it prevents representation collapse and decouples the current-task projector from the distillation constraint.
- Total objective: the standard Barlow Twins loss on the student's projections plus $\mathcal{L}_{\mathrm{distill}}$ (p. 18).

## Experimental setup

### Proof of principle on MNIST (Section 3, p. 5)

- Data: MNIST (Modified National Institute of Standards and Technology) digits (LeCun et al., 1998).
  - **Task 1** ($\mathcal{D}_1$): odd vs. even, clean images.
  - **Task 2** ($\mathcal{D}_2$): small (0–4) vs. large (5–9), images corrupted with Gaussian noise (severity level 5, *imgaug* library).
  - **Evaluation task:** odd vs. even on noisy images; it needs the decision boundary of Task 1 and the noise robustness of Task 2.
- Model: 3-layer MLP, 400 hidden units per layer.
- Training: 10 epochs per task, batch 64, SGD with peak learning rate 0.01, momentum 0.9, gradient clipping at 1.0, cosine annealing with 5% warm-up.
- Average over three runs with different seeds.

### Chunking experiments (Section 4, pp. 6–7; Appendix A, pp. 15–16)

- **Protocol:** following Lee & Storkey (2023), the training set is "randomly and uniformly partitioned into four identically distributed chunks" $(\mathcal{D}_1, \ldots, \mathcal{D}_4)$ (p. 6); 8 and 12 chunks in Appendix E (p. 19).
- **Models,** all trained from scratch (p. 6):
  - ResNet-18, supervised (cross-entropy), on CIFAR-100 (Canadian Institute For Advanced Research, 100 classes) and ImageNet-100 (IN-100);
  - ResNet-18 with Barlow Twins, self-supervised, on IN-100;
  - ViT-B/16 (Vision Transformer) with I-JEPA, self-supervised, on IN-100.
- **Budget:** a fixed number of iterations per chunk, identical for all methods, calibrated to match the offline joint budget: 100 epochs on CIFAR-100, 90 on IN-100; 400 epochs for Barlow Twins and I-JEPA, "aligned with Fini et al. (2022)" (p. 6).
- **Seeds:** mean and standard error over 3 seeds (6 for I-JEPA's Naive, Ensemble (PCA) and (Incremental) Joint runs; 3 for its replay) (Figure 4 caption, p. 6; Table 4, p. 21).

**Data and augmentation** (p. 15):

| | CIFAR-100 | IN-100 |
|---|---|---|
| Resolution | 32 × 32 | stored at 256 px on the longer side; 224 × 224 crops |
| Training augmentation | random crop (padding 4, reflect), horizontal flip ($p = 0.5$) | RandomResizedCrop to 224 × 224, horizontal flip, RandAugment (2 operations, magnitude 9) |
| Normalization $\mu$ | (0.485, 0.456, 0.406) | (0.4914, 0.4822, 0.4465) |
| Normalization $\sigma$ | (0.229, 0.224, 0.225) | (0.2023, 0.1994, 0.2010) |
| Evaluation | 32 × 32 | center crop 224 × 224 |

**Supervised training** (p. 15):

- ResNet-18; for CIFAR-100 the initial 7 × 7 convolution is replaced by a 3 × 3 one and the first max-pooling removed.
- SGD, momentum 0.9, weight decay $5 \times 10^{-4}$, gradient clipping 1.0.
- Warmup over 5% of the iterations, then cosine annealing; peak learning rate 0.1, final $10^{-5}$.
- CIFAR-100: 9,750 iterations per chunk, batch 128. IN-100: 11,070 iterations per chunk, batch 256.

**Linear probe** (p. 15): following Fini et al. (2022), 100 epochs on the (optionally reduced) frozen features, SGD with momentum 0.9, initial learning rate 0.1, no weight decay, divided by 10 at epochs 60 and 80.

**Barlow Twins** (p. 15):

- ResNet-18 encoder with a 3-layer MLP projector (hidden and output 2048, BatchNorm, ReLU, rectified linear unit).
- Off-diagonal scaling factor $\lambda = 5 \times 10^{-3}$, overall loss scale 0.1.
- Two views per image: random resized crop (scale [0.08, 1.0]), horizontal flip, color jitter, Gaussian blur, random solarization.
- LARS (Layer-wise Adaptive Rate Scaling) optimizer (learning rate 0.4, weight decay $10^{-4}$, momentum 0.9), warmup-cosine schedule, "400 epochs per chunk", batch 256.

**I-JEPA** (pp. 15–16):

- ViT-B/16 encoder (patch 16, 224 × 224 input) with an exponential moving average (EMA) target encoder, momentum annealed from 0.996 to 1.0.
- Predictor: a depth-6 ViT with embedding dimension 384.
- Block masking: one context mask (85–100% of patches) and four target masks (15–20% of patches).
- Smooth-$\ell_1$ (Huber) loss; Adam (learning rate $10^{-3}$, weight decay 0.04), warmup-cosine schedule, "400 epochs per chunk", batch 512.

**CL mechanisms** (Section 4.2, pp. 7–8):

- Replay on IN-100 with buffers of 1250 (∼3%), 6250 (∼15%) and 12500 (∼30%) exemplars "of the data from each previously observed chunk"; new data and buffer combined and sampled i.i.d. (independent and identically distributed) into mini-batches (p. 7).
- Distillation: LwF for supervised, CaSSLe for Barlow Twins (p. 8); no distillation result is reported for I-JEPA (Figure 5, p. 7; Table 4, p. 21).

## Results

### MNIST proof of principle (Figure 3, p. 5)

No table; LP accuracy on the evaluation task, read from the bar chart: naive about 95.0%, ensemble about 95.4%, incremental joint about 97.4%, joint about 97.5%.

- The ensemble beats naive (forgetting); incremental joint beats the ensemble, "pointing to another source of knowledge gain that is not explained by mitigating forgetting" (p. 5).
- Separately, Task 2 teaches noise robustness for small vs. large, but this "does not transfer to the odd/even task when trained sequentially"; with simultaneous observation, "features that serve both objectives are realized" (p. 5).

### Chunking, 4 chunks (Appendix F, pp. 20–21)

LP accuracy (%), mean ± standard error. Rows and values exactly as printed.

Table titles as printed: SL is supervised learning.

**Table 1: SL-CIFAR100** (supervised, CIFAR-100; 3 runs; p. 20):

| Method | Chunk 1 | Chunk 2 | Chunk 3 | Chunk 4 |
|---|---|---|---|---|
| Naive | 60.80 ± 0.31 | 63.54 ± 0.17 | 63.92 ± 0.20 | 64.64 ± 0.16 |
| Ensemble | 60.78 ± 0.30 | 65.93 ± 0.22 | 68.19 ± 0.37 | 70.39 ± 0.04 |
| Ensemble PCA | 60.83 ± 0.37 | 65.81 ± 0.12 | 68.12 ± 0.31 | 70.25 ± 0.06 |
| Incremental Joint | 61.15 ± 0.16 | 68.22 ± 0.03 | 72.45 ± 0.03 | 74.29 ± 0.31 |
| Joint (offline) | – | – | – | 75.18 ± 0.55 |

**Table 2: SL-IN-100** (supervised, IN-100; 3 runs; p. 20):

| Method | Chunk 1 | Chunk 2 | Chunk 3 | Chunk 4 |
|---|---|---|---|---|
| Naive | 73.24 ± 0.48 | 76.66 ± 0.16 | 77.98 ± 0.29 | 78.27 ± 0.21 |
| Ensemble | 73.22 ± 0.42 | 77.48 ± 0.16 | 79.20 ± 0.24 | 80.55 ± 0.10 |
| Ensemble PCA | 73.25 ± 0.43 | 77.47 ± 0.21 | 79.15 ± 0.20 | 80.57 ± 0.11 |
| Incremental Joint | 73.24 ± 0.48 | 79.58 ± 0.12 | 81.85 ± 0.10 | 82.75 ± 0.15 |
| Joint (offline) | – | – | – | 83.68 ± 0.11 |
| Replay ($m_t = 1250$) | 73.07 ± 0.22 | 76.99 ± 0.14 | 78.35 ± 0.63 | 79.41 ± 0.23 |
| Replay ($m_t = 6250$) | 73.06 ± 0.22 | 77.67 ± 0.12 | 79.54 ± 0.13 | 80.55 ± 0.23 |
| Replay ($m_t = 12500$) | 73.25 ± 0.07 | 78.05 ± 0.07 | 80.68 ± 0.15 | 81.27 ± 0.24 |
| LwF | 73.35 ± 0.23 | 77.41 ± 0.15 | 79.44 ± 0.22 | 79.93 ± 0.25 |

**Table 3: Barlow-IN-100** (self-supervised, Barlow Twins, IN-100; 3 runs; p. 21):

| Method | Chunk 1 | Chunk 2 | Chunk 3 | Chunk 4 |
|---|---|---|---|---|
| Naive | 67.47 ± 0.38 | 69.04 ± 0.46 | 69.64 ± 0.14 | 69.25 ± 0.06 |
| Ensemble | 67.56 ± 0.29 | 69.81 ± 0.29 | 70.37 ± 0.43 | 71.25 ± 0.19 |
| Ensemble PCA | 67.57 ± 0.37 | 70.20 ± 0.30 | 71.43 ± 0.30 | 71.53 ± 0.31 |
| Incremental Joint | 67.19 ± 0.45 | 71.61 ± 0.36 | 73.28 ± 0.34 | 73.50 ± 0.41 |
| Joint (offline) | – | – | – | 76.42 ± 0.40 |
| Replay ($m_t = 1250$) | 67.63 ± 0.42 | 69.25 ± 0.24 | 69.83 ± 0.14 | 69.68 ± 0.16 |
| Replay ($m_t = 6250$) | 67.47 ± 0.29 | 69.69 ± 0.12 | 70.93 ± 0.17 | 71.63 ± 0.15 |
| Replay ($m_t = 12500$) | 67.78 ± 0.50 | 70.93 ± 0.04 | 71.99 ± 0.28 | 72.59 ± 0.09 |
| CaSSLe | 67.62 ± 0.25 | 69.96 ± 0.39 | 71.66 ± 0.28 | 72.07 ± 0.23 |

**Table 4: IJEPA-IN-100** (self-supervised, I-JEPA, IN-100; 6 runs for Naive, Ensemble (PCA) and (Incremental) Joint, 3 for Replay; p. 21):

| Method | Chunk 1 | Chunk 2 | Chunk 3 | Chunk 4 |
|---|---|---|---|---|
| Naive | 55.87 ± 0.27 | 55.00 ± 0.38 | 54.63 ± 0.63 | 53.83 ± 0.60 |
| Ensemble | 55.88 ± 0.26 | 58.33 ± 0.41 | 59.11 ± 0.51 | 59.82 ± 0.46 |
| Ensemble PCA | 55.91 ± 0.26 | 57.08 ± 0.55 | 58.12 ± 0.67 | 58.83 ± 0.69 |
| Incremental Joint | 55.80 ± 0.28 | 59.59 ± 0.32 | 61.83 ± 0.62 | 62.64 ± 0.55 |
| Joint (offline) | – | – | – | 69.35 ± 0.38 |
| Replay ($m_t = 1250$) | 55.93 ± 0.69 | 56.18 ± 0.34 | 56.28 ± 0.88 | 54.79 ± 0.99 |
| Replay ($m_t = 6250$) | 55.85 ± 0.31 | 57.07 ± 0.71 | 57.29 ± 0.37 | 56.59 ± 0.65 |
| Replay ($m_t = 12500$) | 56.56 ± 0.10 | 58.72 ± 0.06 | 59.41 ± 0.67 | 60.21 ± 0.99 |

**Our reading,** the decomposition of Figure 2(b) computed from these tables at chunk 4 (percentage points; our arithmetic, not printed in the paper):

| Setting | Forgetting (Ensemble − Naive) | Co-observation (Incr. Joint − Ensemble) | Loss of plasticity (Joint − Incr. Joint) |
|---|---|---|---|
| SL-CIFAR100 (Table 1) | 5.75 | 3.90 | 0.89 |
| SL-IN-100 (Table 2) | 2.28 | 2.20 | 0.93 |
| Barlow-IN-100 (Table 3) | 2.00 | 2.25 | 2.92 |
| IJEPA-IN-100 (Table 4) | 5.99 | 2.82 | 6.71 |

What the authors draw from them:

- **Supervised** (pp. 6–7): naive has the lowest LP accuracy, so forgetting affects the representation "even in the absence of explicit class-incremental distribution shifts"; the ensemble improves on naive and is "not affected" by PCA (the two lines overlap); incremental joint "consistently improves over the ensemble".
- **Self-supervised** (p. 7): the co-observation gap "is also pronounced"; PCA on the ensemble "can occasionally improve" Barlow Twins and degrades I-JEPA, but the ensembles stay below incremental joint for both.
  - I-JEPA's naive accuracy decreases after chunk 1 (Table 4, p. 21; Figure 4b, p. 6).
- **Conclusion** (p. 7): the gap is "a consequence of separate representation learning: synergistic features that span across data partitions cannot be fully realized without simultaneous observation, regardless of the underlying optimization objective".

### Replay and distillation (Section 4.2, pp. 7–8; Figure 5, p. 7)

- Larger buffers give higher accuracy (p. 7).
- Tiny buffers (3%) "struggle to consistently match the diagnostic ensemble"; about 15% "appears sufficient" to match it; 30% "pushes past the ensemble baseline, closing half the gap to incremental joint training"; these results are said to hold for supervised, Barlow Twins and I-JEPA (p. 8).
- Because the training budget is fixed for all setups, larger-buffer gains "are not an artifact of extended optimization on more data" (p. 8).
- Two takeaways (p. 8):
  - replay's effectiveness comes not only from mitigating forgetting "but by actively reintroducing data co-observation";
  - "a significant amount of stored exemplars" is needed to go beyond what forgetting mitigation alone achieves; the number varies with domain and dataset diversity.
- Distillation "closely mirror[s]" the ensemble and the 15% buffer; it is not failing to prevent forgetting, but distilling from the "incomplete" previous representation "does not facilitate the co-observation of information" (p. 8).

**Our reading** of the tables against these claims, at chunk 4:

- 15% replay equals the ensemble on SL-IN-100 (80.55 vs 80.55) and slightly exceeds it on Barlow Twins (71.63 vs 71.25), but stays below it on I-JEPA (56.59 vs 59.82).
- 30% replay closes about a third of the ensemble-to-incremental-joint gap on SL-IN-100 ((81.27 − 80.55) / (82.75 − 80.55) ≈ 0.33), about 60% on Barlow Twins ((72.59 − 71.25) / 2.25), and about 14% on I-JEPA ((60.21 − 59.82) / 2.82).
- So "closing half the gap" and "hold for … I-JEPA" are approximate at best; the printed tables are the reference.

### Ensemble checks (Appendix C, pp. 16–17)

- **Zero forgetting** (Figure 6, p. 17): LP accuracy on the training data of each chunk (as in Lee & Storkey, 2023, since chunks have no separate validation set) never decreases after the chunk has been trained on.
  - Chunk 0's accuracy increases in later stages: concatenating more frozen backbones gives the probe "strictly more features", i.e. backward transfer at the readout level (pp. 16–17).
- **Transfer ablation** (Figure 7, p. 17): an ensemble built from LwF or CaSSLe checkpoints (distillation chosen because it doesn't reintroduce co-observation) gives "marginal (in case of CaSSLe) to no (in case of LwF) improvements", tracks the standard ensemble, and "remains significantly below incremental joint training".
  - The authors conclude the residual gap is due to missing co-observation, "rather than being solely an artifact of poor transfer interaction between isolated checkpoints" (p. 17).
  - Only plotted, no table.

### Longer sequences (Appendix E, p. 19; Figure 8)

- IN-100, 8 and 12 chunks; the per-chunk iteration budget is scaled so total steps match the 4-chunk and joint baselines (p. 19).
  - The text, the Figure 8 caption and the appendix overview (p. 15) describe only the supervised setup; Figure 8 also shows Barlow Twins panels (p. 19).
- The ensemble beats naive but "consistently falls short of incremental joint training" for both lengths (p. 19).
- Only plotted; read from Figure 8 (supervised, approximate): at chunk 8 of 8, incremental joint about 81.5%, ensemble about 77.5%, naive about 73.5%.
- In the Barlow Twins panels the non-PCA ensemble keeps rising and approaches incremental joint at the last chunks (about 70.5% vs 72% at 8 chunks), while the PCA ensemble stays near 68% (Figure 8, p. 19).

## Assumptions and limitations

The authors list three (Section 8, p. 10):

- **Diagnostic methodology:** controlling the ensemble's capacity needs post-hoc dimensionality reduction (PCA); an ideal baseline would match the original parameter count, but the capacity-controlled ensemble is "the most viable analytical proxy".
- **Uniform optimization schedules** chosen for comparability, not for best absolute performance; other continual optimizers might do better, but the co-observation trends are expected "to remain robust".
- **Scale:** only moderate-scale vision tasks; whether billion-parameter over-parameterization "mitigates or exacerbates the need for simultaneous data observation" is left open.

Other points the paper makes:

- The penalty is not claimed to rival catastrophic forgetting in magnitude; forgetting "often remains the most striking source of degradation in many applications" (p. 10).
- With frozen pre-trained backbones, or conservative fine-tuning (slow learning rates, adapters), the co-observation effect is "bypassed" or overpowered by forgetting dynamics; it is expected to matter most in continual pre-training (Section 6.2, p. 10).
- The ensemble is a naive learner's checkpoints, so it lacks ideal forward and backward transfer (p. 4; Appendix C.2, p. 17).
- Replay "inherently conflates the mitigation of forgetting with the benefits of co-observation" (p. 8).

**Our reading:**

- **Only classification, only images, only linear probing:** no end-to-end metric, no regression or forecasting task, no anomaly detection.
- **Only identically distributed chunks** (and the two-task MNIST example): no experiment with temporal or real distribution shift between stages, although the authors argue the effect "does not require a specific continual distribution shift" (p. 1).
- **The argument of Section 2.1 is informal:** no definition of $Z_{\mathrm{shared}}$ that could be measured.
- **Inconsistencies in the printed material:**
  - The ranges of Table 1 (SL-CIFAR100, 60.80 → 75.18) match the panel titled IN-100 in Figure 4a (p. 6), and those of Table 2 (SL-IN-100, 73.24 → 83.68) match the panel titled CIFAR-100; Figure 5a and Figure 7 (both titled IN-100) match Table 2. Either the Figure 4a titles or the Table 1–2 captions are swapped; this note follows the tables.
  - The main text calibrates the self-supervised budget to "400 epochs" total (p. 6), while Appendix A says "400 epochs per chunk" for both Barlow Twins and I-JEPA (pp. 15–16).
  - The CIFAR-100 normalization constants in Appendix A are the usual ImageNet ones and those for IN-100 the usual CIFAR ones (p. 15); printed as is.
  - The replay percentages (∼3%, ∼15%, ∼30%) refer to "each previously observed chunk" (p. 7), but the chunk sizes are not given, so they can't be checked from the paper.
  - Section 2.3 says the ensemble concatenates "all $T$ stored checkpoints" (p. 3); Figure 2's caption and Appendix B say all checkpoints so far, $t$ or $|\mathcal{B}|$ (pp. 4, 16).

## Relevance to this thesis

**Our reading:**

- **A third reason joint training can stay ahead:** the thesis compares joint training with task arithmetic and other continual strategies on data arriving in periods.
  - The paper predicts a gap that remains even with perfect retention: a model that never sees two periods together may never learn features that only pay off across them.
  - So a gap between merging and joint training need not mean the merge "forgot" anything; part of it can be co-observation.
- **Merging is on the ensemble's side of the gap:** task vectors fine-tuned on separate periods never co-observe data, exactly like the ensemble's checkpoints.
  - The ensemble keeps every period's features side by side; merging compresses them into one parameter vector, so it can only add interference on top.
  - **Hypothesis to test:** joint ≥ incremental joint > ensemble of period models ≥ merged model, with the last gap measuring what merging loses beyond separation.
- **The diagnostic transfers to our setting:**
  - **Four baselines:** offline joint, incremental joint (all periods so far, continued from the previous stage), a per-period ensemble, naive sequential fine-tuning. All except the ensemble are strategies we train anyway.
  - **Ensemble with a frozen-feature head:** for forecasting, a linear head on concatenated frozen encoder features is the analogue of linear probing; for anomaly detection there are no labels, so the probe needs another target (e.g. reconstruction or forecasting error), which the paper does not cover.
  - **Capacity control by PCA,** fitted on training features only and applied unchanged to test features (p. 16), carries over directly.
- **Incremental joint separates loss of plasticity from co-observation** (p. 4): useful if we report joint training both from scratch and continued across periods.
- **Fixed iteration budget per stage, identical for all methods** (p. 6; Appendix A, p. 15): a fairness rule to adopt, so that replay or joint training don't win by training longer.
- **Replay as co-observation:** replay with a large enough buffer partly restores co-observation, distillation doesn't (pp. 7–8). For our comparison, replay is the strategy expected to sit between merging and joint training, and the buffer size where it passes the ensemble is a measurable quantity.
- **Chunking vs. our periods:** the paper's chunks are identically distributed; our periods follow time and usually drift, so cross-period features may matter more (or less) than here. Running one i.i.d.-split control next to the temporal split would separate drift from pure separation.
- **Pre-trained backbones may hide the effect** (Section 6.2, p. 10): if the thesis fine-tunes a pre-trained time-series model with small updates, the paper expects forgetting to dominate and co-observation to matter little; training from scratch is where it should show.

## Quotes worth keeping

> "This evaluation framework forwards the implicit assumption that perfectly managing stability and plasticity during sequential training would close the gap to joint training. In our work, we question this assumption." (p. 1)

> "we argue that the challenge of sequential training can be split into two parts: the temporal aspect, which underlies forgetting and plasticity, and the challenge of *separate training*, whereby cross-partition dependencies remain hidden. We refer to the influence of this phenomenon as the *co-observation effect*." (p. 2)

> "Thus, even a model that perfectly retains all past parameter states cannot necessarily synthesize cross-distribution dependencies." (p. 3)

> "Because it is subject to loss of plasticity from repeated optimization, as other continual learning approaches, we utilize it for fair comparison." (p. 3, on incremental joint training)

> "Also, we do not aim to position the ensemble-baseline as a practical motivated choice of a continual learning approach, but use it as an analytical device." (p. 4)

> "Rather, the improved approximation of the joint distribution at the mini-batch level – instantiating the mechanism underlying co-observation – drives altered optimization trajectories that allow the model to synthesize cross-distribution features that perfect retention alone cannot recover." (p. 8)

> "Rather, distillation from the “incomplete” representation of the previous model does not facilitate the co-observation of information that would be required to recover the representational effectiveness found in large-scale replay." (p. 8)

> "In this sense, our work can be understood as demonstrating that even within a single task (rather than multiple different tasks), fragmenting data into separate portions leads to reduced generalization of the model." (p. 9)

> "We emphasize that we do not claim the performance penalty of co-observation universally rivals the sheer magnitude of catastrophic forgetting." (p. 10)
