# kim2022towards — Towards a Rigorous Evaluation of Time-series Anomaly Detection

- **Status:** verified (2026-12-02): checked against the paper by an independent agent (about 210 claims, every table cell and equation exact: 1 overstated claim, 1 wrong page range, 3 unmarked inferences and 2 minor imprecisions, fixed)
- **Reference:** Siwon Kim, Kukjin Choi, Hyun-Soo Choi, Byunghan Lee, Sungroh Yoon; AAAI Conference on Artificial Intelligence (AAAI), 2022; arXiv 2109.05257 ([references.bib](references.bib))
- **Version read:** arXiv v2 (4 Jan 2022), 11 pages: main text pp. 1–8 (conclusion pp. 7–8, acknowledgement p. 8), references pp. 8–9, appendices A1–A3 pp. 9–11. The PA%K equation (p. 4) is unnumbered; numbering jumps from Eq. 8 (p. 4) to Eqs. 9–10 in Appendix A1 (p. 9)
- **Read:** all 11 pages: main text in full, references, appendices A1 (relaxation of assumptions), A2 (related works), A3 (experimental details). Figures were read for their printed numbers and captions; values that exist only as plotted curves are not extracted, except where marked **Our reading:**
- **Code:** no link is given in the paper

## In one paragraph

Most time-series anomaly detection (TAD) papers report F1 after **point adjustment** (PA): if one step of a labeled anomaly segment is flagged, the whole segment counts as detected (p. 1).

The paper shows, analytically (Eqs. 5–7, p. 3; Eqs. 9–10, p. 9) and experimentally (Table 2, p. 6), that PA can make **uniformly random anomaly scores** reach an F1 after adjustment ($\mathrm{F1_{PA}}$) close to 1 when anomaly segments are long; random scores beat all seven evaluated methods in $\mathrm{F1_{PA}}$ on SWaT (Secure Water Treatment), WADI (Water Distribution), MSL (Mars Science Laboratory) and SMAP (Soil Moisture Active Passive), but not on SMD (Server Machine Dataset), whose anomaly segments are short (Table 2 and p. 6).

Without PA, the point-wise F1 of most methods is below that of two trivial baselines: the **input window itself** as anomaly score (its L2 norm), and the reconstruction error of an **untrained** LSTM (long short-term memory) encoder-decoder (Table 2, p. 6; p. 7).

The paper says only GDN (Graph Deviation Network) "consistently exceeded the baselines for all datasets" (p. 7), though Table 2 itself marks GDN's MSL F1 below them (p. 6; see Results).

The paper proposes:

- the untrained model (or the input itself) as a **baseline** every new method must beat (Section 4.1, p. 4);
- **PA%K**, which adjusts a segment only if more than K% of its steps are flagged, interpolating between $\mathrm{F1_{PA}}$ (K = 0) and F1 (K = 100), with the area under the curve over K as a K-free summary (Section 4.2, pp. 4–5; Figure 6, p. 7).

## Problem

**The question** (p. 2): "whether the current TAD methods that claim to bring significant improvements are being properly evaluated".

**Two pitfalls** (p. 7, Section 6):

1. "since PA overestimate the detection performance, we cannot ensure that a method with higher $\mathrm{F1_{PA}}$ has indeed a better detection capability";
2. "the results have been compared only with existing methods, not against the baseline".

**Setting** (p. 2):

- **Unsupervised TAD:** "only normal data are accessible during the training time"; the model learns patterns of normal signals and assigns low scores to normal and high scores to abnormal inputs (Section 2.2, p. 2).
  - Reconstruction-based methods score by the distance between an input and its reconstruction; forecasting-based methods by the distance between the true and predicted next signal (p. 2; Appendix A2, p. 10).
- **Multivariate** signals from $N$ sensors (p. 2).
- **Anomaly types** (Section 2.1, p. 2): contextual (a different shape), collective ("a small amount of noise accumulated over a period of time") and point anomalies ("a temporary and significant deviation from the expected range"). "Point anomaly is the most dominant type in the current TAD datasets" (p. 2).

**Where PA comes from** (pp. 1–2): proposed by Xu et al. "on the basis that a single alert within an anomaly period is sufficient to take action for system recovery"; it "has become a fundamental step in TAD evaluation", and some studies report only $\mathrm{F1_{PA}}$ without F1 (p. 2).

**Related assessments** (Section 2.3, p. 2): Wu and Keogh (2021) showed limits of benchmark datasets and that a simple "one-liner" detector suffices for some of them; Lai et al. (2021) built a taxonomy of anomaly types and synthesized new datasets. This paper's focus is instead the evaluation protocol and the absence of a baseline (p. 2).

## Method

### Problem formulation (Section 3.1, pp. 2–3)

- Signal from $N$ sensors over time $T$: $\boldsymbol{X} = \{\boldsymbol{x}_1, \dots, \boldsymbol{x}_T\}$, $\boldsymbol{x}_t \in \mathbb{R}^N$ (p. 2).
- Normalized and split into windows with stride 1: $\boldsymbol{W} = \{\boldsymbol{w}_1, \dots, \boldsymbol{w}_{T-\tau+1}\}$, $\boldsymbol{w}_t = \{\boldsymbol{x}_t, \dots, \boldsymbol{x}_{t+\tau-1}\}$, with window size $\tau$ (p. 2).
- Labels $y_t \in \{0, 1\}$, given only for the test set; the goal is to predict $\hat{y}_t$ for all test windows (p. 2).

**Thresholding** (Eq. 1, p. 3):

$$
\hat{y}_t =
\begin{cases}
1, & \text{if } \mathcal{A}(\boldsymbol{w}_t) > \delta \\
0, & \text{otherwise.}
\end{cases}
$$

**Example anomaly score**, the reconstruction error as MSE (mean squared error) (Eq. 2, p. 3), with $\hat{\boldsymbol{w}}_t = f_\theta(\boldsymbol{w}_t)$ the output of a reconstruction model with parameters $\theta$:

$$
\mathcal{A}(\boldsymbol{w}_t) = \mathrm{MSE}(\boldsymbol{w}_t, \hat{\boldsymbol{w}}_t) = \frac{1}{\tau} \left\| \boldsymbol{w}_t - \hat{\boldsymbol{w}}_t \right\|_2
$$

(printed with the norm not squared, p. 3).

**Metrics** (Eq. 3, p. 3):

$$
\mathrm{P} = \frac{\mathrm{TP}}{\mathrm{TP} + \mathrm{FP}}, \quad
\mathrm{R} = \frac{\mathrm{TP}}{\mathrm{TP} + \mathrm{FN}}, \quad
\text{F1 score} = \frac{2 \cdot \mathrm{P} \cdot \mathrm{R}}{\mathrm{P} + \mathrm{R}}
$$

with TP, FP, FN the counts of true positives, false positives and false negatives (p. 3).

### Point adjustment (Eq. 4, p. 3)

Let $\boldsymbol{S} = \{S_1, \dots, S_M\}$ be the $M$ anomaly segments of the test set, $S_m = \{t_s^m, \dots, t_e^m\}$, with $t_s^m$ and $t_e^m$ its start and end (p. 3). PA sets $\hat{y}_t$ to 1 for all $t \in S_m$ if the score exceeds $\delta$ at least once in $S_m$:

$$
\hat{y}_t =
\begin{cases}
1, & \text{if } \mathcal{A}(\boldsymbol{w}_t) > \delta \text{ or } t \in S_m \text{ and } \exists_{t' \in S_m} \mathcal{A}(\boldsymbol{w}_{t'}) > \delta \\
0, & \text{otherwise.}
\end{cases}
$$

$\mathrm{F1_{PA}}$ is the F1 computed with these adjusted labels; F1 without PA is written F1 (pp. 1, 3).

**PA can only raise the scores** (p. 3): PA "increases TP and decreases FN while maintaining FP. Therefore, after the PA, the P, R and consequently F1 score can only increase".

### Random scores reach a high $\mathrm{F1_{PA}}$ (Section 3.2, p. 3)

**Assumptions** (p. 3; restated in Appendix A1, p. 9): one anomaly segment, $\boldsymbol{S} = \{\{t_s, \dots, t_e\}\}$, and scores drawn from a uniform distribution, $\mathcal{A}(\boldsymbol{w}_t) \sim \mathcal{U}(0, 1)$, with a threshold $0 \le \delta' \le 1$.

**Recall as a conditional probability** (Eq. 5, p. 3):

$$
\mathrm{R} = \mathbf{Pr}(\hat{y}_t = 1 \mid y_t = 1) = \mathbf{Pr}(\hat{y}_t = 1 \mid t \in \boldsymbol{S}) = 1 - \mathbf{Pr}(\hat{y}_t = 0 \mid t \in \boldsymbol{S})
$$

**Recall after PA** (Eq. 6, p. 3), as printed:

$$
\begin{aligned}
\mathrm{R} &= 1 - \mathbf{Pr}\left(\forall\, t' \in \boldsymbol{S},\ \mathcal{A}(\boldsymbol{w}_{t'}) < \delta' \mid t \in \boldsymbol{S}\right) \\
&= 1 - \prod_{t' \in \boldsymbol{S}} \mathbf{Pr}\left(\mathcal{A}(\boldsymbol{w}_{t'}) < \delta' \mid t \in \boldsymbol{S}\right) \\
&= 1 - \frac{1}{\gamma} \cdot \prod_{t' \in \boldsymbol{S}} \mathbf{Pr}\left(\mathcal{A}(\boldsymbol{w}_{t'}) < \delta'\right) \\
&= 1 - \frac{1}{\gamma} \cdot \delta'^{\,(t_e - t_s)}
\end{aligned}
$$

where $\gamma = \mathbf{Pr}(t \in \boldsymbol{S})$ is the anomaly ratio of the test set and $\mathbf{Pr}(\mathcal{A}(\boldsymbol{w}_{t'}) < \delta') = \int_0^{\delta'} 1 = \delta'$ (p. 3).

**Precision after PA** (Eq. 7, p. 3), as printed:

$$
\begin{aligned}
\mathrm{P} = \mathbf{Pr}(y_t = 1 \mid \hat{y}_t = 1) &= \mathrm{R} \cdot \frac{\mathbf{Pr}(y_t = 1)}{\mathbf{Pr}(\hat{y}_t = 1)} \\
&= \mathrm{R} \cdot \frac{\gamma}{\mathbf{Pr}(\hat{y}_t = 1, y_t = 1) + \mathbf{Pr}(\hat{y}_t = 1, y_t = 0)} \\
&= \frac{\gamma - \delta'^{\,(t_e - t_s)}}{\left(\gamma - \delta'^{\,(t_e - t_s)}\right) + (1 - \delta')}
\end{aligned}
$$

**Typical values** (p. 3): $\gamma$ "is mostly given between 0 and 0.2"; $t_e - t_s$ "generally ranges from 100 to 5,000 in the benchmark datasets".

**Figure 2** (p. 3): $\mathrm{F1_{PA}}$ against $\delta$ (axis 0.88–1.00) for $t_e - t_s \in \{100, 500, 1000, 2000, 5000\}$ with $\gamma = 0.05$. "If an anomaly segment is considerably long, that is, if $t_e - t_s$ is sufficiently large, $\mathrm{F1_{PA}}$ approaches 1 as $\delta$ increases" (caption, p. 3); "we can always obtain the $\mathrm{F1_{PA}}$ close to 1 by changing $\delta'$, except for the case when the length of the anomaly segment is short" (p. 3).

**Our reading:** from the plotted curves, the peak for $t_e - t_s = 100$ is about 0.76, and the longer segments peak above 0.9 just below $\delta = 1$; the paper itself says the maximum "in this case is only approximately 0.8" when discussing SMD (p. 6).

### Relaxed assumptions (Appendix A1, pp. 9–10)

**Multiple segments** (Eq. 9, p. 9), as printed, with $L$ the length of the input signal, $L \cdot \gamma = \sum_{m=1}^{M} t_e^m - t_s^m$:

$$
\begin{aligned}
\mathrm{R} &= \mathbf{Pr}(\hat{y}_t = 1 \mid y_t = 1) = 1 - \mathbf{Pr}(\hat{y}_t = 0 \mid t \in \boldsymbol{S}) = 1 - \frac{1}{\gamma} \cdot \mathbf{Pr}(\hat{y}_t = 0, t \in \boldsymbol{S}) \\
&= 1 - \frac{1}{\gamma} \cdot \sum_{m=1}^{M} \mathbf{Pr}(\hat{y}_t = 0, t \in S_m)
= 1 - \frac{1}{\gamma} \cdot \sum_{m=1}^{M} \mathbf{Pr}(\hat{y}_t = 0) \cdot \mathbf{Pr}(t \in S_m) \\
&= 1 - \frac{1}{\gamma} \cdot \sum_{m=1}^{M} \prod_{t' \in S_m} \mathbf{Pr}(\mathcal{A}(\boldsymbol{w}_{t'}) < \delta') \cdot \mathbf{Pr}(t \in S_m)
= 1 - \frac{1}{\gamma} \cdot \sum_{m=1}^{M} \delta'^{\,(t_e^m - t_s^m)} \cdot \frac{t_e^m - t_s^m}{L} \\
&= 1 - \sum_{m=1}^{M} \delta'^{\,(t_e^m - t_s^m)} \cdot \frac{(t_e^m - t_s^m)}{\sum_{m=1}^{M} t_e^m - t_s^m}
\end{aligned}
$$

**Precision** (Eq. 10, p. 9):

$$
\mathrm{P} = \mathrm{R} \cdot \frac{\mathbf{Pr}(y_t = 1)}{\mathbf{Pr}(\hat{y}_t = 1)}
= \frac{\gamma \cdot \mathrm{R}}{\mathbf{Pr}(\hat{y}_t = 1, y_t = 0) + \mathbf{Pr}(\hat{y}_t = 1, y_t = 1)}
= \frac{\gamma \cdot \mathrm{R}}{(1 - \delta')\left(1 - \frac{\sum_{m=1}^{M} t_e^m - t_s^m}{L}\right) + \gamma \cdot \mathrm{R}}
$$

- **Figure 7** (p. 10): $\mathrm{F1_{PA}}$ for $\mathcal{A}(\boldsymbol{w}_t) \sim \mathcal{U}(0, 1)$, $\gamma = 0.05$, $M = 6$, average segment length 50, 100, 500, 1000, 2000, 3000. "If the average length of $S_m$ is sufficiently large, which is typical for the majority of benchmark datasets, $\mathrm{F1_{PA}}$ achieves close to 1 depending on $\delta'$" (p. 9).
- **Gaussian scores** (Appendix A1.2, pp. 9–10): with $\mathcal{A}(\boldsymbol{w}_t) \sim \mathcal{N}(0, \sigma)$, $0 < \sigma \ll 1$, $\mathbf{Pr}(\mathcal{A}(\boldsymbol{w}_t) < \delta')$ in Eq. 9 "changes to $\int_{\delta'}^{\infty} \mathcal{N}(0, \sigma)$" (as printed, p. 9); $\mathrm{F1_{PA}}$ again approaches 1 for long segments (Figure 8, $\mathcal{N}(0, 0.02)$, $\gamma = 0.05$, $M = 6$, p. 10). Gaussian scores correspond "to the untrained model initialized with the same distribution" (p. 10).

**Our reading:** in Figures 7–8 the peak $\mathrm{F1_{PA}}$ grows with the average segment length; for length 50 it stays near 0.66–0.67 in both.

### An untrained model gives informative scores (Section 3.3, pp. 3–4)

Weights initialized from $\mathcal{N}(0, \sigma^2)$, "where $\sigma$ is often much smaller than 1", give outputs close to zero, so a distance-based score is about the norm of the input window (Eq. 8, p. 4):

$$
\mathcal{A}(\boldsymbol{w}_t) = \left\| \boldsymbol{w}_t - \eta \right\|_2 \simeq \left\| \boldsymbol{w}_t \right\|_2, \quad \text{where } \eta = f_\theta(\boldsymbol{w}_t) \text{ and } \theta \sim \mathcal{N}(0, \sigma^2)
$$

"In the case of a point anomaly, the specific sensor values increase abruptly. This leads to a larger magnitude of $\|\boldsymbol{w}_t\|_2$ than normal windows, which is connected directly to a high $\mathcal{A}(\boldsymbol{w}_t)$ for GT anomalies" (p. 4).

### Proposal 1: a baseline for TAD (Section 4.1, p. 4)

- "TAD needs to be compared not only with the existing methods but also with the baseline detection performance" (p. 4).
- The baseline: "the F1 measured from the prediction of a randomly initialized reconstruction model with simple architecture, such as an untrained autoencoder comprising a single-layer LSTM" (p. 4).
- "Alternatively, the anomaly score can be defined as the input itself, which is the extreme case of Eq. 8 when the model consistently outputs zero regardless of the input" (p. 4).
- "If the performance of the new TAD model does not exceed this baseline, the effectiveness of the model should be reexamined" (p. 4).
- Later the paper names both Case 2 and Case 3 (below) as the baseline: "it is important to set a baseline as the performance of the untrained model as **Case 2** and **3** and measure the relative improvement against it" (p. 7).

### Proposal 2: PA%K (Section 4.2, pp. 4–5)

**Motivation** (p. 4):

- F1 without PA removes the overestimation, but "depending on the test data distribution, F1 can unexpectedly underestimate the detection capability";
- because of "incomplete test set labeling, some signals labeled as anomalies share more statistics with normal signals. Even if anomalies are inserted intermittently over a period of time, $y_t = 1$ for all $t$ in that period";
- a t-SNE (t-distributed stochastic neighbor embedding) of the SWaT test windows (Figure 3, p. 4) shows most anomalies in a distinct cluster, but some labeled-anomalous windows lying closer to normal data and sharing their patterns.

**The rule** (unnumbered equation, p. 4): apply PA to $S_m$ "only if the ratio of the number of correctly detected anomalies in $S_m$ to its length exceeds the PA%K threshold K":

$$
\hat{y}_t =
\begin{cases}
1, & \text{if } \mathcal{A}(\boldsymbol{w}_t) > \delta \text{ or } t \in S_m \text{ and } \dfrac{\left|\{t' \mid t' \in S_m, \mathcal{A}(\boldsymbol{w}_{t'}) > \delta\}\right|}{|S_m|} > \mathrm{K} \\
0, & \text{otherwise}
\end{cases}
$$

- $|\cdot|$ is the size of $S_m$ ("i.e., $t_e^m - t_s^m$") and K "can be selected manually between 0 and 100 based on prior knowledge. For example, if the test set labels are reliable, a larger K is allowable" (p. 5).
- To remove the dependency on K, "it is recommended to measure the area under the curve of $\mathrm{F1_{PA\%K}}$ obtained by increasing K from 0 to 100" (p. 5).
- K = 0 gives $\mathrm{F1_{PA}}$ and K = 100 gives F1 (Figure 6 caption, p. 7; p. 7).
- PA%K "is not proposed to replace existing TAD metrics, but rather to be used along with them" (p. 4), and "can be applied to various metrics other than the F1 score" (p. 7).

**Our reading:** the ratio is a fraction and K a percentage, so the comparison is implicitly against K/100; the paper doesn't write the division. The paper also doesn't say how the area under the curve is normalized (the reported values, 0.88 and 0.41, lie in [0, 1], consistent with K rescaled to [0, 1]).

## Experimental setup

### Datasets (Section 5.1 and Table 1, p. 5)

| Dataset | Train | Test (anomaly%) | $N$ |
|---|---|---|---|
| SWaT | 495,000 | 449,919 (12.33%) | 51 |
| WADI | 784,537 | 172,801 (5.77%) | 123 |
| SMD | 25,300 | 25,300 (4.21%) | 38 |
| MSL | 58,317 | 73,729 (10.5%) | 55 |
| SMAP | 135,183 | 427,617 (12.8%) | 25 |

$N$ is the number of input features (Table 1 caption, p. 5).

- **SWaT:** 11 days from a scaled-down water treatment testbed with 51 sensors; 41 anomalies injected with diverse attack methods in the last 4 days, only normal data in the first 7 (p. 5).
- **WADI:** a reduced city water distribution system with 123 sensors and actuators, 16 days; normal only in the first 14 days; the test set has 15 anomaly segments (p. 5).
- **SMD:** 28 server machines, 38 sensors, 10 days; normal in the first 5 days, anomalies "intermittently injected" in the last 5; results are averages over the 28 per-machine models (p. 5). The average anomaly segment length over the 28 machines is 90, "unlike other datasets ranging from hundreds to thousands" (p. 6).
- **MSL and SMAP:** real-world spacecraft data from NASA (National Aeronautics and Space Administration), from an incident surprise anomaly (ISA) report; "unlabeled anomalies are contained in the training data, which makes training difficult" (p. 5).

### Methods (Section 5.2, p. 5)

Seven methods: USAD (UnSupervised Anomaly Detection: two autoencoders with a shared encoder, autoencoder then adversarial training phase), DAGMM (Deep Autoencoding Gaussian Mixture Model), LSTM-VAE (LSTM-based variational autoencoder), OmniAnomaly (a variational autoencoder (VAE) with a stochastic representation, scoring by reconstruction likelihood), MSCRED (multi-scale convolutional recurrent encoder-decoder), THOC (temporal hierarchical one-class network) and GDN (graph deviation network) (p. 5).

Three cases from Section 3 (p. 5):

- **Case 1. Random anomaly score:** $\mathcal{A}(\boldsymbol{w}_t) \sim \mathcal{U}(0, 1)$.
- **Case 2. Input itself as an anomaly score:** assume $f_\theta(\boldsymbol{w}_t) = 0$, so $\mathcal{A}(\boldsymbol{w}_t) = \|\boldsymbol{w}_t\|_2$.
- **Case 3. Anomaly score from the randomized model:** Eq. 8, parameters "fixed after being initialized from a Gaussian distribution $\mathcal{N}(0, 0.02)$".

### Protocol (Section 5.4, p. 6; Appendix A3, pp. 10–11)

- Cases 1 and 2 need no model inference (p. 6).
- **Case 3 model** (Appendix A3.3, p. 11): single-layer LSTM encoder, single-layer LSTM decoder, hidden unit dimension 25, context dimension 25; "the model was not trained after initialization".
- **Window size** $\tau$ = 120 for Cases 2 and 3 (p. 6).
- **Seeds:** Cases 1 and 3 repeated with five seeds, average reported (p. 6).
- **Existing methods:** "the best numbers reported in the original papers and officially reproduced results (Choi et al. 2021)"; otherwise reproduced from the official code (p. 6). The F1 for MSL, SMAP and SMD were not provided in previous papers, so all are reproduced (p. 6).
- **No preprocessing:** no removal of early time steps, no downsampling (p. 6), although USAD and GDN used downsampling in their papers, "because it potentially modifies the test dataset distribution"; OmniAnomaly reported that downsampling made no significant difference (p. 10). **Our reading:** the OmniAnomaly paper itself ([su2019robust](su2019robust.md)) says nothing about downsampling or sampling rates, so this attribution can't be traced to it.
- **Hyperparameters:** searched "within the suggested range in the papers"; three window sizes "in a list incremented by 10 from 10 to 100" for all methods and datasets; dataset-dependent grids per method (p. 6; pp. 10–11):
  - USAD: context vector size [10, 50, 100];
  - DAGMM: compression-network hidden units [32, 64, 80], estimation-network hidden units [16, 32, 48];
  - LSTM-VAE: intermediate dimension fixed to 200, latent dimension [15, 30, 50];
  - OmniAnomaly: latent dimension [3, 5, 10], RNN (recurrent neural network) hidden units [300, 500, 700];
  - THOC: warmup length [500, 1000], prediction loss lambda and orthogonality loss lambda [0.01, 0.1, 1, 10, 100], dilated-RNN step sizes, hidden dimension [32, 64, 84, 128], cluster numbers per layer;
  - GDN: embedding dimension [64, 128, 256], output layers [1, 2, 4], adjacent attributes [5, 15], output-layer intermediate dimension [64, 128, 256].
- **Threshold:** "All thresholds were obtained from those that yielded the best score" (p. 6) (**Our reading:** i.e. tuned on the test set); the paper notes existing TAD methods "set the threshold after investigating the test dataset or simply use the optimal threshold that yields the best F1" (p. 7).
- **Environment** (Appendix A3.1, p. 10): Intel Xeon Gold 6242R; NVIDIA GeForce RTX 2080Ti (MSCRED, THOC, GDN) and Quadro RTX 8000 48 GB (the rest); PyTorch and TensorFlow; CUDA 11.0.

## Results

### Table 2: $\mathrm{F1_{PA}}$ and F1 (Table 2, p. 6)

† marks reproduced results. ↑ marks: (1) $\mathrm{F1_{PA}}$ higher than Case 1; (2) F1 higher than Case 2 or 3, "whichever is greater" (caption and p. 6). Bold is best, underline second best, rendered here as **bold** and _italics_.

| Method | SWaT F1<sub>PA</sub> | SWaT F1 | WADI F1<sub>PA</sub> | WADI F1 | MSL F1<sub>PA</sub> | MSL F1 | SMAP F1<sub>PA</sub> | SMAP F1 | SMD F1<sub>PA</sub> | SMD F1 |
|---|---|---|---|---|---|---|---|---|---|---|
| USAD | 0.846 ↓ | _0.791_ ↑ | 0.429 ↓ | 0.232 ↓ | _0.927_ ↓ | 0.211† ↓ | _0.818_ ↓ | 0.228† ↓ | _0.938_ ↑ | 0.426† ↓ |
| DAGMM | 0.853 ↓ | 0.550 ↓ | 0.209 ↓ | 0.121 ↓ | 0.701 ↓ | 0.199† ↓ | 0.712 ↓ | **0.333**† ↑ | 0.723 ↓ | 0.238† ↓ |
| LSTM-VAE | 0.805 ↓ | 0.775 ↓ | 0.380 ↓ | 0.227 ↓ | 0.678 ↓ | 0.212† ↓ | 0.756 ↓ | 0.235† ↑ | 0.808 ↑ | 0.435† ↓ |
| OmniAnomaly | 0.866 ↓ | 0.782 ↓ | 0.417 ↓ | 0.223 ↓ | 0.899 ↓ | 0.207† ↓ | 0.805 ↓ | 0.227† ↓ | **0.944** ↑ | 0.474† ↓ |
| MSCRED | 0.868 ↓ | 0.662† ↓ | 0.346 ↓ | 0.087† ↓ | 0.775 ↓ | 0.199† ↓ | 0.942† ↓ | 0.232† ↑ | 0.389† ↓ | 0.097† ↓ |
| THOC | 0.880 ↓ | 0.612† ↓ | 0.506 ↓ | 0.130† ↓ | 0.891 ↓ | 0.190† ↓ | 0.781† ↓ | 0.240† ↑ | 0.541† ↓ | 0.168† ↓ |
| GDN | _0.935_ ↓ | **0.81** ↑ | _0.855_ ↓ | **0.57** ↑ | 0.903 ↓ | 0.217† ↓ | 0.708† ↓ | _0.252_† ↑ | 0.716† ↓ | **0.529**† ↑ |
| Case 1 | **0.969** | 0.216 | **0.965** | 0.109 | **0.931** | 0.190 | **0.961** | 0.227 | 0.804 | 0.080 |
| Case 2 | 0.873 | 0.781 | 0.694 | _0.353_ | 0.812 | _0.239_ | 0.675 | 0.229 | 0.896 | _0.494_ |
| Case 3 | 0.869 | 0.789 | 0.695 | 0.331 | 0.427 | **0.236** | 0.699 | 0.229 | 0.893 | 0.466 |

Numbers, arrows and marks are copied as printed. Two printed oddities: in the MSL F1 column Case 3 (0.236) is bold and Case 2 (0.239) underlined, though 0.239 is larger; GDN's SWaT and WADI F1 are printed with two decimals (0.81, 0.57).

**What the paper reads from it** (pp. 6–7):

- Random scores (Case 1) have a low F1 but "appears to yield the state-of-the-art $\mathrm{F1_{PA}}$ far beyond the existing methods, except for SMD" (p. 6).
- On MSL and SMAP F1 "is quite low", attributed to both being real-world datasets with anomalies in the training data, while $\mathrm{F1_{PA}}$ "appears considerably high, creating an illusion that the anomalies are being detected well" (p. 6).
- **SMD** is the exception because its anomaly ratio is low and its segments are short (average 90): "the overestimation effect of PA depends on the test dataset distribution, and its effect becomes less conspicuous with shorter anomaly segments" (p. 6).
- "Across all datasets, the F1 for the existing methods is mostly inferior to **Case 2** and **3**, implying that the currently proposed methods may have obtained marginal or even no advancement against the baselines. Only the GDN consistently exceeded the baselines for all datasets" (pp. 6–7).

**Our reading:** by the table's own arrows, GDN's F1 is marked ↓ on MSL (0.217 against 0.239 for Case 2), so "for all datasets" holds for four of five.

**Figure 1(b)** (p. 1), WADI: existing methods "fail to exceed $\mathrm{F1_{PA}}$ of a randomly generated anomaly score (left) and show no improvement against the newly proposed baseline (right) even when PA is forbidden". **Our reading:** the bars don't all match Table 2's WADI columns: the starred "Baseline" bar is near 0.40, which matches neither Case 2 (0.353) nor Case 3 (0.331), and the order of the method bars differs from the table (e.g. USAD's bar is the lowest, while its Table 2 $\mathrm{F1_{PA}}$ is 0.429); the paper doesn't say which setting the figure uses.

### Correlation between $\mathrm{F1_{PA}}$ and F1 (Section 5.3, p. 5; Figure 4, p. 6)

On the values reported by the original papers of USAD, DAGMM, LSTM-VAE, OmniAnomaly and GDN, plus Cases 1–3 (only where both metrics were reported):

| Dataset | PCC (Pearson correlation coefficient) | KRC (Kendall rank correlation coefficient) |
|---|---|---|
| SWaT | −0.59 | 0.07 |
| WADI | 0.41 | 0.43 |

"these numbers are insufficient to assure the existence of correlation and confirm that comparing the superiority of the methods using only $\mathrm{F1_{PA}}$ may have the risk of improper evaluation of the detection performance" (p. 5).

### Window size of the input baseline (Figure 5, p. 7)

- Case 2 run with window lengths from 1 to 250 (p. 7).
- "For SWaT, WADI, and SMAP, F1 begins to increase after a short decrease as $\tau$ increases", because a longer window "is more likely to contain more point anomalies"; if $\tau$ is too large, F1 "saturates or degrades", possibly because windows that held only normal signals now contain anomalies (p. 7).
- Caption: "As $\tau$ increases, F1 mostly increases after a short decrease" (p. 7).
- **Our reading:** from the plot, F1 at $\tau = 250$ is about 0.79 (SWaT), 0.41 (WADI), 0.47 (SMD) and about 0.24 (MSL, SMAP).
- The paper's guidance: "The window size should be carefully determined by considering its effect on the baselines" (p. 7).

### PA%K on SWaT (Section 5.5 and Figure 6, p. 7)

$\mathrm{F1_{PA\%K}}$ for K from 0 to 100 in steps of 10, for Case 1 and "the fully trained encoder-decoder" on SWaT (p. 7):

| Scores | Area under the $\mathrm{F1_{PA\%K}}$–K curve |
|---|---|
| Trained encoder-decoder | 0.88 |
| Case 1 (random) | 0.41 |

- The trained model's $\mathrm{F1_{PA\%K}}$ stays "consistently high"; the random one "rapidly decreased when K increased" (p. 7).
- "this demonstrates that PA%K clearly distinguishes the former from the latter regardless of K" (p. 7).
- **Our reading:** from the plot, the trained curve goes from about 0.91 (small K) to about 0.83 (K = 90–100); the random one from about 0.97 (K = 0) to about 0.21 (K = 100). The paper doesn't describe the trained encoder-decoder's architecture or training.

## Assumptions and limitations

- **The analysis of Section 3.2 draws the score at each step** uniformly (or, in A1.2, from a Gaussian) (p. 3; p. 9). **Our reading:** Eq. 6 multiplies the per-step probabilities, so scores are treated as independent across steps; real detectors' scores are correlated in time, a case the paper doesn't analyze.
- **Thresholds are "those that yielded the best score"** for every method and case (p. 6; **Our reading:** chosen on the test set). The paper flags this as a problem in the real world and suggests threshold-free metrics, AUROC (area under the receiver operating characteristic curve) and AUPR (area under the precision-recall curve), with PA%K applicable to them too (p. 7); it doesn't report them.
- **Only F1-family metrics** are reported (Table 2, Figures 5–6).
- **PA%K is shown on one dataset** (SWaT) and one trained model (Figure 6, p. 7); K must be chosen by hand or integrated out (p. 5).
- **The root cause is labeling:** PA's motivation "originates from the incompleteness of the test dataset labeling process"; the "exterminatory solution" is a benchmark annotated at a finer grain, called often not feasible because of its cost (p. 7).
- **Existing-method numbers mix sources:** reported values for some cells, reproductions (†) for others (p. 6), with the best-score threshold for the reproductions.
- **Cases 1 and 3 average five seeds** (p. 6); no spread is reported.
- **Printed inconsistencies, kept as printed.** **Our reading:** Eq. 2 calls MSE a non-squared norm divided by $\tau$ (p. 3); $|S_m|$ is given as $t_e^m - t_s^m$ rather than $t_e^m - t_s^m + 1$ (p. 5); A1.2 integrates the Gaussian from $\delta'$ to $\infty$ for $\mathbf{Pr}(\mathcal{A} < \delta')$ (p. 9); Section 3.3 writes the initialization as $\mathcal{N}(0, \sigma^2)$, while A1.2 writes $\mathcal{N}(0, \sigma)$ with "$\sigma$ is 0.02" and Case 3 and Figure 8 write $\mathcal{N}(0, 0.02)$, so whether 0.02 is the variance or the standard deviation is left open (pp. 3, 5, 10).

## Relevance to this thesis

**Our reading:**

- **The evaluation rule for our anomaly-detection experiments.** A comparison of joint training against task arithmetic and continual strategies is only meaningful if the metric can't reward an uninformative detector. This paper is the main citation for reporting point-wise F1 (or a threshold-free metric) alongside, or instead of, $\mathrm{F1_{PA}}$, and for never ranking strategies by $\mathrm{F1_{PA}}$ alone. It is already cited in [point adjustment](../knowledge/time-series/evaluation/point-adjustment.md).
- **Baselines per period.** Cases 1–3 are cheap and need no training, so they can be computed on every period's test data. A merged or continually trained model that doesn't beat Case 2 or 3 on a period hasn't shown it detects anything there. They also give a floor against which forgetting can be read: a model drifting back to the baseline level has lost what it learned.
- **Segment length and anomaly ratio change across periods.** Eqs. 6–7 and 9–10 make $\mathrm{F1_{PA}}$ depend on $\gamma$ and segment lengths (p. 6). If data arrive in periods whose test anomaly ratio or segment lengths differ, $\mathrm{F1_{PA}}$ can move across periods for reasons unrelated to the model, which would be misread as forgetting or transfer. Point-wise or threshold-free metrics avoid that confound.
- **The window size matters for baselines too** (Figure 5, p. 7): the baseline and the models should share the window length used in the experiments.
- **Test-set thresholds** (p. 6) inflate every number in Table 2; our protocol should fix how the threshold is chosen (e.g. on validation data of the current period) and use the same rule for every strategy, or use threshold-free metrics.
- **PA%K's area under the curve** is an option if a segment-aware metric is wanted; the paper validates it only on SWaT, so it would be an addition, not the main metric.
- **Open point for the method docs:** which metric is primary (point-wise F1, PA%K area, or a threshold-free metric such as VUS (volume under the surface), see [anon2026when](anon2026when.md)), and how thresholds are chosen per period.

## Quotes worth keeping

> "we theoretically and experimentally reveal that the PA protocol has a great possibility of overestimating the detection performance; that is, even a random anomaly score can easily turn into a state-of-the-art TAD method." (p. 1, abstract)

> "PA works as follows: if at least one moment in a contiguous anomaly segment is detected as an anomaly, the entire segment is then considered to be correctly predicted as anomaly." (p. 1)

> "If random anomaly scores can yield $\mathrm{F1_{PA}}$ as high as a proficient detection model, it is difficult to conclude that a model with a higher $\mathrm{F1_{PA}}$ performs better than the others." (p. 2)

> "As shown in Eq. 4, PA increases TP and decreases FN while maintaining FP. Therefore, after the PA, the P, R and consequently F1 score can only increase." (p. 3)

> "we can always obtain the $\mathrm{F1_{PA}}$ close to 1 by changing $\delta'$, except for the case when the length of the anomaly segment is short." (p. 3)

> "If the performance of the new TAD model does not exceed this baseline, the effectiveness of the model should be reexamined." (p. 4)

> "the overestimation effect of PA depends on the test dataset distribution, and its effect becomes less conspicuous with shorter anomaly segments." (p. 6)

> "Across all datasets, the F1 for the existing methods is mostly inferior to Case 2 and 3, implying that the currently proposed methods may have obtained marginal or even no advancement against the baselines." (pp. 6–7)

> "pre-defining the TAD threshold without any access to the test dataset is often impractical in the real world." (p. 7)
