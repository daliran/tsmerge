# paparrizos2022volume — Volume Under the Surface: A New Accuracy Evaluation Measure for Time-Series Anomaly Detection

- **Status:** verified (2026-12-02): checked against the paper by an independent agent (about 210 claims, every table cell and equation exact: 2 wrong page references, 1 unsupported citation and 2 unmarked inferences, fixed)
- **Reference:** Paparrizos, Boniol, Palpanas, Tsay, Elmore, Franklin; PVLDB (Proceedings of the VLDB Endowment) 15(11): 2774–2787, 2022; DOI 10.14778/3551793.3551830 ([references.bib](references.bib))
- **Version read:** the published PVLDB PDF, 14 pages (printed page numbers 2774–2787, so PDF p. 1 = printed p. 2774): main text pp. 1–12, references pp. 12–14. No appendix
- **Read:** all 14 pages: Sections 1–6, acknowledgments, references. Figures were read for their printed numbers, labels and captions; values that exist only as bar heights or curves are given only where marked **our reading**, and are approximate
- **Code:** "The source code, data, and/or other artifacts have been made available at https://www.timeseries.org/vus" (p. 1); footnote 2 gives https://www.timeseries.org/VUS, and footnote 1 the TSB-UAD (time-series benchmark for univariate anomaly detection) suite at https://www.timeseries.org/TSB-UAD (p. 8)

## In one paragraph

The paper studies how accuracy measures for time-series anomaly detection (AD) behave on **range-based anomalies** (anomalies spanning several points), and argues that the usual measures are unreliable (pp. 1–2).

Threshold-based measures (Precision, Recall, F-score and their range-based variants Rprecision, Rrecall, RF) depend on an arbitrary threshold on the anomaly score; the threshold-independent AUC-ROC (area under the receiver operating characteristic curve) and AUC-PR (area under the precision-recall curve) remove the threshold, but treat each point independently and are sensitive to a **lag** between score and labels (pp. 4–5).

The paper proposes four measures (p. 2):

- **R-AUC-ROC and R-AUC-PR** (range-AUC): the binary labels are widened by a continuous **buffer** of length $\ell$ around each anomaly, and the TPR (true positive rate) includes an existence reward (Eqs. 13–16, p. 6);
- **VUS-ROC and VUS-PR** (volume under the surface): the range-AUC is computed for every buffer length from 0 to $\ell$, and the volume under the resulting surface is taken, so the measure needs neither a threshold nor a buffer length (Eqs. 17–18, p. 7).

On the TSB-UAD datasets (Table 2, p. 7) with 10 AD methods (p. 8), the 13 measures are compared on robustness to injected lag, noise and normal/abnormal ratio (Section 5.3), separability of accurate from inaccurate methods (Section 5.4), and consistency of method rankings within a dataset (Section 5.5).

The four proposed measures rank first to fourth overall, with **VUS-ROC first on every test** (Figure 12, p. 12); VUS-PR and R-AUC-PR, however, are not robust to the normal/abnormal ratio (p. 10). The conclusion names VUS-ROC "the measure of choice" (p. 12).

## Problem

**The question:** which accuracy measures assess time-series AD methods reliably, given that time-series anomalies are often ranges rather than single points (pp. 1–2).

**Setting** (p. 3):

- A time series $T \in \mathbb{R}^n$, $T = [T_1, T_2, \dots, T_n]$; a subsequence $T_{i,\ell} = [T_i, T_{i+1}, \dots, T_{i+\ell-1}] \in \mathbb{R}^\ell$.
- An AD method $A$ returns an **anomaly score sequence** $S_T$: $S_T \in \mathbb{R}^n$ for point-based methods; $S_T \in \mathbb{R}^{n-\ell}$ for range-based (subsequence-based) methods, with $S_{T_i} \in [0, 1]$.
- The labels are $\mathit{label} \in \{0, 1\}^n$, human-provided (p. 3).
- Univariate series only: all datasets are those of TSB-UAD (p. 8), a benchmark suite "for Univariate Time-Series Anomaly Detection" (ref. [47], p. 13).

**Motivation** (pp. 1–2):

- Precision, Recall and F-score need a threshold on the anomaly score; "the most common approach to set a threshold value is to use the average score plus three times the standard deviation of the anomaly score" (p. 1), i.e. $\mu(S_T) + \alpha \sigma(S_T)$ with $\alpha = 3$ (p. 3).
- All of Precision, Recall, F-score, AUC-ROC and AUC-PR "are ideal for point-based anomalies but cannot adequately evaluate ubiquitous range-based contextual and collective anomalies" (p. 2).
- The choice of measure changes conclusions: on the 250 series of KDD21, critical-difference diagrams (Friedman test followed by a post-hoc Wilcoxon test, $\alpha = 0.1$) of 9 methods differ between F-score and range-based F-score, both in ranking and in which differences are significant (Figure 1, p. 1; p. 2).

### Limitations of existing measures (Section 3, pp. 4–5)

Illustrated with Isolation Forest on a snippet of an ECG (electrocardiogram) series (Figure 2, p. 4):

- **Threshold:** moving the threshold from $\mu + \sigma$ to $\mu + 0.6\sigma$ strongly changes Precision, Rprecision, F and RF; AUC-ROC and AUC-PR "show a clear advantage" (p. 4).
- **Noise** (from methods or sensors): with the same threshold $\mu + \sigma$, most threshold-based measures change because the score fluctuates around the threshold; AUC-ROC and AUC-PR return "approximately the same value" (p. 4).
- **Normal/abnormal ratio:** a ratio of 0.2 versus 0.05 changes the score's standard deviation, hence the threshold, hence several threshold-based measures (pp. 4–5).
- **Point-based design** (p. 5): in AUC-based measures "each point is considered independently and the detection of each point has an equivalent contribution to AUC"; range anomalies need both **range detection** (detecting every point) and **existence detection** ("detecting a tiny segment of one subsequence outlier is still of great value").
- **Labels and scores mismatch** (p. 5):
  - there is "no consistent labeling tradition among datasets": some label the whole abnormal period, others only part of it (Figure 3(3): "anomaly", "anomaly + borders", "anomaly + right border", with real examples from IOPS, SensorScope and NAB, p. 5);
  - sliding-window methods (e.g. LOF, local outlier factor, and Isolation Forest) score a window, so an anomaly $(T_s, \dots, T_e)$ "may induce a high anomaly score for the range $[T_{s-\ell/2}, T_{e+\ell/2}]$" (p. 5); a high score only on $[T_{s-\ell/2}, T_s]$ gets a low AUC "since there is no overlap between the peak and the outlier" (p. 5).
- **Lag:** "such a lag (even though small) has a substantial impact on *all* existing evaluation measures"; in Figure 2(b) AUC-PR fluctuates between 0.75 and 0.50 for a lag of 0.25 of the labeled section length; "only the AUC-ROC measure demonstrates to be less sensitive to such lag (as well as noise and normal/abnormal ratio)" (p. 5).

### Desired properties (Section 3.3, p. 5)

The goal is "a new parameter-free and anomaly score threshold-independent evaluation measure based on the robust principles of AUC", with these properties (p. 5):

- **Robust to lag:** "a high anomaly score near the border of the anomaly should be rewarded as close as a high anomaly score in the middle of the range-based anomaly."
- **Robust to noise.**
- **Robust to the anomaly cardinality ratio:** the ratio "should not have an impact on the accuracy measures."
- **High separability** between accurate and inaccurate methods.
- **Consistent:** similar series should rank methods in a consistent manner.

### Measures compared (Table 1, p. 2)

| Accuracy measure | # of anomalies | Score threshold | Sequence-adapted | Parameter-free |
|---|---|---|---|---|
| Precision@k | ✗ | ✓ | ✗ | ✗ |
| Precision | ✓ | ✗ | ✗ | ✗ |
| Recall | ✓ | ✗ | ✗ | ✗ |
| F-Score | ✓ | ✗ | ✗ | ✗ |
| Rprecision | ✓ | ✗ | ✓ | ✗ |
| Rrecall | ✓ | ✗ | ✓ | ✗ |
| RF-Score | ✓ | ✗ | ✓ | ✗ |
| AUC-PR | ✓ | ✓ | ✗ | ✓ |
| AUC-ROC | ✓ | ✓ | ✗ | ✓ |
| *Proposed:* R-AUC-PR | ✓ | ✓ | ✓ | ✗ |
| *Proposed:* R-AUC-ROC | ✓ | ✓ | ✓ | ✗ |
| *Proposed:* VUS-PR | ✓ | ✓ | ✓ | ✓ |
| *Proposed:* VUS-ROC | ✓ | ✓ | ✓ | ✓ |

The columns are independence "to the number of annotated anomalies", "to the threshold on the anomaly score", "adaptation to continuous sequences", and "independence to setting parameters" (Table 1 caption, p. 2).

## Method

### Existing threshold-based measures (Section 2.2.1, p. 3)

Given a threshold $\mathit{Thres}$ (usually $\mu(S_T) + \alpha \sigma(S_T)$, $\alpha = 3$) (Eq. 1, p. 3):

$$
\forall i \in [1, |S_T|],\ \mathit{pred}_i =
\begin{cases}
0, & \text{if } S_{T_i} < \mathit{Thres} \\
1, & \text{if } S_{T_i} \ge \mathit{Thres}
\end{cases}
$$

With the identity vector $I = [1, 1, \dots, 1]$ (p. 3):

- $TP = \mathit{label}^\top \cdot \mathit{pred}$, $TN = (I - \mathit{label})^\top \cdot (I - \mathit{pred})$,
- $FP = (I - \mathit{label})^\top \cdot \mathit{pred}$, $FN = \mathit{label}^\top \cdot (I - \mathit{pred})$.

Then (Eqs. 2–5, p. 3):

$$
\mathit{Precision} = \frac{TP}{TP + FP}, \quad
\mathit{Recall} = \frac{TP}{TP + FN}, \quad
\mathit{fpr} = \frac{FP}{FP + TN}, \quad
F_\beta = \frac{(1 + \beta^2) \cdot \mathit{Precision} \cdot \mathit{Recall}}{\beta^2 \cdot \mathit{Precision} + \mathit{Recall}}
$$

with $\beta = 1$ ("F" or "F-score") (p. 3).

**Precision@k:** Precision on the $k$ highest values of $S_T$, "equivalent to setting the threshold such that only the $k$ highest values are retrieved" (p. 3).

**Range-based Precision and Recall** (Tatbul et al. 2018, the paper's ref. [53]; Eqs. 6–9, p. 3):

- $R = \{R_1, \dots, R_{N_r}\}$ the set of labeled anomaly ranges and $P = \{P_1, \dots, P_{N_p}\}$ the set of predicted anomaly ranges (p. 3).
- Existence reward, cardinality factor and overlap reward (Eq. 6, p. 3), as printed:

$$
ER(R_i, P) =
\begin{cases}
1, & \text{if } \sum_{j=1}^{N_p} |R_i \cap P_j| \ge 1 \\
0, & \text{otherwise}
\end{cases}
\qquad
CF(R_i, P) =
\begin{cases}
1, & \text{if } \exists P_i \in P,\ |R_i \cap P_i| \ge 1 \\
\gamma(R_i, P), & \text{otherwise}
\end{cases}
$$

$$
OR(R_i, P) = CF(R_i, P) \cdot \sum_{j=1}^{N_p} \omega(R_i, R_i \cap P_j, \delta)
$$

- $\gamma()$, $\omega()$ and $\delta()$ "capture the cardinality, size, and position of the overlap"; defaults $\gamma() = 1$, $\delta() = 1$, and $\omega()$ the overlap ratio covered by the predicted range (p. 3).
- Rprecision and Rrecall (Eqs. 7–8, p. 3):

$$
\mathit{Rprecision}(R, P) = \frac{\sum_{i=1}^{N_p} \mathit{Rprecision}_s(R, P_i)}{N_p}, \qquad
\mathit{Rprecision}_s(R, P_i) = CF(P_i, R) \cdot \sum_{j=1}^{N_r} \omega(P_i, P_i \cap R_j, \delta)
$$

$$
\mathit{Rrecall}(R, P) = \frac{\sum_{i=1}^{N_r} \mathit{Rrecall}_s(R_i, P)}{N_r}, \qquad
\mathit{Rrecall}_s(R_i, P) = \alpha \cdot ER(R_i, P) + (1 - \alpha) \cdot OR(R_i, P)
$$

  with $\alpha$ user-defined, default $\alpha = 0$ (p. 3).
- $RF_\beta$ (Eq. 9, p. 3) combines Rprecision and Rrecall as $F_\beta$ does, $\beta = 1$ ("RF-score").

### Existing threshold-independent measures (Section 2.2.2, p. 4)

With an ordered set of thresholds $Th = [Th_0, Th_1, \dots, Th_N]$, $0 = Th_0 < Th_1 < \dots < Th_N = 1$, and the trapezoidal rule (Eq. 10, p. 4):

$$
\text{AUC-ROC} = \frac{1}{2} \sum_{k=1}^{N} \Delta^k_{TPR} \cdot \Delta^k_{FPR},
\qquad
\begin{cases}
\Delta^k_{FPR} = FPR(Th_k) - FPR(Th_{k-1}) \\
\Delta^k_{TPR} = TPR(Th_{k-1}) + TPR(Th_k)
\end{cases}
$$

AUC-PR (Eq. 11, p. 4):

$$
\text{AUC-PR} = \frac{1}{2} \sum_{k=1}^{N} \Delta^k_{Precision} \cdot \Delta^k_{Recall},
\qquad
\begin{cases}
\Delta^k_{Recall} = \mathit{Recall}(Th_k) - \mathit{Recall}(Th_{k-1}) \\
\Delta^k_{Precision} = \mathit{Precision}(Th_{k-1}) + \mathit{Precision}(Th_k)
\end{cases}
$$

"A simpler alternative" is the average precision (Eq. 12, p. 4), and "In this paper, we use the above equation to approximate AUC-PR" (p. 4):

$$
\text{AUC-PR} = \sum_{k=1}^{N} \mathit{Precision}(Th_k) \cdot \Delta^k_{Recall}
$$

### Range-AUC: the buffered label (Section 4.1, p. 6)

**Idea:** add "a buffer region at the boundary of outliers", a transition region between normal and abnormal that accommodates "the false tolerance of labeling in the ground truth", and "will give some credit to the high anomaly score in the vicinity of the outlier boundary" (p. 6).

**Default buffer width:** "By default, the width of the buffer region at each side is half of the period $w$ of the time series"; it can also be set to the average anomaly length or by the user (p. 6). Section 4.2 restates it as "half of a subsequence length $\ell$", set by an expert or from the period, computed "using either techniques based on cross-correlation or the Fourier transform" (p. 7).

**Continuous label** (Eq. 13, p. 6), for a buffer length $\ell$ and $s, e \in [0, |\mathit{label}|]$ the beginning and end of a labeled anomaly (a run of 1s), as printed:

$$
\forall i \in [0, |\mathit{label}|],\quad
\mathit{label}_{\ell,i} =
\begin{cases}
\left(1 - \frac{|s - i|}{\ell}\right)^{\frac{1}{2}} & \text{if } s - \frac{\ell}{2} \le i < s \\
1 & \text{if } s \le i < e \\
\left(1 - \frac{|e - i|}{\ell}\right)^{\frac{1}{2}} & \text{if } e \le i < e + \frac{\ell}{2} \\
0 & \text{if } i < s \text{ and } e < i
\end{cases}
$$

- The text introducing Eq. 13 calls the label $\mathit{label}_r$; the equation writes $\mathit{label}_\ell$ (p. 6).
- At the outer edge of the buffer ($|s - i| = \ell/2$) the label is $1/\sqrt{2}$, as marked in Figure 4(c) (p. 6).
- The last case is printed "$i < s$ and $e < i$" (p. 6). **Our reading:** it means the positions outside the anomaly and its buffer.
- Overlapping buffers of two anomalies: "the label will be the superposition of these two orange curves with one as the maximum value" (p. 6).

**Confusion counts with the continuous label** (Eq. 14, p. 6):

$$
TP_\ell = \mathit{label}_\ell^\top \cdot \mathit{pred},\quad
FP_\ell = (I - \mathit{label}_\ell)^\top \cdot \mathit{pred},\quad
TN_\ell = (I - \mathit{label}_\ell)^\top \cdot (I - \mathit{pred}),\quad
FN_\ell = \mathit{label}_\ell^\top \cdot (I - \mathit{pred})
$$

**Positives and negatives** (Eq. 15, p. 6): rather than the naive $P_{\ell_0} = TP_\ell + FN_\ell = \mathit{label}_\ell^\top \cdot I$, the paper uses the average of the original and buffered labels:

$$
P_\ell = (\mathit{label} + \mathit{label}_\ell)^\top \cdot \frac{I}{2}, \qquad N_\ell = |\mathit{label}_\ell| - P_\ell
$$

The reason: for an anomaly lasting several periods the two are similar, but for a half-period anomaly "the size of the buffer region is nearly two times the original abnormal region", which changes the ground truth too much (p. 6).

**Range-based rates** (Eq. 16, p. 6), with $R$ and $P$ the labeled and predicted ranges of Section 2.2:

$$
TPR_\ell = \mathit{Recall}_\ell = \frac{TP_\ell}{P_\ell} \cdot \sum_{R_i \in R} \frac{\mathit{ExistenceR}(R_i, P)}{|R|},
\qquad
FPR_\ell = \frac{FP_\ell}{N_\ell},
\qquad
\mathit{Precision}_\ell = \frac{TP_\ell}{TP_\ell + FP_\ell}
$$

- The recall includes the **existence reward** of Tatbul et al.: "the ratio of the number of detected subsequence outliers to the total number of subsequence outliers"; consistent with them, precision does not include it (p. 6).
- **R-AUC-ROC and R-AUC-PR** are then Eq. 10 and Eq. 11 computed with these rates (p. 6).

**Range-ROC versus range-PR** (p. 7):

- For point-based measures ROC and PR have a one-to-one mapping and dominance carries over from ROC to PR; the existence factor in range-TPR breaks both, "true only if both of the methods have the same existence ratio" (p. 7).
- "a maximized AUC does not necessarily correspond to a maximized AP. This holds for the range definition" (p. 7).

### VUS: volume under the surface (Section 4.2, p. 7)

**Why:** "the parameter $\ell$, if not well set, can strongly influence range-AUC measures"; different groups may compute a slightly different period, and some series have several periods (p. 7).

**Definition:** compute the ROC and PR curves "for different buffer lengths from 0 to the $\ell$", which turns each curve into a surface in three dimensions; the measure is the volume under that surface (Figure 4(d), p. 6; p. 7).

With $Th$ as above and $\mathcal{L} = [\ell_0, \ell_1, \dots, \ell_L]$, $0 = \ell_0 < \ell_1 < \dots < \ell_L = \ell$ (Eq. 17, p. 7):

$$
\text{VUS-ROC} = \frac{1}{4} \sum_{w=1}^{L} \sum_{k=1}^{N} \Delta^{(k,w)} \cdot \Delta^w
$$

$$
\begin{cases}
\Delta^{(k,w)} = \Delta^k_{TPR_{\ell_w}} \cdot \Delta^k_{FPR_{\ell_w}} + \Delta^k_{TPR_{\ell_{w-1}}} \cdot \Delta^k_{FPR_{\ell_{w-1}}} \\
\Delta^k_{FPR_{\ell_w}} = FPR_{\ell_w}(Th_k) - FPR_{\ell_w}(Th_{k-1}) \\
\Delta^k_{TPR_{\ell_w}} = TPR_{\ell_w}(Th_{k-1}) + TPR_{\ell_w}(Th_k) \\
\Delta^w = |\ell_w - \ell_{w-1}|
\end{cases}
$$

VUS-PR (Eq. 18, p. 7):

$$
\text{VUS-PR} = \frac{1}{4} \sum_{w=1}^{L} \sum_{k=1}^{N} \Delta^{(k,w)} \cdot \Delta^w
$$

$$
\begin{cases}
\Delta^{(k,w)} = \Delta^k_{Pr_{\ell_w}} \cdot \Delta^k_{Re_{\ell_w}} + \Delta^k_{Pr_{\ell_{w-1}}} \cdot \Delta^k_{Re_{\ell_{w-1}}} \\
\Delta^k_{Re_{\ell_w}} = \mathit{Recall}_{\ell_w}(Th_k) - \mathit{Recall}_{\ell_w}(Th_{k-1}) \\
\Delta^k_{Pr_{\ell_w}} = \mathit{Precision}_{\ell_w}(Th_{k-1}) + \mathit{Precision}_{\ell_w}(Th_k) \\
\Delta^w = |\ell_w - \ell_{w-1}|
\end{cases}
$$

- VUS-ROC and VUS-PR "are independent to both the threshold and buffer length" (p. 7).
- **Our reading:** as printed, the double sum is a trapezoidal integral of the range-AUC over $\ell' \in [0, \ell]$, so its value lies in $[0, \ell]$ rather than $[0, 1]$; the paper doesn't mention a division by $\ell$, yet its plotted VUS values lie in $[0, 1]$ (e.g. Figures 5 and 9, pp. 9, 11). How the implementation normalizes isn't stated in the paper.
- **Cost:** VUS needs $O(N \cdot L)$ against $O(N)$ for range-AUC: if the right buffer length is known, range-AUC is preferable; "if there exists an uncertainty on $\ell$", VUS is more flexible and robust (p. 7).
- **More parameters:** other parameters (e.g. the normal model length $\ell_{N_M}$ of NormA) can be added; "for $P$ parameters, the value is the volume under a $|P| - 1$ hyper-surface" (p. 7).
- **Weights (future work):** the formulation "enables easy integration of weights (summing to 1)" for the importance of anomalies; the paper's example is a downstream forecasting task, where an anomaly near the forecasted period matters more than one at the beginning of the series (p. 7).
- The paper also suggests VUS for binary classification in general, to evaluate methods "while considering different parameter choices (e.g., learning rates, batch sizes, and other critical varying parameters)" (p. 2; p. 7).
- The number of thresholds $N$, the number of buffer steps $L$ and the maximum $\ell$ used in the experiments are not given in the paper. Figure 5's surfaces have an $\ell$ axis up to about 400 (MBA(805)) and 300 (MBA(806)) (p. 9; **our reading** of the plot axes).

### Evaluation framework (Sections 5.3–5.5, pp. 9–12)

**Robustness** (pp. 9–10):

1. Compute each method's anomaly score on a series.
2. Inject a lag $l$, a noise $n$, or change the normal/abnormal ratio $r$: for 10 values of $l \in [-0.25\ell, 0.25\ell]$, $n \in [-0.05(\max(S_T) - \min(S_T)), 0.05(\max(S_T) - \min(S_T))]$ and $r \in [0.01, 0.2]$, compute the 13 measures.
3. Take the standard deviation of the ten values for each measure.
4. Average over the AD methods on a series (Figure 6, p. 10), then over the series of each dataset (Figure 7(f–h), p. 10), then over datasets (Figure 7(a.1–a.3), p. 10).
5. Wilcoxon test and critical-difference diagram over the average standard deviation of every series (Figure 8, p. 11; signed-rank Wilcoxon, $\alpha = 0.1$).

- "The methods with the smallest standard deviation can be considered more robust" (p. 10).
- How the ratio $r$ is changed, and the distribution of the noise, aren't described in the paper.

**Separability** (Section 5.4, p. 10):

- "We thus manually select accurate and inaccurate anomaly detection methods" (p. 10), e.g. on MBA(805) NormA and AE accurate, MatrixProfile and LOF inaccurate (Figure 9, p. 11).
- 12 pairs of accurate/inaccurate methods "among the eight previously mentioned anomaly scores"; each score is modified 50 times with injected lag and noise, and the measures computed (p. 10).
- The separation of the two distributions is measured with a Z-test, averaged over the pairs, on MBA(805), MBA(820) and SED: 36 pairs in total (p. 10; Figure 10, p. 11).

**Consistency** (Section 5.5, pp. 11–12):

- Assumption: the series of one dataset are similar, so "a good accuracy measure results in a consistent rank for the method $A$ across the dataset $D$" (p. 11).
- The anomaly scores of the nine methods are computed ten times and the accuracy averaged (p. 11).
- Consistency is the **Shannon entropy** of a method's ranks across the series of a dataset: low entropy means consistent ranks (pp. 11–12).

## Experimental setup

**Software** (p. 8): Python 3.8, sklearn 0.23.0, tensorflow 2.3.0, pandas 1.2.5, networkx 2.6.3, and implementations from the TSB-UAD suite.

**Datasets** (p. 8; Table 2, p. 7): the public datasets of the TSB-UAD benchmark, "10 datasets proposed in the past decades in the literature containing 900 time series with labeled anomalies"; every point is labeled normal or abnormal (p. 8).

| Dataset | Size | Average length | Average # anomalies | Average # abnormal points | Average abnormal density % |
|---|---|---|---|---|---|
| Dodgers | 1 | 50400.0 | 133.0 | 5612.0 | 11.14 |
| SED | 1 | 100000.0 | 75.0 | 3750.0 | 3.7 |
| ECG | 52 | 230351.9 | 195.6 | 15634.0 | 6.8 |
| IOPS | 58 | 102119.2 | 46.5 | 2312.3 | 2.1 |
| KDD21 | 250 | 77415.06 | 1 | 196.5 | 0.56 |
| MGAB | 10 | 100000.0 | 10.0 | 200.0 | 0.20 |
| NAB | 58 | 6301.7 | 2.0 | 575.5 | 8.8 |
| NASA-MSL | 27 | 2730.7 | 1.33 | 286.3 | 11.97 |
| NASA-SMAP | 54 | 8066.0 | 1.26 | 1032.4 | 12.39 |
| SensorScope | 23 | 27038.4 | 11.2 | 6110.4 | 22.5 |
| YAHOO | 367 | 1561.2 | 5.9 | 10.7 | 0.70 |

Table 2, p. 7 ("Summary characteristics of the public datasets of TSB-UAD").

- Table 2 lists 11 datasets whose sizes sum to 901, while the text says 10 datasets and 900 series (p. 8); Dodgers is the one not described in the text's dataset list (p. 8).
- Descriptions (p. 8):
  - **SED:** NASA Rotary Dynamics Laboratory, disk revolutions over several runs (3K rpm);
  - **ECG:** electrocardiograms, anomalies are ventricular premature contractions; "Long series MBA(14046) is split to 47 series";
  - **IOPS:** performance indicators of web services and machine health;
  - **KDD21:** a composite dataset from the SIGKDD 2021 competition, 250 series;
  - **MGAB:** Mackey-Glass series with non-trivial anomalies, chaotic behavior "difficult for the human eye to distinguish";
  - **NAB:** real and artificial series (AWS server metrics, ad click rates, traffic, Twitter mentions);
  - **NASA-SMAP and NASA-MSL:** spacecraft telemetry from the Soil Moisture Active Passive satellite and the Curiosity rover;
  - **SensorScope:** environmental data (temperature, humidity, solar radiation) from a tiered sensor system;
  - **Yahoo:** real and synthetic series based on Yahoo production traffic.

**AD methods** (p. 8): Isolation Forest (IForest), LOF, Matrix Profile (MP), NormA (clustering-based normal patterns), PCA (principal component analysis), Autoencoder (AE), LSTM-AD (long short-term memory network predicting the next value), POLY (polynomial approximation), CNN (convolutional neural network) and OCSVM (one-class support vector machine): 10 methods.

- The paper's counts vary by section: "10 AD methods" (p. 2), "eight previously mentioned anomaly scores" for separability (p. 10), "nine different methods" for consistency (p. 11); Figures 1 and 11 show nine methods, without PCA (pp. 1, 12).
- Hyperparameters of the methods aren't given in the paper.

**Measures:** 13 in total: 9 existing (Precision@k, Precision, Recall, F, Rprecision, Rrecall, RF, AUC-PR, AUC-ROC) and the 4 proposed (p. 2).

## Results

### Qualitative examples (Section 5.2, p. 8; Figure 5, p. 9)

| Example | Methods | Visual judgment | Measure | Values |
|---|---|---|---|---|
| MBA(805) (`MBA_ECG805_data.out`), noise and lag | OCSVM vs AE | AE better (fewer false positives, captures all abnormal subsequences) | AUC-PR | OCSVM 0.73, AE 0.57 |
| | | | R-AUC-PR | OCSVM 0.83, AE 0.89 |
| MBA(806) (`MBA_ECG806_data.out`), lag | OCSVM vs LOF | LOF better | Precision, Recall, F, Precision@k, AUC-PR | judge OCSVM better |
| | | | Rprecision, Rrecall, RF | rank correctly, but very close |
| | | | AUC-ROC and the proposed measures | give LOF a higher score |

Source: p. 8 for the values and judgments. On MBA(805), besides the proposed measures, "Precision@k and Precision" capture the quality order (p. 8).

The text on p. 8 writes "OCSM" for OCSVM and, in the second example, "judging OCSM better than AE" where the compared method is LOF (p. 8).

### Robustness (Section 5.3, p. 10; Figures 6–8, pp. 10–11)

- Threshold-independent measures (AUC-ROC, AUC-PR) "are indeed robust to noise (see Figure 7(a.2)), but not to lag" (p. 10).
- VUS-ROC, VUS-PR, R-AUC-ROC and R-AUC-PR "are significantly more robust to lag" (Figure 8(a.1)) and "to noise" (Figure 8(a.2)) (p. 10).
- **Ratio:** "among our proposed measures, only VUS-ROC and R-AUC-ROC are robust to the normal/abnormal ratio and not VUS-PR and R-AUC-PR", because precision-based measures vary when the ratio of positive to negative labels changes; Precision and Rprecision also have high standard deviation (Figure 7(a.3), p. 10).
- "Overall, we observe that VUS-ROC is significantly more robust to lag, noise, and normal/abnormal ratio than other measures" (p. 10).

Critical-difference diagrams, average rank of the standard deviation (1 = most robust), best side as printed (Figure 8, p. 11; **our reading** of the order on the axis):

| Test | Best four, in order | Worst |
|---|---|---|
| Lag (a.1) | VUS-ROC, R-AUC-ROC, VUS-PR, R-AUC-PR | Rrecall |
| Noise (a.2) | VUS-ROC, VUS-PR, R-AUC-ROC, R-AUC-PR | Rprecision |
| Ratio (a.3) | VUS-ROC, AUC-ROC, R-AUC-ROC, F | Recall (R-AUC-PR and VUS-PR in the lower half, ranks about 9 and 8) |

### Separability (Section 5.4, pp. 10–11; Figure 10, p. 11)

- The proposed measures "are significantly more separable than other current accuracy measures (up to two times for than AUC-ROC, the best measures of all current ones)" (p. 11), and more separable on all three datasets (p. 11).
- Figure 10(b), average Z-test over 36 pairs, bar heights (**our reading** of the plot, approximate; not printed as numbers):

| Measure | Precision@k | Precision | Recall | F | Rprecision | Rrecall | RF | AUC-PR | AUC-ROC | R-AUC-PR | R-AUC-ROC | VUS-PR | VUS-ROC |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Z-test (approx.) | 4 | 3.8 | 4 | 3.3 | 3.2 | 1.1 | 2.7 | 3.8 | 7.5 | 11 | 11.8 | 10.7 | 13 |

### Consistency (Section 5.5, pp. 11–12; Figure 11, p. 12)

- Rankings are "more separated using Range-AUC and VUS measures" (p. 11).
- On YAHOO, LOF and MatrixProfile have a rank "between 4 and 5" with threshold- and AUC-based measures, and "between 2.5 and 3" with range-based and VUS-based ones; the paper attributes this to lag in their scores (pp. 11–12).
- Entropy drops "when using AUC-, Range-AUC-, and VUS-based measures", with "the lowest entropy for VUS-based measures" and a significant drop from threshold-based to AUC-based (p. 12).
- Figure 11(c), average entropy per category, "lower is better" (**our reading** of the bars, approximate): threshold-based about 1.84, AUC about 1.65, range and VUS about 1.56 (p. 12).

### Summary ranking (Figure 12, p. 12)

Ranks of the 13 measures per test, and overall (average rank over all tests), as printed:

| Rank | Lag | Noise | N/A ratio | Separability (Z-test) | Consistency (entropy) | Overall |
|---|---|---|---|---|---|---|
| 1 | VUS-ROC | VUS-ROC | VUS-ROC | VUS-ROC | VUS-ROC | VUS-ROC |
| 2 | R-AUC-ROC | VUS-PR | AUC-ROC | R-AUC-ROC | R-AUC-ROC | R-AUC-ROC |
| 3 | VUS-PR | R-AUC-ROC | R-AUC-ROC | R-AUC-PR | R-AUC-PR | VUS-PR |
| 4 | R-AUC-PR | R-AUC-PR | F | VUS-PR | VUS-PR | R-AUC-PR |
| 5 | F | AUC-PR | RF | AUC-ROC | AUC-PR | AUC-ROC |
| 6 | RF | AUC-ROC | AUC-PR | Recall | AUC-ROC | AUC-PR |
| 7 | Precision | F | VUS-PR | Precision@k | F | F |
| 8 | Rprecision | Precision@k | Precision | AUC-PR | RF | RF |
| 9 | AUC-PR | Recall | Rrecall | Precision | Rrecall | Precision@k |
| 10 | Precision@k | RF | Rprecision | F | Precision@k | Precision |
| 11 | Recall | Precision | R-AUC-PR | Rprecision | Recall | Recall |
| 12 | AUC-ROC | Rrecall | Precision@k | RF | Precision | Rprecision |
| 13 | Rrecall | Rprecision | Recall | Rrecall | Rprecision | Rrecall |

"N/A ratio" is the normal/abnormal ratio (Figure 12, p. 12).

- "VUS-ROC is always the best, and VUS-PR and Range-AUC-based measures are in average second, third and fourth. We thus conclude that VUS-ROC is the overall winner of our experimental analysis" (p. 12).
- **Our reading:** the Lag column of Figure 12 doesn't match Figure 8(a.1) everywhere (e.g. AUC-ROC is 12th in Figure 12 but its line falls around rank 9 in Figure 8(a.1)); the paper doesn't explain how the Figure 12 ranks were derived.

## Assumptions and limitations

What the paper assumes:

- **Range anomalies deserve partial credit:** a high score near the border, or on a tiny part of the anomaly, should be rewarded (p. 5). **Our reading:** this is a design choice, not tested against a ground truth of "what is a good detector".
- **A period exists:** the default buffer is tied to the series' period (p. 6, p. 7); for series without a clear period the paper offers the average anomaly length or a user value (p. 6).
- **Robustness means stability under perturbation:** a good measure should barely change under lag, noise or ratio changes (p. 9); separability uses accurate/inaccurate pairs "manually" selected by visual inspection (p. 10; Figure 9, p. 11).
- **Consistency assumes similar series within a dataset,** so a method's rank should not vary much there (p. 11).

What it doesn't show (**our reading** of what the paper reports):

- Only univariate series (TSB-UAD) and 10 classical AD methods; no multivariate data and no deep forecasting models beyond LSTM-AD and CNN (p. 8).
- The perturbations are synthetic (lag, noise and ratio injected into the scores, p. 9); the separability study covers 3 series or datasets (MBA(805), MBA(820), SED; p. 10).
- The values of $N$, $L$ and the maximum $\ell$ used, the normalization of VUS to $[0, 1]$, the noise distribution and how the ratio is changed are not given in the paper (see Method).
- No statistical uncertainty is reported for the Z-tests or entropies (Figures 10–11, pp. 11–12).

What it says about its own limits:

- **VUS-PR and R-AUC-PR are not robust to the normal/abnormal ratio** (p. 10).
- VUS costs $O(N \cdot L)$; with a known buffer length, range-AUC is preferable (p. 7).
- Learning the parameters and thresholds instead "works only under supervised settings and may impact the generalizability to new datasets" (p. 6).
- Weighted variants (e.g. by anomaly position for forecasting) are left to future work (p. 7).

Inconsistencies in the printed text (noted, not resolved): $\mathit{label}_r$ versus $\mathit{label}_\ell$ and "$i < s$ and $e < i$" in Eq. 13 (p. 6); "Note that $TPR_r = Recall_r$" after defining $TPR_\ell$ (p. 6); 10 datasets/900 series in the text versus 11 rows/901 series in Table 2 (pp. 7–8); the number of methods (8, 9 or 10, pp. 2, 10, 11); "OCSM" for OCSVM (p. 8); "see Figure 5.2" for Section 5.2 (p. 11).

## Relevance to this thesis

**Our reading:**

- **Which metric for anomaly detection.** The thesis compares joint training with task arithmetic and other continual strategies, so the AD metric must not favor one strategy through an arbitrary threshold. This paper is the origin of VUS-ROC and VUS-PR, threshold-free and buffer-free; VUS-PR is the metric of the TSB-AD benchmark used in [anon2026when](anon2026when.md). A threshold-free score removes one source of variation across strategies and periods.
- **VUS-ROC versus VUS-PR.** The paper's own winner is VUS-ROC (Figure 12, p. 12), and it shows that VUS-PR is **not robust to the normal/abnormal ratio** (p. 10). With data arriving in periods, the anomaly ratio may differ from period to period, so VUS-PR values may move with the ratio rather than with the model. Worth reporting both, or at least checking how anomaly density varies across our periods before reading per-period VUS-PR changes as forgetting or transfer.
- **Implementation details to fix before using it.** The printed formulas leave open the normalization of VUS to $[0, 1]$, the threshold grid $N$, the buffer grid $L$ and the maximum buffer $\ell$ (Method, p. 7). Using the authors' released code (p. 1) or the benchmark library's implementation, with these values recorded, keeps our numbers comparable with published ones.
- **Buffer and period.** The default buffer is half the series' period (p. 6); if periods are estimated per dataset, the estimate should be fixed once, the same for every strategy and every data period, so that the metric doesn't change with the training stage.
- **Forecasting link.** The paper's proposed weighting of anomalies by position for forecasting (p. 7) is future work there, not a measure we can cite as validated.
- **Ranking consistency** (Shannon entropy of ranks across the series of a dataset, p. 11) is a possible check of whether the method ordering we report is stable across series, independent of the metric choice.

## Quotes worth keeping

> "Our results indicate that measures producing quality values independently of a threshold (i.e., AUC-ROC and AUC-PR) are more suitable for time-series AD." (p. 1)

> "Unfortunately, all previous measures, Precision, Recall, F-Score, AUC-ROC, and AUC-PR, are ideal for point-based anomalies but cannot adequately evaluate ubiquitous range-based contextual and collective anomalies" (p. 2)

> "As illustrated in Figure 2(b), such a lag (even though small) has a substantial impact on *all* existing evaluation measures." (p. 5)

> "the VUS-ROC and VUS-PR are independent to both the threshold and buffer length." (p. 7)

> "among our proposed measures, only VUS-ROC and R-AUC-ROC are robust to the normal/abnormal ratio and not VUS-PR and R-AUC-PR. This can be explained by the fact that Precision-based measure varies significantly when the ratio of positive versus negative labels changes." (p. 10)

> "Overall, we show that the proposed VUS-based measures are more robust, and better separate accurate methods from inaccurate ones, with VUS-ROC being the measure of choice." (p. 12)
