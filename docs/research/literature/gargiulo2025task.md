# gargiulo2025task — Task Singular Vectors: Reducing Task Interference in Model Merging

- **Status:** verified (2026-12-15)
- **Reference:** Gargiulo, Crisostomi, Bucarelli, Scardapane, Silvestri, Rodolà; CVPR 2025; arXiv 2412.00081 ([references.bib](references.bib))
- **Version read:** arXiv v3, 20 pages: main text pp. 1–9 (acknowledgments p. 9), references pp. 9–11, appendix pp. 12–20
- **Read:** everything: main text and appendices A–E
- **Code:** <https://github.com/AntoAndGar/task_singular_vectors> (p. 2, footnote 1)

## In one paragraph

The paper studies task vectors layer by layer instead of as one flat vector: for every layer with a matrix of weights, the change made by fine-tuning on a task is a **task matrix**, and its singular value decomposition (SVD) gives the **task singular vectors** (TSV) (pp. 1, 3).

Its four contributions (p. 2):

- **an SVD study of per-layer task matrices:** they are **low-rank** (keeping 3% of each task's singular components costs 1.5% of mean accuracy, pp. 3–4), and the interplay of singular vectors of different tasks is measured by an interference score, **STI** (Singular Task Interference) (p. 4);
- **TSV-C** (TSV-Compress) keeps only the top singular components of each task, compressing task vectors to 10% of their size while keeping 99% of the accuracy, for when the task is known at inference (pp. 1, 4);
- **TSV-M** (TSV-Merge), a merging method: keep the top $1/T$ of each task's singular components, decorrelate the tasks' singular vectors by whitening (equivalently, orthogonal Procrustes), rebuild and add to the pre-trained weights (pp. 4–6); and
- extensive experiments on computer vision datasets, with analyses of what makes TSV-M work (p. 2).

On image classification with CLIP (Contrastive Language-Image Pre-training) vision transformers, TSV-M beats task arithmetic by about 15 accuracy points on ViT-B-32 and reaches 96.98% normalized accuracy on 8 tasks with ViT-L-14, with the scaling coefficient fixed to $\alpha = 1$ (p. 6, p. 8).

## Problem

Task arithmetic merges models by adding task vectors, but "by treating entire networks as flat parameter vectors, it overlooks key structural information and is susceptible to task interference" (p. 1).

The flat view limits analysis to coarse measures such as the cosine similarity between task vectors (p. 1).

**Setting** (p. 2, p. 5): the multi-task setting where one pre-trained model is fine-tuned separately on each task, and the fine-tuned models are merged without further training.

- **TSV-C** assumes the task index is known or inferred at inference, e.g. by a router as in mixture-of-experts methods (p. 4).
- **TSV-M** addresses the standard merging problem, where the task identity is not known beforehand (p. 4).

**Requirements compared with other methods** (Table 1, p. 2): TSV-M needs no additional training, no extra storage, and no validation inputs or labels; TSV-C needs extra storage but none of the others. Task arithmetic (TA), TIES-Merging (TrIm, Elect Sign & merge, the name from [yadav2023ties](yadav2023ties.md)) and Consensus-TA are listed as needing validation inputs and labels.

## Method

### Task arithmetic, per layer

Task arithmetic as written in the paper, with $T$ tasks, a scaling factor $\alpha$ and task vectors $\tau_i = \theta_{\mathrm{ft}_i} - \theta_{\mathrm{pre}}$ (Eq. 1, p. 3):

$$\theta_{\mathrm{MT}} = \theta_{\mathrm{pre}} + \alpha \frac{\sum_{i=1}^T \tau_i}{T}$$

The same at layer $l$ (Eq. 2, p. 3):

$$\theta_{\mathrm{MT}}^{(l)} = \theta_{\mathrm{pre}}^{(l)} + \alpha \frac{\sum_{i=1}^T \Delta_i^{(l)}}{T}, \qquad \Delta_i^{(l)} = \theta_{\mathrm{ft}_i}^{(l)} - \theta_{\mathrm{pre}}^{(l)}$$

- When layer $l$ has a matrix structure, $\Delta_i^{(l)}$ is the **per-layer task matrix** of task $i$; "When this is not the case, our framework defaults to standard TA" (p. 3).
- The layer index is dropped below: $\Delta_i$ (p. 3).

### Task singular vectors

The SVD of each task matrix (p. 3):

$$\Delta_i = U_i \Sigma_i V_i^\top$$

$U_i$ and $V_i$ hold the left and right singular vectors, $\Sigma_i$ the singular values; the singular vectors are the **Task Singular Vectors** (p. 3).

**The sum of task matrices in SVD form** (Eq. 3, p. 3): with $U = [U_1 \cdots U_T]$ (column-wise concatenation of the left TSVs), $V = [V_1 \cdots V_T]$ (the right TSVs) and $\Sigma$ block-diagonal with $\Sigma_1, \dots, \Sigma_T$:

$$M = U \Sigma V^\top = \sum_{i=1}^T U_i \Sigma_i V_i^\top = \sum_{i=1}^T \Delta_i$$

For $T = 2$ (p. 3):

$$M = \begin{bmatrix} U_1 & U_2 \end{bmatrix} \begin{bmatrix} \Sigma_1 & 0 \\ 0 & \Sigma_2 \end{bmatrix} \begin{bmatrix} V_1^\top \\ V_2^\top \end{bmatrix} = \Delta_1 + \Delta_2$$

The concatenation breaks properties of an SVD (p. 3):

- $U$ and $V$ are no longer orthogonal, because singular vectors of different tasks may overlap;
- singular values of different tasks can differ a lot in magnitude, which "may bias the merging process toward tasks with larger singular values".

**Our reading:** the text calls $V$ "the row-wise concatenation of the right TSVs" (p. 3), while Algorithm 1 writes $V \leftarrow [V_1 \,|\, V_2 \,|\, \dots \,|\, V_T]$ (p. 6); for $M = U \Sigma V^\top$ to hold, the columns of the $V_i$ (the right singular vectors) are placed side by side, as in Algorithm 1.

### Low-rank approximation

By the Eckart–Young theorem, the best rank-$k$ approximation in Frobenius norm of each task matrix keeps the top-$k$ singular values and their vectors (Eq. 4, p. 3):

$$\hat\Delta_i = \sum_{j=1}^k \sigma_j^i u_j^i v_j^{i\top}$$

The reduced aggregation matrix, with $\hat U_i$, $\hat V_i$ the top-$k$ singular vectors and $\hat\Sigma_i$ the top-$k$ singular values of task $i$ (Eq. 5, p. 4):

$$\hat M = \sum_{i=1}^T \hat U_i \hat\Sigma_i \hat V_i^\top = \sum_{i=1}^T \sum_{j=1}^k \sigma_j^i u_j^i v_j^{i\top}$$

### Singular Task Interference (STI)

With $U$, $\Sigma$, $V$ the concatenations above for one layer (Eq. 6, p. 4):

$$\mathrm{STI}\left(\{\Delta_i\}_{i=1}^T\right) = \left\| (U^\top U - I)\, \Sigma\, (V^\top V - I) \right\|_1$$

- High inner products in $U^\top U$ and $V^\top V$ "imply a higher likelihood of interference"; minimal interference ideally gives identity matrices (p. 4).
- The intuition: overlapping singular vectors suggest shared features across tasks, which can interfere when the models are merged (p. 4).
- The paper does not say which matrix norm $\|\cdot\|_1$ is (**our reading:** most likely the sum of absolute entries; to check in the code).
- The interference definition is operational: "interference is any cross-task interaction that hinders the merging process", and STI is "empirically validated" by the gains observed when it is minimized (Appendix E.2, p. 18).

**Two-task, rank-1 example** (Appendix A, p. 12): with one singular vector per task, $U^\top U$ (and $V^\top V$) is

$$\begin{bmatrix} 1 & \langle u_1, u_2 \rangle \\ \langle u_2, u_1 \rangle & 1 \end{bmatrix}$$

- orthogonal vectors: identity, no interference;
- collinear vectors (0° or 180°): off-diagonal $\pm 1$, "complete interference": "a double scaling effect when the vectors agree and complete cancellation when they disagree";
- partially collinear: interference, constructive or destructive, "proportional to the cosine of the angle between the singular vectors".

### TSV-C: compression

Given a known or inferred task index $h$, the other tasks' components are set to zero in Eq. 5 (Eq. 7, p. 4):

$$\hat M = \sum_{i=1}^T \mathbb{1}_{[i = h]} \sum_{j=1}^k \sigma_j^i u_j^i v_j^{i\top} = \sum_{j=1}^k \sigma_j^h u_j^h v_j^{h\top} = \hat\Delta_i$$

The last term is printed as $\hat\Delta_i$; the next sentence calls the result "a low-rank approximation of $\Delta_h$" (p. 4), so $\hat\Delta_h$ is meant (**our reading:** a typo).

- The same $k$ is taken from every task, "to ensure that each layer is compressed by a factor of $\frac{1}{T}$ relative to the original dimension"; a larger $k$ approximates better but compresses less (p. 4).
- Storage: only the top $\frac{1}{T}$ singular vectors per task are stored, "a fixed storage requirement of approximately twice the size of the original model, regardless of the number of tasks" (p. 6).

**Storage count** (Appendix B.3, p. 14): a network with $L$ two-dimensional layers of size $d \times m$ and $N$ one-dimensional layers of size $c$ has $L(dm) + Nc$ parameters. TSV keeps, per 2-D layer, $U$ of size $d \times k'$, $V$ of size $k' \times m$ and $k'$ singular values, with $k' \ll k = \min(d, m)$:

$$\mathrm{Params(TSV)} = L\left((d k') + k' + (k' m)\right) + N c$$

which is smaller than the original when (Eq. 10, p. 14)

$$k' < \frac{d m}{d + m + 1}$$

- Figures 2, 11 and 12 suggest $k' < 0.1 \times \min(d, m)$ keeps most of the performance (p. 14).
- With $k' = k/T$ the inequality "is always satisfied for $T \geq 3$" (p. 14).

### TSV-M: merging

To reduce STI, the TSVs of different tasks (the columns of $\hat U$ and $\hat V$) are decorrelated by **whitening** (p. 4):

$$X \mapsto X (X^\top X)^{-\frac{1}{2}}$$

applied to both $\hat U$ and $\hat V$. "For improved numerical stability", whitening is rewritten as an **orthogonal Procrustes problem** (Eq. 8, p. 4):

$$\min_{\hat U_\perp} \|\hat U_\perp - \hat U\|_F \quad \text{s.t.} \quad \hat U_\perp^\top \hat U_\perp = I$$

and likewise for $\hat V$. Its closed-form solution, from the SVD $\hat U = P D Q^\top$, is $\hat U_\perp = P Q^\top$ (p. 4).

**Proposition 4.1** (p. 4): whitening $X \mapsto X (X^\top X)^{-\frac{1}{2}}$ and Procrustes $X \mapsto P Q^\top$, with $X = P D Q^\top$ the SVD of $X$, are equivalent. Proof: $X^\top X = Q D^2 Q^\top$, so $(X^\top X)^{-1/2} = Q D^{-1} Q^\top$ and $X (X^\top X)^{-1/2} = P D Q^\top Q D^{-1} Q^\top = P Q^\top$ (p. 4).

- $\hat U^\top \hat U$ is positive definite, hence invertible, if $\hat U$ has full column rank (Proposition C.1 and Corollary C.2, pp. 14–15), so the whitening is defined.
- In practice the two forms gave "slightly different results that may be attributed to numerical errors" in PyTorch (Appendix D.2.1, p. 17). For the eigendecomposition form they compute (p. 17)

  $$\Lambda^{-\frac{1}{2}} = \mathrm{diag}\left(\frac{1}{\sqrt{|\lambda_i|} + \epsilon}\right), \qquad \epsilon = 10^{-12}$$

  with the absolute value guarding against small negative eigenvalues (magnitude below $10^{-6}$) from numerical error.
- Gram-Schmidt is judged "ineffective in this context" because it orthogonalizes vectors one after the other "without minimizing deviation from the original set" (p. 7).

**Algorithm 1, TSV-Merge** (p. 6). Input: task matrices $\Delta_1, \dots, \Delta_T$ and scaling factor $\alpha$; output: merged weights $\theta_{\mathrm{MT}}$.

1. For each task $i$: compute the SVD $\Delta_i = U_i \Sigma_i V_i^\top$ and keep the first $\frac{1}{T}$ of the singular components of $U_i$, $\Sigma_i$ and $V_i$.
2. Concatenate: $U \leftarrow [U_1 \,|\, \dots \,|\, U_T]$, $\Sigma \leftarrow \mathrm{block\text{-}diag}(\Sigma_1, \dots, \Sigma_T)$, $V \leftarrow [V_1 \,|\, \dots \,|\, V_T]$.
3. SVD of $U$ and $V$: $U = P_U D_U Q_U^\top$, $V = P_V D_V Q_V^\top$.
4. Orthogonal matrices: $U_\perp = P_U Q_U^\top$, $V_\perp = P_V Q_V^\top$.
5. Reconstruct: $\hat M \leftarrow U_\perp \Sigma V_\perp^\top$.
6. Merged weights: $\theta_{\mathrm{MT}} \leftarrow \theta_{\mathrm{pre}} + \alpha \hat M$.

The singular values $\Sigma$ are kept as they are; only the singular vectors change (Algorithm 1, p. 6).

**Our reading:**

- Algorithm 1 adds $\alpha \hat M$, where $\hat M$ is built from the *sum* of the task matrices (Eqs. 3 and 5), with no $\frac{1}{T}$; Eqs. 1–2 write task arithmetic with an average. So $\alpha = 1$ in TSV-M corresponds to $\alpha = T$ in the averaged form of Eq. 1. Which convention the reported baseline coefficients use is to check in the code.
- With $k = r/T$ per task, where $r = \min(d, m)$, the concatenated $U$ has about $r$ columns in total, so it can be made orthonormal; the rank kept per task shrinks as the number of tasks grows.

**Which layers** (Appendix B.1, p. 12; p. 3):

- SVD applies to two-dimensional matrices; for "layers that are not represented as matrices (e.g., normalization layers) we default to standard Task Arithmetic".
- For those layers: "we employ Knut's [sic] algorithm [47] to compute the average efficiently", where [47] is Welford (1962) (p. 12).
- In the ViT models, each transformer block counted as a "Layer $n$" contains two attention matrices and two MLP (multi-layer perceptron) matrices (p. 8); the per-layer plot also lists the positional and token embeddings and the visual projection (Figure 14, p. 17).

### Why low rank before orthogonalization: Theorem 6.1

**Theorem 6.1** (p. 7; proof in Appendix C.3, pp. 15–16): let $T > 4$, $U = [U_1, \dots, U_T]$ the concatenation of $T$ orthogonal $n \times n$ matrices, $\hat U$ the same with each $U_i$ truncated to its first $k$ columns, and $X$, $\hat X$ the Procrustes orthonormalizations of $U$ and $\hat U$. If

$$k \leq n \frac{T - 2\sqrt{T}}{T}$$

then

$$\|U - X\|_F \geq \|\hat U - \hat X\|_F$$

- In words: orthogonalizing truncated matrices introduces less approximation error than orthogonalizing full-rank ones, under the rank condition (p. 7).
- Example: for $T = 10$, $\frac{T - 2\sqrt{T}}{T} \geq \frac{1}{3}$, and the choice $k \approx \frac{n}{T} = \frac{n}{10}$ satisfies $k \leq \frac{n}{3}$ (p. 7).
- Key steps (p. 16): $\|U - X\|_F = \sqrt{n}(\sqrt{T} - 1)$, since all singular values of $U$ equal $\sqrt{T}$; and $\|\hat X - \hat U\|_F \leq \sqrt{n + kT - 2\sqrt{kT}}$ (Eqs. 14–17).

## Experimental setup

**Models** (p. 5): CLIP with three ViT (Vision Transformer) visual encoders: ViT-B-32, ViT-B-16, ViT-L-14.

**Benchmarks** (p. 5): image classification suites of 8, 14 and 20 tasks, as in Wang et al. (2024, "Localizing task information for improved model merging and compression", ref. [46], p. 10):

- 8 tasks: Cars, DTD, EuroSAT, GTSRB, MNIST, RESISC45, SUN397, SVHN;
- 14 tasks: the 8 plus CIFAR100, STL10, Flowers102, OxfordIIITPet, PCAM, FER2013;
- 20 tasks: the 14 plus EMNIST, CIFAR10, Food101, FashionMNIST, RenderedSST2, KMNIST.

**Checkpoints** (Appendix B.1, p. 12): the existing fine-tuned models and classification heads of Wang et al.'s codebase were reused "without additional fine-tuning".

**Baselines** (pp. 5–6): zero-shot, weight averaging, task arithmetic, Consensus Merging (Consensus TA); for compression, TALL-Mask+TIES, which stores sparse binary masks of each task's weights (p. 6, Table 3, p. 7); in the appendix, AdaMerging (p. 18).

**Metrics** (Appendix B.1, Eq. 9, p. 12): average absolute accuracy and average normalized accuracy,

$$\text{Normalized Accuracy} = \frac{1}{T} \sum_{i=1}^T \frac{\mathrm{accuracy}(\theta_{\mathrm{MT}}, t_i)}{\mathrm{accuracy}(\theta_{\mathrm{ft}_i}, t_i)}$$

**Hyperparameters:**

- Rank kept: the first $\frac{1}{T}$ of each task's singular components (Algorithm 1, p. 6).
- Scaling factor for all merging methods of Table 2: one $\alpha$, optimized "when feasible" over $\{0.0, 0.1, \dots, 2.9, 3.0\}$ on the average validation performance across tasks (Appendix B.2, p. 13).
- TSV-M "does not strictly depend on this hyperparameter": $\alpha = 1.0$, which removes the need for validation data (p. 8, p. 13).
- Evaluation in batches of 32 images (p. 13).
- Figure 7 uses 7 subsets of 8 tasks out of the 20, listed in Appendix B.2 (pp. 13–14), computed with the whitening form "to speed up computation" (p. 13).

**Compute** (p. 13): PyTorch, one NVIDIA 4060Ti GPU (graphics processing unit) with 16 GB and an Intel i7-6800K with 64 GB of RAM (random-access memory); a shared HTCondor cluster with NVIDIA P6000 GPUs for runs needing more than 64 GB of RAM.

## Results

**Low rank of task matrices** (Figure 2, p. 4; Appendix D.2.2, p. 17), mean absolute accuracy over 20 tasks against the fraction of singular components kept:

| Model | Full rank | Drop at a small fraction kept |
|---|---|---|
| ViT-B-32 | 91.37 | −1.5% at 3% kept (p. 3) |
| ViT-B-16 | 93.17 (Figure 11, p. 14) | −1.3% at 3% (p. 17) |
| ViT-L-14 | 94.73 (Figure 12, p. 14) | −1.1% at 2% (p. 17) |

Per task, low rank sometimes beats full rank, e.g. EuroSAT, PCAM, STL10 and RenderedSST2 on ViT-B-32 (Figure 17, p. 19; **our reading** of the plots).

**Model merging** (Table 2, p. 6). Average absolute accuracy (%), normalized accuracy (%) in parentheses:

| Method | B-32, 8 | B-32, 14 | B-32, 20 | B-16, 8 | B-16, 14 | B-16, 20 | L-14, 8 | L-14, 14 | L-14, 20 |
|---|---|---|---|---|---|---|---|---|---|
| Zero-shot | 48.26 (53.59) | 57.21 (63.69) | 56.10 (62.41) | 55.34 (59.34) | 61.28 (66.19) | 59.73 (64.52) | 64.70 (68.00) | 68.20 (72.15) | 65.23 (68.99) |
| Weight averaging | 66.34 (72.13) | 64.34 (71.12) | 61.04 (67.53) | 72.22 (76.60) | 69.46 (74.82) | 65.31 (70.36) | 79.56 (83.15) | 76.73 (81.10) | 71.60 (75.60) |
| Task arithmetic | 70.79 (76.55) | 65.32 (72.09) | 60.52 (66.79) | 75.41 (79.58) | 70.52 (75.89) | 65.78 (70.76) | 84.93 (88.65) | 79.41 (83.95) | 74.01 (78.07) |
| Consensus TA | 75.03 (80.84) | 70.39 (77.36) | 65.43 (71.98) | 79.39 (83.86) | 74.39 (79.92) | 69.76 (74.93) | 86.34 (90.08) | 82.22 (86.94) | 79.00 (83.22) |
| **TSV-M** | **85.86 (92.31)** | **80.06 (87.88)** | **77.07 (84.29)** | **89.01 (93.94)** | **84.58 (91.01)** | **80.57 (86.45)** | **92.98 (96.98)** | **89.17 (94.43)** | **87.72 (92.50)** |

- On ViT-B-32, TSV-M beats task arithmetic and Consensus TA by +15.45% and +10.71% absolute accuracy on average (p. 6).
- On ViT-L-14 with 8 tasks, 96.98% normalized accuracy: "only a −3.02% reduction in average accuracy" against eight separate fine-tuned models (p. 6).
- Per-dataset accuracies: Figure 4 (p. 5), Figures 9–10 (p. 13), confusion matrices of one ViT-L-14 merged over 20 tasks in Figure 18 (p. 20).

**Compression** (Table 3, p. 7). Average absolute accuracy (%), normalized in parentheses:

| Method | B-32, 8 | B-32, 14 | B-32, 20 | B-16, 8 | B-16, 14 | B-16, 20 | L-14, 8 | L-14, 14 | L-14, 20 |
|---|---|---|---|---|---|---|---|---|---|
| Fine-tuned | 92.83 (100) | 90.88 (100) | 91.37 (100) | 94.64 (100) | 92.76 (100) | 93.17 (100) | 95.81 (100) | 94.29 (100) | 94.73 (100) |
| TALL-Mask+TIES | 93.13 (100.37) | 90.92 (100.04) | 91.11 (99.70) | 94.68 (100.04) | 92.69 (99.90) | 93.05 (99.87) | 95.96 (100.15) | 93.40 (99.09) | 93.91 (99.16) |
| TSV-C | 92.62 (99.74) | 90.29 (99.28) | 90.64 (99.14) | 94.47 (99.79) | 92.25 (99.41) | 92.53 (99.27) | 95.68 (99.85) | 94.04 (99.72) | 94.42 (99.66) |

- TSV-C keeps more than 99% of the original accuracy in every case; the two methods differ by less than 1% on average (p. 6).
- TALL-Mask's storage varies with the masks' compressibility and grows with the number of tasks; TSV-C's is fixed (p. 6). With a fixed budget, TSV-C allows more aggressive compression (Figure 16, p. 18).
- TSV-C beats TALL-Mask+TIES on ViT-L-14 with 14 and 20 tasks (94.04 vs 93.40, 94.42 vs 93.91), read by the authors as "a scaling advantage" (Table 3, p. 7; Appendix D.2.6, p. 18).
- **Our reading:** Appendix D.2.6 describes TALL-Mask instead as having "a fixed requirement defined by model size and number of tasks" (p. 18), which does not agree with p. 6 (storage that varies with compressibility).

**Ablation** (Table 4, p. 7; Tables 5–6, p. 15). Average absolute accuracy (%), change against task arithmetic in parentheses:

| Model | Low-rank | Interference reduction | 8 tasks | 14 tasks | 20 tasks |
|---|---|---|---|---|---|
| ViT-B-32 | no | no | 76.5 (+0.0) | 72.1 (+0.0) | 66.8 (+0.0) |
| ViT-B-32 | yes | no | 75.2 (−1.3) | 71.0 (−1.1) | 66.3 (−0.5) |
| ViT-B-32 | no | yes | 82.6 (+7.4) | 75.7 (+4.7) | 69.9 (+3.6) |
| ViT-B-32 | yes | yes (TSV-M) | 92.3 (+9.7) | 87.9 (+12.2) | 84.3 (+14.4) |
| ViT-B-16 | no | no | 79.6 (+0.0) | 75.9 (+0.0) | 70.8 (+0.0) |
| ViT-B-16 | yes | no | 79.6 (+0.0) | 74.9 (−1.0) | 70.0 (−0.8) |
| ViT-B-16 | no | yes | 84.8 (+5.2) | 79.0 (+4.1) | 73.2 (+3.2) |
| ViT-B-16 | yes | yes (TSV-M) | 93.9 (+9.1) | 91.0 (+12.0) | 86.5 (+13.3) |
| ViT-L-14 | no | no | 88.6 (+0.0) | 84.0 (+0.0) | 78.1 (+0.0) |
| ViT-L-14 | yes | no | 87.9 (−0.7) | 83.4 (−0.6) | 77.2 (−0.9) |
| ViT-L-14 | no | yes | 92.1 (+4.2) | 86.8 (+3.4) | 81.0 (+3.8) |
| ViT-L-14 | yes | yes (TSV-M) | 97.0 (+4.9) | 94.4 (+7.6) | 92.5 (+11.5) |

- The text gives, for ViT-B-32, interference reduction alone "+3.1% to +6.1%" and both steps "+15.8% to +17.5%" over task arithmetic (p. 7).
- **Our reading:**
  - each printed delta is measured from the row above, not from task arithmetic: interference reduction alone is printed +7.4, +4.7, +3.6 against the low-rank row (82.6 − 75.2 = 7.4), and TSV-M +9.7, +12.2, +14.4 against the interference-only row (92.3 − 82.6 = 9.7); the same holds in Tables 5 and 6;
  - the text's ranges are the differences from task arithmetic, computed from the table values: 6.1, 3.6, 3.1 for interference reduction alone (82.6 − 76.5, 75.7 − 72.1, 69.9 − 66.8) and 15.8, 15.8, 17.5 for both steps; so the table's values, not its printed deltas, are the ones to quote, with differences from task arithmetic computed from them;
  - the ablation values match Table 2's *normalized* accuracies (task arithmetic on ViT-B-32, 8 tasks: 76.5 here, 76.55 normalized and 70.79 absolute in Table 2; TSV-M: 92.3 here, 92.31 normalized), although the captions do not say so.
- Low rank alone is slightly worse than task arithmetic; interference reduction alone helps; the two together give the best results (p. 7).
- Orthogonalizing full-rank $U$ and $V$ gives larger approximation errors (sum of Frobenius norms of reconstruction errors across layers) than orthogonalizing the low-rank ones (Figure 5, p. 7, ViT-B-32, 8 tasks).

**Interference across layers** (Figure 6, p. 8; Figure 14, p. 17): on ViT-B-32 with 20 tasks, STI is highest in the first transformer layers and decreases in deeper ones; within each block, it "first increases and then drops in each attention-out layer" (p. 17). The authors read this as early layers capturing features common to tasks (p. 8).

**Interference and accuracy** (Figure 8, p. 8; Figures 13 and 15, pp. 16–17): for 8, 14 and 20 tasks, TSV-M lowers STI to near zero and raises normalized accuracy against task arithmetic on all three models. **Our reading** of Figure 8 (ViT-B-32): task arithmetic's STI is about 90,000 at 20 tasks, 55,000 at 14 and 32,000 at 8.

**Choice of $\alpha$** (Figure 7, p. 8): best average normalized accuracy for $\alpha \in \{0.6, \dots, 1.5\}$ on 17 rows (subsets of 8 tasks, for ViT-B-16, ViT-B-32 and ViT-L-14). The authors: "our approach consistently achieves the best results with $\alpha = 1.0$", "Although purely empirical" (p. 8).

- **Our reading** of the figure: the highlighted best value is at $\alpha = 1.0$ in 9 of the 17 rows, at 1.1 in 3, at 1.2 in 3 and at 0.9 in 2; the largest loss from fixing $\alpha = 1.0$ is 0.96 points (row B-16 4: 94.66 vs 95.62 at 1.2).

**Test-time adaptation** (Appendix D.2.7, p. 18): on a subset of 7 of the 8 tasks, AdaMerging reaches 85.43% and TSV-M 88.93% without test-time adaptation; adding AdaMerging-style adaptation to TSV-M gives 89.87%.

## Assumptions and limitations

- **One pre-trained model, separate fine-tunings, same architecture:** the method works on per-layer differences from the same $\theta_{\mathrm{pre}}$ (pp. 2–3).
- **Only 2-D weight matrices get the SVD treatment;** other layers (e.g. normalization) fall back to task arithmetic (p. 3, p. 12).
- **Uniform rank across tasks** ($\frac{1}{T}$ of each layer's dimension); per-task rank selection is left to future work (p. 8).
- **$\alpha = 1$ is empirical:** "Although purely empirical, this finding spares further tuning and validation data" (p. 8).
- **The interference measure is heuristic:** "a formal definition of interference in model merging is not yet established" (Appendix E.2, p. 18); TSV-M "is motivated by more empirical foundations", while TSV-C rests on low-rank approximation theory (Appendix E.1, p. 18).
- **Theorem 6.1 assumes** $T > 4$ and orthogonal square $n \times n$ blocks $U_i$ (p. 7).
- **Whitening and Procrustes are equivalent in exact arithmetic,** but gave slightly different results numerically (p. 17).
- **TSV-C needs the task identity** at inference (known or from a router) (p. 4).
- **Our reading:**
  - experiments are image classification only, with CLIP ViTs and existing checkpoints; nothing on time series, regression, forecasting or anomaly detection;
  - all task matrices must be available at once (Algorithm 1 takes $\Delta_1, \dots, \Delta_T$), so the method is not built for adding tasks one at a time;
  - the rank per task, $\frac{1}{T}$ of the layer's dimension, shrinks as tasks accumulate;
  - the sum-versus-average convention (Algorithm 1 vs Eq. 1) matters when comparing $\alpha$ across methods;
  - the ablation tables' row-to-row deltas and unstated metric (above) need care when quoting each step's contribution.

## Relevance to this thesis

**Our reading:**

- **TSV-M is one of the task-arithmetic forms** in [update methods](../method/update-methods.md): it reduces interference from the SVD of each layer's task matrix, next to TIES and DARE (Drop And REscale).
- **What to implement,** from Algorithm 1 (p. 6): per 2-D weight matrix, SVD of each task matrix, keep the top $\lfloor r/T \rfloor$ components, concatenate, Procrustes-orthogonalize $U$ and $V$ through their SVD, rebuild with the original singular values, add with $\alpha = 1$; other parameters (biases, normalization) by task arithmetic. Points to settle in the code: the norm in STI, and whether the fallback layers use the average or the sum.
- **Layers of time-series models:** convolution kernels are not 2-D matrices, so under the paper's rule they would fall back to task arithmetic (p. 12); whether to reshape them into matrices is our choice, not the paper's.
- **Our tasks are successive periods of the same signal,** where task matrices may share their main directions far more than different image datasets do; STI (Eq. 6) is a direct way to measure that, per layer, before and after merging.
- **Continual setting:** TSV-M needs all task matrices stored, and its per-task rank falls with $T$; this rules it out for the running-merge form and makes it a stored-task-vectors method in our comparison.
- **Coefficient:** TSV-M's $\alpha = 1$ on the sum of orthogonalized task matrices is a different scale from task arithmetic's $\alpha$ on the average (Eq. 1) or on the sum ([ilharco2023editing](ilharco2023editing.md)); our implementation must state which.
- **The gap to joint training** is not measured here: the reference is the separately fine-tuned models (normalized accuracy, Eq. 9), not a multi-task model.

## Quotes worth keeping

> "by treating entire networks as flat parameter vectors, it overlooks key structural information and is susceptible to task interference." (p. 1)

> "When layer l has a matrix structure, we call its corresponding Δᵢˡ the per-layer task matrix for task i. When this is not the case, our framework defaults to standard TA." (p. 3)

> "even when preserving only 3% of the singular components per task, the mean accuracy drops by merely 1.5%." (p. 3)

> "However, as shown in Fig. 7, our approach consistently achieves the best results with α = 1.0, indicating that no additional scaling is necessary. Although purely empirical, this finding spares further tuning and validation data" (p. 8)

> "For layers that are not represented as matrices (e.g., normalization layers) we default to standard Task Arithmetic." (p. 12)

> "Given that a formal definition of interference in model merging is not yet established, we adopt an operational definition: interference is any cross-task interaction that hinders the merging process." (p. 18)
