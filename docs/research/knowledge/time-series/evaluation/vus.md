# VUS

**In one sentence:** VUS (volume under the surface) scores an anomaly detector like [AUROC](../../evaluation/auroc.md) or [AUPRC](../../evaluation/auprc.md), over every threshold, but with a tolerance band around each anomalous stretch, and averages the result over many band widths, so that a score peaking a little before or after a stretch still earns credit.

- **Builds on:**
  - [AUROC (area under the receiver operating characteristic curve)](../../evaluation/auroc.md)
  - [AUPRC (area under the precision-recall curve)](../../evaluation/auprc.md)
  - [Anomaly detection in time series](../tasks/anomaly-detection.md)
  - [Point adjustment](point-adjustment.md)
- **Used by:** the [method](../../../method/README.md).

## Words used here

- **Stretch:** a run of consecutive anomalous steps in the labels ([point adjustment](point-adjustment.md#words-used-here)).
- **Lag:** a detector's score peaking a few steps before or after the labeled stretch.
- **Buffer:** a band of steps added on both sides of each stretch, where a flag earns partial credit.
- **Buffer length** $\ell$: the total width of the buffer, $\ell/2$ steps on each side.
- **Range-AUC:** AUROC or AUPRC (an AUC, area under the curve) computed with one buffer length. **VUS** combines the range-AUCs of all buffer lengths up to a maximum.

Two variants exist: **VUS-ROC**, built on the ROC (receiver operating characteristic) curve, and **VUS-PR**, built on the precision-recall curve ([paparrizos2022volume](../../../literature/paparrizos2022volume.md), p. 7).

## The idea

Threshold-free measures such as AUROC and AUPRC avoid choosing a threshold ([AUROC](../../evaluation/auroc.md#the-idea)). But they judge every step on its own. In a time series, that is too strict in two ways ([paparrizos2022volume](../../../literature/paparrizos2022volume.md), p. 5):

- **Labels have fuzzy edges.** Where an anomaly starts and ends is a judgment call, and datasets label it differently: some mark the whole abnormal period, others only part of it.
- **Detectors smear in time.** Many detectors score a sliding window, so an abnormal stretch raises the score up to half a window before and after it.

So a detector whose score peaks just before a stretch can get a low AUPRC, though a person looking at the plot would say it found the anomaly. In one of the paper's examples, AUPRC moved between 0.75 and 0.50 for a lag of a quarter of the stretch's length ([paparrizos2022volume](../../../literature/paparrizos2022volume.md), p. 5).

VUS keeps what works in AUROC and AUPRC (no threshold) and adds a tolerance: **a buffer around each stretch, where flags count partly as hits**. The authors set five goals: robust to lag, to noise in the score, and to how many steps are anomalous; separating accurate detectors from inaccurate ones; and ranking detectors consistently on similar series ([paparrizos2022volume](../../../literature/paparrizos2022volume.md), p. 5).

## From labels to buffered labels

Why it matters: the buffer is where the tolerance comes from.

For one buffer length $\ell$, each step's label becomes a number between 0 and 1 ([paparrizos2022volume](../../../literature/paparrizos2022volume.md), Eq. 13, p. 6):

- **inside a stretch:** 1, as before;
- **in the buffer**, at distance $d$ from the stretch ($d = 1, \dots, \ell/2$): $\sqrt{1 - d/\ell}$, a value that fades with the distance;
- **elsewhere:** 0.

Precision and recall are then counted with these weights. A flag inside a stretch counts as a full hit; a flag in the buffer counts partly as a hit and partly as a false alarm ([paparrizos2022volume](../../../literature/paparrizos2022volume.md), Eq. 14, p. 6). Two more adjustments ([paparrizos2022volume](../../../literature/paparrizos2022volume.md), Eqs. 15–16, p. 6):

- **the number of positives** is the average of the plain and the buffered labels, so that a buffer much wider than a short stretch doesn't change the task too much;
- **recall is multiplied by the share of stretches found**, those with at least one flag: a detector that hits one stretch many times and misses another doesn't get full recall.

### A worked example

Twenty steps, one stretch on steps 8 to 11, buffer length 4: two buffer steps on each side.

![Left: the label of a stretch on steps 8 to 11 is 1; with a buffer of length 4, steps 7 and 12 get 0.87 and steps 6 and 13 get 0.71. Right: a series with two stretches, their buffers of length 40, and two detectors: A peaks on the stretches, B peaks 12 steps early](assets/vus-buffer.png)

The buffer values: at distance 1, $\sqrt{1 - 1/4} = 0.87$; at distance 2, $\sqrt{1 - 2/4} = 0.71$ (left of the figure).

The number of positives is the average of the plain labels (4) and the buffered ones ($4 + 2 \times (0.87 + 0.71) = 7.15$): $P = 5.57$.

Two detectors, at one threshold:

| | Flags | Point-wise precision | Point-wise recall | Buffered hits | Buffered precision | Buffered recall |
|---|---|---|---|---|---|---|
| **On time** | steps 8–11 | 4/4 = 1.00 | 4/4 = 1.00 | 4 | 4/4 = 1.00 | 4/5.57 = 0.72 |
| **Two steps early** | steps 6–9 | 2/4 = 0.50 | 2/4 = 0.50 | 0.71 + 0.87 + 1 + 1 = 3.57 | 3.57/4 = 0.89 | 3.57/5.57 = 0.64 |

- **Point-wise**, the early detector is half wrong: two of its four flags are false alarms.
- **With the buffer**, its two early flags are close to the stretch, so they count mostly as hits: precision 0.89 instead of 0.50.
- **The on-time detector's recall drops to 0.72,** because the positives now include half of the buffer. In this example, a detector that flags exactly the stretch and nothing around it is no longer perfect at this threshold.

## From one buffer to a volume

Why it matters: the buffer length is a choice, and a different choice gives a different score. VUS removes that choice by using them all.

1. **For one buffer length:** sweep the threshold over every score, as for the ordinary curves, and compute the buffered recall, precision and false positive rate at each threshold. The areas under the resulting ROC and precision-recall curves are the **range-AUC-ROC** and **range-AUC-PR** ([paparrizos2022volume](../../../literature/paparrizos2022volume.md), p. 6).
2. **For every buffer length** from 0 up to a maximum $\ell$: repeat. The curves stack into a **surface**, with the buffer length as the third axis ([paparrizos2022volume](../../../literature/paparrizos2022volume.md), p. 7; Figure 4(d), p. 6).
3. **VUS** is the volume under that surface: VUS-ROC for the ROC surface, VUS-PR for the precision-recall one ([paparrizos2022volume](../../../literature/paparrizos2022volume.md), Eqs. 17–18, p. 7). In the authors' code, it is computed as the **average of the range-AUCs over the buffer lengths** $0, 1, \dots, \ell$ ([VUS code][vus-code], `RangeAUC_volume_opt`).

At buffer length 0 there is no buffer, and range-AUC-PR is close to the ordinary AUPRC (only the share-of-stretches factor differs).

![Left: range-AUC-PR against buffer length from 0 to 40. Detector A (on time) stays between 0.91 and 0.99, VUS-PR 0.95, plain AUPRC 0.96. Detector B (12 steps early) climbs from 0.46 at buffer 0 to about 0.83 at buffer 40, VUS-PR 0.73. Right: range-AUC-ROC, A about 0.99, B from 0.84 to 0.96, VUS-ROC 0.99 and 0.93](assets/vus-by-buffer.png)

The figure scores the two detectors of the right panel above: A peaks on the two stretches, B has the same shape 12 steps early, with the same noise.

- **Plain AUPRC** punishes the lag hard: 0.96 for A, 0.46 for B.
- **As the buffer widens,** B's early peak falls inside it and B's score climbs; at a buffer of 40, it is 0.83.
- **VUS-PR**, the average over buffer lengths 0 to 40: 0.95 for A and 0.73 for B. The gap shrinks from 0.50 to 0.23, and A still ranks first.
- **A loses a little as the buffer widens** (from 0.99 to 0.91 in the figure): its score is high on the stretch but not in the buffer, so, as in the worked example, the larger count of positives lowers its recall.
- **The ROC versions are higher and closer together** (right): with few anomalous steps, AUROC reacts less to false alarms than AUPRC ([AUPRC](../../evaluation/auprc.md#why-it-matters-when-positives-are-rare)).

## Why VUS was proposed

The authors tested 13 measures with 10 detectors on 900 labeled series, for robustness to lag, noise and the share of anomalous steps, for how well they separate accurate from inaccurate detectors, and for consistent rankings ([paparrizos2022volume](../../../literature/paparrizos2022volume.md), pp. 2, 8):

- **Threshold-based measures** (precision, recall, F1 and their range-based versions) came last in the overall ranking: they depend on the threshold, and noise makes the score cross it back and forth (p. 4; Figure 12, p. 12).
- **AUROC and AUPRC** fixed the threshold problem and were robust to noise, but not to lag (p. 10); the conclusion puts it more broadly, saying "they cannot handle lag and noise" (p. 12).
- **VUS-ROC came first overall,** then range-AUC-ROC, VUS-PR and range-AUC-PR; plain AUROC and AUPRC were fifth and sixth (Figure 12, p. 12).

Other work uses VUS-PR as its main measure; [anon2026when](../../../literature/anon2026when.md) scores time-series foundation models with it, following an earlier benchmark (p. 5).

## What it still misses

- **It is still rank-based.** Like AUPRC, VUS-PR "only cares about the relative ranking of the scores rather than their actual values"; in one case, score bumps of about $10^{-5}$ just after a spike raised a model's VUS-PR to 0.51, against 0.05 for a baseline that scored exact zeros there ([anon2026when](../../../literature/anon2026when.md), p. 21).
- **The maximum buffer length is still a choice.** The authors suggest deriving the buffer length from the series' period or from expert knowledge, and note that different estimates of the period give different range-AUCs, which is why VUS averages over lengths ([paparrizos2022volume](../../../literature/paparrizos2022volume.md), p. 7). The range of lengths still ends at a chosen $\ell$.
- **It tolerates small shifts, not wrong labels.** The buffer forgives a peak a few steps off. It can't fix a stretch labeled where nothing abnormal happens; one study found 50 series with problematic labels in a VUS-scored benchmark ([anon2026when](../../../literature/anon2026when.md), p. 21).
- **It can favor smeared scores.** In the figure above, the precise detector A loses a little as the buffer widens, while a score that spills around the stretch gains.
- **It says nothing about a working threshold.** A deployed detector needs one; a good VUS means good scores, not good alarms. The authors of the point adjustment paper preferred the best F-score for this reason: "it should be more important to have an excellent F-score at a certain threshold than to have just high but not so excellent F-scores on most thresholds" ([Xu et al., 2018][xu], Section 4.2).
- **It costs more:** one curve per buffer length, so the work grows with the number of thresholds times the number of buffer lengths, against the number of thresholds alone for a single range-AUC ([paparrizos2022volume](../../../literature/paparrizos2022volume.md), p. 7).

| | [Point adjustment](point-adjustment.md) | AUROC, AUPRC | VUS |
|---|---|---|---|
| Needs a threshold | yes | no | no |
| Credit for a flag near a stretch | the whole stretch, for one flag inside it | none | partial, fading with the distance |
| Random scores look good | yes, with long stretches | no | no |
| Lag of a few steps | not penalized, as long as one flag falls inside the stretch | penalized | penalized less, the closer the peak is to the stretch |

## Key points

- **VUS** extends AUROC and AUPRC to anomalous **stretches**: a **buffer** around each stretch gives partial credit to flags just outside it.
- For one buffer length, the result is a **range-AUC**; **VUS** averages the range-AUCs over every buffer length up to a maximum (the volume under the surface).
- **VUS-ROC** and **VUS-PR** need **no threshold** and are **robust to small lags**; in their authors' tests, VUS-ROC ranked first of 13 measures overall.
- It is **still rank-based** (tiny score differences can move it), the **maximum buffer** is still chosen, and it says **nothing about a working threshold**.
- Unlike [point adjustment](point-adjustment.md), it doesn't let random scores look good.

## Sources

- [paparrizos2022volume](../../../literature/paparrizos2022volume.md): limits of threshold-based and point-based measures (Sections 3.1, 3.2, pp. 4–5), goals (Section 3.3, p. 5), buffered labels and range-AUC (Section 4.1, Eqs. 13–16, p. 6), VUS and its cost (Section 4.2, Eqs. 17–18, Figure 4, pp. 6–7), the evaluation (pp. 2, 8; robustness, Section 5.3, p. 10; Figure 12, p. 12), conclusions (Section 6, p. 12).
- The authors' code, [TheDatumOrg/VUS][vus-code], `vus/utils/metrics.py`: VUS computed as the average of the range-AUCs over buffer lengths (`RangeAUC_volume_opt`). Read on 2026-12-02.
- Xu, H., et al. (2018), [Unsupervised Anomaly Detection via Variational Auto-Encoder for Seasonal KPIs in Web Applications][xu], arXiv:1802.03903: the preference for the best F-score over an area (Section 4.2). Read on 2026-12-02.
- [anon2026when](../../../literature/anon2026when.md): VUS-PR as a main measure (p. 5), its sensitivity to tiny score differences, and problematic labels (p. 21).

[vus-code]: https://github.com/TheDatumOrg/VUS/blob/main/vus/utils/metrics.py
[xu]: https://arxiv.org/abs/1802.03903
