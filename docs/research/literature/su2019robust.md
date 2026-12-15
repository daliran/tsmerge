# su2019robust — Robust Anomaly Detection for Multivariate Time Series through Stochastic Recurrent Neural Network

- **Status:** verified (2026-12-15)
- **Reference:** Su, Zhao, Niu, Liu, Sun, Pei; ACM (Association for Computing Machinery) SIGKDD (Special Interest Group on Knowledge Discovery and Data Mining) Conference on Knowledge Discovery and Data Mining (KDD), 2019; DOI 10.1145/3292500.3330672 ([references.bib](references.bib); the proceedings pages 2828–2837 come from Crossref, not from the PDF, which gives the DOI, the venue "KDD '19, August 4–8, 2019, Anchorage, AK, USA" and "10 pages", p. 1)
- **Version read:** camera-ready version, as hosted by the authors' lab (NetMan, Tsinghua University), 10 pages: main text pp. 1–9, references p. 9, appendices A–C p. 10. It carries the ACM copyright block and the DOI (p. 1); whether it differs from the ACM Digital Library copy could not be checked (that copy is not open access).
- **Read:** everything (pp. 1–10), including Tables 1–4 and Figures 1–7; Table 2 and Appendices A–B also at scale 3
- **Code:** <https://github.com/smallcowbaby/OmniAnomaly> (footnote 1, p. 3), with the code and the server machine dataset (p. 3)

## In one paragraph

The paper proposes OmniAnomaly, an unsupervised anomaly detector for multivariate time series that learns the normal patterns of an entity (a server, a spacecraft) with a stochastic recurrent neural network: a GRU (gated recurrent unit) carries the temporal dependence, a VAE (variational autoencoder) maps each observation to a stochastic latent variable, the latent variables are linked over time, and a planar normalizing flow makes their posterior non-Gaussian (p. 1, p. 2, p. 4).

- An observation's anomaly score is its reconstruction log-probability given the window that ends at it; a threshold is chosen automatically with an adjusted POT (Peaks-Over-Threshold) method from extreme value theory (p. 5).
- A detected anomaly is interpreted by ranking its dimensions by their own reconstruction probability (p. 5, p. 6).
- **It introduces SMD (Server Machine Dataset):** 28 server machines with 38 metrics each, 5 weeks long, one observation per minute, collected by the authors from a large Internet company, split into equal training and test halves, with anomalies and their anomalous dimensions labeled by domain experts from incident reports (Table 1, p. 1; Appendix A, p. 10).
- On SMD, SMAP (Soil Moisture Active Passive satellite) and MSL (Mars Science Laboratory rover), evaluated with point adjustment, OmniAnomaly reaches an F1 score (harmonic mean of precision and recall) of 0.8857 on SMD with its automatic threshold, 0.9620 with the best threshold, and 0.8599 on the union of the three datasets, 0.09 above the best baseline (Table 2, p. 7; Table 3, p. 8).

## Problem

- **Entity-level detection:** industry devices ("entities") are monitored with many metrics; the paper detects anomalies of the entity as a whole from its multivariate time series rather than metric by metric (p. 1, p. 2).
  - Reasons given: operators care about the entity's status; one model per metric is labor-intensive (e.g. 1485 = 27 × 55 metrics for the MSL rover); one incident usually affects several metrics; a metric's expected value can use the others (pp. 1–2).
- **Setting:** unsupervised, because anomalies are diverse and training labels are lacking (p. 2).
- **Two challenges:** learning robust latent representations that capture both temporal dependence and stochasticity (p. 2); and interpreting a detected entity-level anomaly, which stochastic deep models make harder (p. 2).
- **Problem statement:** a multivariate time series $\mathbf{x} = \{\mathbf{x}_1, \dots, \mathbf{x}_N\}$, $\mathbf{x}_t \in \mathbb{R}^M$; the goal is to decide whether $\mathbf{x}_t$ is anomalous, using the window $\mathbf{x}_{t-T:t} = \{\mathbf{x}_{t-T}, \dots, \mathbf{x}_t\}$ ($T+1$ observations) rather than $\mathbf{x}_t$ alone; the method returns an anomaly score for $\mathbf{x}_t$, compared against a threshold (p. 3).

## Method

### Overall structure

- **Offline training and online detection** share a data preprocessing module: the data are **standardized**, then cut into sliding windows of length $T+1$ (Figure 2, p. 3).
- A training series "usually spanning a period of time (e.g., a couple of weeks)" trains the model, which outputs an anomaly score per observation; the threshold selection module then picks a threshold with POT (p. 3).
- Offline training "can be conducted routinely, e.g., once per week or month" (p. 3).
- Online, a new observation's score is compared with the threshold; a score **below** the threshold means anomalous (p. 3).

### Background: VAE, ELBO, planar flow (p. 4)

The ELBO (evidence lower bound), maximized with SGVB (Stochastic Gradient Variational Bayes) (Eq. 1, p. 4):

$$\mathcal{L}(\mathbf{x}_t) = \mathbb{E}_{q_\phi(\mathbf{z}_t \mid \mathbf{x}_t)}\left[\log p_\theta(\mathbf{x}_t \mid \mathbf{z}_t)\right] - D_{KL}\left[q_\phi(\mathbf{z}_t \mid \mathbf{x}_t) \,\|\, p_\theta(\mathbf{z}_t)\right] = \mathbb{E}_{q_\phi(\mathbf{z}_t \mid \mathbf{x}_t)}\left[\log p_\theta(\mathbf{x}_t \mid \mathbf{z}_t) + \log p_\theta(\mathbf{z}_t) - \log q_\phi(\mathbf{z}_t \mid \mathbf{x}_t)\right]$$

Its Monte Carlo estimate with $L$ samples $\mathbf{z}_t^{(l)} \sim q_\phi(\mathbf{z}_t \mid \mathbf{x}_t)$ (Eq. 2, p. 4):

$$\mathcal{L}(\mathbf{x}_t) \approx \frac{1}{L} \sum_{l=1}^{L} \left[\log p_\theta(\mathbf{x}_t \mid \mathbf{z}_t^{(l)}) + \log p_\theta(\mathbf{z}_t^{(l)}) - \log q_\phi(\mathbf{z}_t^{(l)} \mid \mathbf{x}_t)\right]$$

- $\phi$ and $\theta$ are the parameters of the inference net (*qnet*) and the generative net (*pnet*) (p. 4).
- **Planar NF (normalizing flow):** sample $\mathbf{z}_t^0$ from $q_\phi(\mathbf{z}_t \mid \mathbf{x}_t)$, then $\mathbf{z}_t^K = f^K(f^{K-1}(\dots f^1(\mathbf{z}_t^0)))$ with $f^k(\mathbf{z}_t^{k-1}) = \mathbf{z}_t^{k-1} + \mathbf{u} \tanh(\mathbf{w}^\top \mathbf{z}_t^{k-1} + \mathbf{b})$; the qnet uses $\mathbf{z}_t = \mathbf{z}_t^K$ (p. 4).
- GRU is chosen over LSTM (long short-term memory) because it performs about as well, and suits datasets that are not very large better, with fewer parameters and a simpler structure (p. 4).

### qnet (Figure 3, pp. 4–5)

At time $t$, $\mathbf{x}_t$ and the previous GRU state $\mathbf{e}_{t-1}$ give $\mathbf{e}_t$; $\mathbf{e}_t$ concatenated with $\mathbf{z}_{t-1}$ gives the mean and standard deviation of $\mathbf{z}_t$ (p. 4):

$$\mathbf{e}_t = (1 - \mathbf{c}_t^e) \circ \tanh\left(\mathbf{w}^e \mathbf{x}_t + \mathbf{u}^e(\mathbf{r}_t^e \circ \mathbf{e}_{t-1}) + \mathbf{b}^e\right) + \mathbf{c}_t^e \circ \mathbf{e}_{t-1} \quad (3a)$$

$$\boldsymbol{\mu}_{\mathbf{z}_t} = \mathbf{w}^{\mu_z} h^\phi([\mathbf{z}_{t-1}, \mathbf{e}_t]) + \mathbf{b}^{\mu_z} \quad (3b)$$

$$\boldsymbol{\sigma}_{\mathbf{z}_t} = \mathrm{softplus}\left(\mathbf{w}^{\sigma_z} h^\phi([\mathbf{z}_{t-1}, \mathbf{e}_t]) + \mathbf{b}^{\sigma_z}\right) + \boldsymbol{\epsilon}^{\sigma_z} \quad (3c)$$

- $\mathbf{r}_t^e = \sigma(\mathbf{w}^{r^e}\mathbf{x}_t + \mathbf{u}^{r^e}\mathbf{e}_{t-1} + \mathbf{b}^{r^e})$ is the reset gate and $\mathbf{c}_t^e = \sigma(\mathbf{w}^{c^e}\mathbf{x}_t + \mathbf{u}^{c^e}\mathbf{e}_{t-1} + \mathbf{b}^{c^e})$ the update gate, $\sigma$ the sigmoid (printed "sigmod", p. 4).
- $h^\phi$ is a dense layer with ReLU (rectified linear unit) activation; $\epsilon$ is a small constant against numerical overflow (p. 5).
- $\mathbf{z}_t^0 \sim \mathcal{N}(\boldsymbol{\mu}_{\mathbf{z}_t}, \boldsymbol{\sigma}_{\mathbf{z}_t}^2 \mathbf{I})$, then passed through $K$ planar mappings (p. 5).

### pnet (Figure 3, p. 5)

- **Stochastic variable connection:** a linear Gaussian SSM (state space model) links the latent variables, $\mathbf{z}_t = \mathbf{O}_\theta(\mathbf{T}_\theta \mathbf{z}_{t-1} + \mathbf{v}_t) + \boldsymbol{\epsilon}_t$, with transition and observation matrices $\mathbf{T}_\theta$, $\mathbf{O}_\theta$ and noises $\mathbf{v}_t$, $\boldsymbol{\epsilon}_t$ (p. 5).
- A second GRU and dense layer reconstruct $\mathbf{x}_t$ from $\mathbf{z}_t$ (p. 5):

$$\mathbf{d}_t = (1 - \mathbf{c}_t^d) \circ \tanh\left(\mathbf{w}^d \mathbf{z}_t + \mathbf{u}^d(\mathbf{r}_t^d \circ \mathbf{d}_{t-1}) + \mathbf{b}^d\right) + \mathbf{c}_t^d \circ \mathbf{d}_{t-1} \quad (4a)$$

$$\boldsymbol{\mu}_{\mathbf{x}_t} = \mathbf{w}^{\mu_x} h^\theta(\mathbf{d}_t) + \mathbf{b}^{\mu_x} \quad (4b)$$

$$\boldsymbol{\sigma}_{\mathbf{x}_t} = \mathrm{softplus}\left(\mathbf{w}^{\sigma_x} h^\theta(\mathbf{d}_t) + \mathbf{b}^{\sigma_x}\right) + \boldsymbol{\epsilon}^{\sigma_x} \quad (4c)$$

- The reconstruction $\mathbf{x}'_t$ is sampled from $\mathcal{N}(\boldsymbol{\mu}_{\mathbf{x}_t}, \boldsymbol{\sigma}_{\mathbf{x}_t}^2 \mathbf{I})$ (p. 5).

### Training (p. 5)

qnet and pnet are trained together by maximizing the ELBO over windows of length $T+1$ (Eq. 5, p. 5):

$$\tilde{\mathcal{L}}(\mathbf{x}_{t-T:t}) \approx \frac{1}{L}\sum_{l=1}^{L}\left[\log p_\theta(\mathbf{x}_{t-T:t} \mid \mathbf{z}_{t-T:t}^{(l)}) + \log p_\theta(\mathbf{z}_{t-T:t}^{(l)}) - \log q_\phi(\mathbf{z}_{t-T:t}^{(l)} \mid \mathbf{x}_{t-T:t})\right]$$

- First term (negative reconstruction error): $\sum_{i=t-T}^{t} \log p_\theta(\mathbf{x}_i \mid \mathbf{z}_{t-T:i})$, with $p_\theta(\mathbf{x}_i \mid \mathbf{z}_{t-T:i}) \sim \mathcal{N}(\boldsymbol{\mu}_{\mathbf{x}_i}, \boldsymbol{\sigma}_{\mathbf{x}_i}^2 \mathbf{I})$ (p. 5).
- Second term: $\sum_{i=t-T}^{t} \log p_\theta(\mathbf{z}_i \mid \mathbf{z}_{i-1})$, the linear Gaussian SSM initialized with the standard multivariate normal (p. 5).
- Third term: $-\sum_{i=t-T}^{t} \log q_\phi(\mathbf{z}_i \mid \mathbf{z}_{i-1}, \mathbf{x}_{t-T:i})$, with $\mathbf{z}_i^0 = \boldsymbol{\mu}_{\mathbf{z}_i} + \boldsymbol{\xi}_i \boldsymbol{\sigma}_{\mathbf{z}_i}$, $\boldsymbol{\xi}_i \sim \mathcal{N}(\mathbf{0}, \mathbf{I})$, then the planar flow (p. 5).
- The second and third terms together are the regularization (Kullback-Leibler loss) (p. 5).

### Anomaly score (p. 5)

The score of $\mathbf{x}_t$ is its reconstruction log-probability given the window that ends at it:

$$S_t = \log p_\theta(\mathbf{x}_t \mid \mathbf{z}_{t-T:t})$$

A high score means $\mathbf{x}_t$ is well reconstructed; $\mathbf{x}_t$ is anomalous if $S_t$ is **below** the threshold (p. 5).

### Automatic threshold: adjusted POT (pp. 3, 5)

- **Scores from the training data:** "during offline training", the scores $\{S_1, \dots, S_{N'}\}$ of the $N'$ training observations form a univariate series; the threshold $th_F$ is set offline from it (p. 5; Figure 2, p. 3).
- **Lower tail:** POT fits a GPD (generalized Pareto distribution) to the tail of a distribution; since anomalies here are at the low end, the GPD is adapted (Eq. 6, p. 5):

$$\bar{F}(s) = P(th - S > s \mid S < th) \sim \left(1 + \frac{\gamma s}{\beta}\right)^{-\frac{1}{\gamma}}$$

- $th$ is an initial threshold, set empirically to a low quantile; $\gamma$ and $\beta$ are the GPD shape and scale, estimated by MLE (maximum likelihood estimation) (p. 5).
- The final threshold (Eq. 7, p. 5):

$$th_F \simeq th - \frac{\hat{\beta}}{\hat{\gamma}}\left(\left(\frac{qN'}{N'_{th}}\right)^{-\hat{\gamma}} - 1\right)$$

  where $q$ is the desired probability to observe $S < th$, $N'$ the number of observations, $N'_{th}$ the number of $S_i < th$ (p. 5).
- Two parameters to tune, "model-wide": the low quantile (e.g. less than 7%) and $q$ (e.g. $10^{-4}$) (p. 5).

### Interpretation (pp. 5–6)

The diagonal Gaussian makes the score factorize over dimensions (Eq. 8, p. 6):

$$\log p_\theta(\mathbf{x}_t \mid \mathbf{z}_{t-T:t}) = \sum_{i=1}^{M} \log p_\theta(x_t^i \mid \mathbf{z}_{t-T:t})$$

- So $S_t = \sum_{i=1}^{M} S_t^i$, with $S_t^i = \log p_\theta(x_t^i \mid \mathbf{z}_{t-T:t})$ (p. 6).
- A detected anomaly is interpreted by sorting the $S_t^i$ in ascending order into the list $AS_t$: the smaller $S_t^i$, the larger the contribution of dimension $i$ (p. 6).
- It applies to other detectors whose reconstruction $p(x_t \mid z)$ is a diagonal Gaussian, such as LSTM-VAE (p. 6).

## Experimental setup

### Datasets (Appendix A, p. 10; Table 1, p. 1)

| Dataset | Entities | Dimensions | Training set size | Testing set size | Anomaly ratio (%) |
|---|---|---|---|---|---|
| SMAP | 55 | 25 | 135183 | 427617 | 13.13 |
| MSL | 27 | 55 | 58317 | 73729 | 10.72 |
| SMD | 28 | 38 | 708405 | 708420 | 4.16 |

(Table 4, p. 10; sizes are numbers of observations, the ratio is the anomalies in each testing subset.)

- **SMAP and MSL:** two public datasets from NASA (National Aeronautics and Space Administration) [6], each with a training and a testing subset, anomalies labeled in both testing subsets (p. 10).
- **SMD, what it is:**
  - "a new 5-week-long dataset which was collected by us from a large Internet company, and it was publicly published on Github" (p. 10);
  - 28 entities (server machines), 38 metrics per entity; the metric names given are "CPU load, network usage, memory usage, etc." (Table 1, p. 1), CPU meaning central processing unit;
  - Figure 1 shows an 8-metric, 2-day snippet of one SMD machine with two anomalous regions; its metrics are TCP (Transmission Control Protocol) active opens, TCP retransmissions, memory usage, CPU load, disk write, ETH1 inflow, UDP (User Datagram Protocol) out and TCP timeout (Figure 1, p. 2);
  - the paper does not list the 38 metrics, name the company, or give the collection dates.
- **Sampling:** observations in all three datasets are "equally-spaced 1 minute apart" (p. 10; also p. 3 for the Figure 1 example).
- **SMD split:** "We divided the SMD into two subsets of equal size: the first half is the training set and the second half is the testing set" (p. 10).
- **SMD labels:** "Anomalies and their anomalous dimensions in SMD testing set have been labeled by domain experts based on incident reports" (p. 10). The anomalous dimensions are the ground truth $GT_t$ of the interpretation evaluation; SMAP and MSL have no such ground truth (p. 8).
- **SMD subsets:** the POT parameters differ for "three subsets of SMD" (p. 10); the paper does not say what the subsets are.
- **Training labels:** the paper doesn't say whether the training halves contain anomalies.

### Metrics (p. 6)

- Precision, recall and F1 $= \frac{2 \times \mathrm{Precision} \times \mathrm{Recall}}{\mathrm{Precision} + \mathrm{Recall}}$, with $\mathrm{Precision} = \frac{TP}{TP + FP}$ and $\mathrm{Recall} = \frac{TP}{TP + FN}$, from true positives, false positives and false negatives (p. 6).
- **F1** uses each model's own threshold method; **F1$_{best}$** enumerates all thresholds and keeps the best F1, for models without a threshold method or to get "a model's best F1 in theory" (p. 6).
- **Point adjustment (from Donut [24]):** "For any observation in the ground truth anomaly segment, if it is detected as an anomaly, we think this segment is detected correctly and all observations in the segment are considered to have been correctly detected as anomalies"; observations outside ground-truth segments are scored as usual; all metrics in the paper use it (p. 6).
- **Interpretation:** HitRate@P% $= \frac{\mathrm{Hit}@\lfloor P\% \times |GT_t| \rfloor}{|GT_t|}$, the overlap between the ground-truth dimensions $GT_t$ and the top $\lfloor P\% \times |GT_t| \rfloor$ dimensions of $AS_t$, with $P$ = 100 or 150, averaged over all detected anomalies (p. 8).
  - Example: $AS_t = \{2, 3, 6, 1, 5, 4\}$, $GT_t = \{2, 6\}$ gives 0.5 at 100% and 1.0 at 150% (p. 8).

### Baselines (p. 6)

- LSTM-NDT (LSTM with nonparametric dynamic thresholding) [6], EncDec-AD (an LSTM encoder-decoder that detects anomalies from reconstruction errors) [11], DAGMM (Deep Autoencoding Gaussian Mixture Model) [27], LSTM-VAE (an LSTM-based variational autoencoder) [16] (p. 6; descriptions p. 3).
- Donut [24], a VAE-based univariate detector for seasonal KPIs (key performance indicators) (reference [24], p. 9), applied per metric with the rule: the entity is anomalous at $t$ if at least $M'$ of its $M$ univariate series are anomalous; the best $M'$ is 1, 10 and 5 for SMAP, MSL and SMD (p. 6).
- Donut and EncDec-AD have no threshold method, so they appear only in F1$_{best}$ (Figure 4, p. 6).

### Hyperparameters (Appendix B, p. 10)

- Window length $T + 1 = 100$; GRU and dense layers 500 units; $\epsilon = 10^{-4}$; z-space dimension 3; planar NF length 20 (p. 10).
- Batch size 50, 20 epochs with early stopping, Adam, initial learning rate $10^{-3}$; gradient clipping by norm at 10.0; L2 regularization $10^{-4}$ on all layers (p. 10).
- **Validation:** 30% of the training data is held out (p. 10).
- **POT:** $q = 10^{-4}$ for all datasets; low quantile 0.07 for SMAP, 0.01 for MSL, and 0.0001, 0.0025 and 0.005 for the three subsets of SMD (p. 10).
- One NVIDIA GeForce GTX 1080 Ti (11 GB); training time about 48, 11 and 87 minutes per epoch for SMAP, MSL and SMD (p. 10).
- The paper doesn't say whether one model is trained per entity or one per dataset.

## Results

### Detection with each model's own threshold (Table 2, p. 7)

All with point adjustment (p. 6). Total is the union of the three datasets (p. 6).

| Method | SMAP P | SMAP R | SMAP F1 | MSL P | MSL R | MSL F1 | SMD P | SMD R | SMD F1 | Total P | Total R | Total F1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| LSTM-NDT | 0.8965 | 0.8846 | **0.8905** | 0.5934 | 0.5374 | 0.5640 | 0.5684 | 0.6438 | 0.6037 | 0.7598 | 0.7794 | **0.7694** |
| DAGMM | 0.5845 | 0.9058 | 0.7105 | 0.5412 | 0.9934 | **0.7007** | 0.5951 | 0.8782 | 0.7094 | 0.5835 | 0.9042 | 0.7093 |
| LSTM-VAE | 0.8551 | 0.6366 | 0.7298 | 0.5257 | 0.9546 | 0.6780 | 0.7922 | 0.7075 | **0.7842** | 0.7782 | 0.7075 | 0.7411 |
| OmniAnomaly | 0.7416 | 0.9776 | **0.8434** | 0.8867 | 0.9117 | **0.8989** | 0.8334 | 0.9449 | **0.8857** | 0.7797 | 0.9586 | **0.8599** |

(Bold as printed: the best baseline and OmniAnomaly in each F1 column.)

- OmniAnomaly beats all baselines on MSL and SMD and is slightly below LSTM-NDT on SMAP; on Total it exceeds LSTM-NDT by 0.09 (p. 6).
- Its precision and recall are above 0.74 on all three datasets, which no baseline achieves (p. 6).

### Automatic threshold against the best threshold (Table 3, p. 8)

| OmniAnomaly | SMAP | MSL | SMD |
|---|---|---|---|
| F1 obtained through POT | 0.8434 | 0.8989 | 0.8857 |
| F1$_{best}$ | 0.8535 | 0.9014 | 0.9620 |

- POT is "only slightly lower than F1$_{best}$ (0.003~0.077)" (p. 8); on SMD the gap is 0.0763.

### Best-threshold comparison (Figure 4, p. 6)

- F1$_{best}$ of all six methods is shown only as a bar chart, without printed values (Figure 4, p. 6).
- On Total, OmniAnomaly outperforms LSTM-NDT by 0.086 in F1$_{best}$ (0.8871 vs. 0.8012) (p. 6).
- For the methods in Table 2 "there is no significant difference between their F1 and F1$_{best}$" (p. 6).

### Ablations (Figure 5, pp. 7–8; Figure 7, p. 10)

- Variants (p. 7): C1 replaces the GRU with a simple RNN (recurrent neural network) or an LSTM; C2 connects z-space variables in the qnet only, the pnet only, or neither; C3 replaces the planar NF with a Gaussian; C4 replaces POT with the best threshold. C1–C3 are compared with F1$_{best}$ (p. 7).
- Values are only in the bar chart (Figure 5, p. 7). Stated findings: the simple RNN is worse than the LSTM and OmniAnomaly, and OmniAnomaly is slightly better than the LSTM variant (p. 8); OmniAnomaly with both connections beats the three C2 variants, with little benefit on MSL (p. 8); planar NF helps, less on MSL (p. 8).
- F1$_{best}$ does not change significantly for z-space dimensions from 3 to 32; 3 is used for all datasets (Figure 7 and Appendix C, p. 10).

### Interpretation on SMD (p. 8)

| Method | HitRate@100% | HitRate@150% |
|---|---|---|
| OmniAnomaly | 0.8002 | 0.8919 |
| LSTM-VAE | 0.5046 | 0.6239 |

### Latent space (Figure 6, p. 8)

- The 3-dimensional z-space variables of SMD: anomalous samples "highly overlap" with normal ones (p. 8).
- A normal observation set to all zeros (a change of 385,069 standard deviations) keeps a z-space representation very close to the original (p. 8): the latent variables stay normal, so the reconstruction probability of an anomaly is low (p. 8).

## Assumptions and limitations

- **Point adjustment everywhere:** all reported precision, recall and F1 use it (p. 6).
- **POT parameters set per dataset:** the low quantile of POT differs per dataset and per SMD subset (p. 10); the paper calls the two parameters "model-wide" and set empirically (p. 5).
- **Scores for POT come from the training data** (p. 5); the paper doesn't discuss the effect of anomalies in that data.
- **Preprocessing is only named:** "data standardization" (p. 3), with no statistics or scope given.
- **Choosing $M'$ for Donut** needs domain knowledge and varies by dataset (p. 6).
- **Automatic selection of the z-space dimension** for new datasets "is difficult and not be studied in our paper" (p. 10).
- **Not stated:** the 38 metric names, the company, the dates of collection, what the three SMD subsets are, and whether models are trained per machine or per dataset.

## Relevance to this thesis

**Our reading:**

- **The SMD facts for [smd.md](../method/datasets/smd.md):** 28 server machines of a large Internet company, 38 metrics each (CPU, network, memory and the like; only 8 named, in Figure 1), 5 weeks at one observation per minute, first half training and second half test, anomalies and their dimensions labeled by domain experts from incident reports (pp. 1, 2, 10).
  - Table 4's sizes (708,405 and 708,420) and anomaly ratio (4.16%) match the released files as measured in smd.md (p. 10).
  - 5 weeks at one per minute is about 50,400 observations, in the range of the per-machine totals measured in smd.md (about 47,400 to 57,500 rows, training plus test): roughly 5 weeks per machine, not 5 weeks split across machines. The paper doesn't state this.
  - The paper says its preprocessing standardizes the data (p. 3); it doesn't mention that the released values are already scaled to 0–1 (smd.md finding 5).
  - The "three subsets of SMD" with their own POT quantiles (p. 10) likely correspond to the machine groups 1, 2 and 3 of the release; the paper doesn't say so.
- **Protocol lessons:**
  - The paper's headline numbers use point adjustment (p. 6), which [kim2022towards](kim2022towards.md) shows inflates F1; they are not comparable with an unadjusted protocol.
  - The paper's own gap between POT and the best threshold on SMD (0.8857 vs. 0.9620, Table 3, p. 8) shows how much an F1 depends on the threshold rule.
  - Its validation is a 30% hold-out of training data (p. 10), its window 100 observations (p. 10).
- **Interpretation labels:** HitRate@P% (p. 8) is a ready metric for whether a detector points at the right channels, which smd.md mentions as a use of the interpretation labels.

## Quotes worth keeping

> "SMD (Server Machine Dataset) is a new 5-week-long dataset which was collected by us from a large Internet company, and it was publicly published on Github. We divided the SMD into two subsets of equal size: the first half is the training set and the second half is the testing set. Anomalies and their anomalous dimensions in SMD testing set have been labeled by domain experts based on incident reports." (p. 10)

> "The observations in these three datasets are all equally-spaced 1 minute apart." (p. 10)

> "For any observation in the ground truth anomaly segment, if it is detected as an anomaly, we think this segment is detected correctly and all observations in the segment are considered to have been correctly detected as anomalies. The observations outside the ground truth anomaly segment are treated as usual. We adopt the point-adjust way to calculate the performance metrics in our paper." (p. 6)

> "During data preprocessing, the dataset is transformed by data standardization, and then it is segmented into sequences through sliding windows [21] of length T + 1." (p. 3)
