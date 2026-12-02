# Point adjustment

**In one sentence:** point adjustment counts a whole anomalous stretch as found as soon as one of its steps is flagged, which raises precision, recall and F1 so much that even random scores can look like a state-of-the-art detector.

- **Builds on:** [Precision, recall and F1](../../evaluation/precision-recall-f1.md), [Anomaly detection in time series](../tasks/anomaly-detection.md).
- **Used by:** [VUS (volume under the surface)](vus.md), [Model selection in time series](model-selection-in-time-series.md).

## Words used here

- **Step:** one time point of the series. Each test step has a **real class**, anomalous or normal, from the labels ([precision, recall and F1](../../evaluation/precision-recall-f1.md#positives-negatives-and-calls)).
- **Stretch:** a run of consecutive anomalous steps in the labels, e.g. the hours during which a pump was under attack. Also called an anomaly segment or range.
- **Flag:** a step the detector calls anomalous, because its anomaly score is above the threshold.
- **Point-wise:** every step counted on its own, as in plain precision, recall and F1.

## The idea

In a time series, anomalies often last: a fault or an attack covers a stretch of steps, not a single one ([anomaly detection in time series](../tasks/anomaly-detection.md#kinds-of-anomalies)). For an operator, one alarm during the stretch is enough to act.

That is the argument behind point adjustment: "In real applications, the human operators generally do not care about the point-wise metrics. It is acceptable for an algorithm to trigger an alert for any point in a contiguous anomaly segment, if the delay is not too long" ([Xu et al., 2018][xu], Section 4.2).

The rule they adopted ([Xu et al., 2018][xu], Section 4.2):

> "if any point in an anomaly segment in the ground truth can be detected by a chosen threshold, we say this segment is detected correctly, and all points in this segment are treated as if they can be detected by this threshold. Meanwhile, the points outside the anomaly segments are treated as usual."

Precision, recall and F1 are then computed on the adjusted flags. The F1 after adjustment is often written F1<sub>PA</sub> ([kim2022towards](../../../literature/kim2022towards.md), p. 1). It has become a common step in time-series anomaly detection benchmarks: "most studies apply a peculiar evaluation protocol called point adjustment (PA) before scoring" ([kim2022towards](../../../literature/kim2022towards.md), p. 1).

## Step by step

1. **Flag the steps:** compare each step's anomaly score with the threshold.
2. **Find the stretches** in the labels.
3. **For each stretch:** if at least one of its steps is flagged, flag all of its steps.
4. **Leave every normal step as it was:** false alarms stay false alarms.
5. **Count** true positives, false positives and false negatives on the adjusted flags, and compute precision, recall and F1.

### A worked example

Twenty steps, two stretches: steps 4 to 11 (8 steps) and steps 15 and 16 (2 steps), so 10 anomalous steps in all. The detector flags three steps: 9, 13 and 16.

![Three rows of 20 squares. Real class: steps 4 to 11 and 15 to 16 anomalous. Flags: steps 9, 13 and 16. After adjustment: steps 4 to 11 and 15 to 16 all flagged, plus step 13. Point-wise F1 is 0.31; adjusted F1 is 0.95](assets/pa-example.png)

| | True positives | False positives | False negatives | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| **Point-wise** | 2 (steps 9, 16) | 1 (step 13) | 8 | 2/3 = 0.67 | 2/10 = 0.20 | 0.31 |
| **Adjusted** | 10 (both stretches) | 1 (step 13) | 0 | 10/11 = 0.91 | 10/10 = 1.00 | 0.95 |

Three flags, one of them false, become an F1 of 0.95. The flag at step 9 alone turned 7 misses into hits.

Note what changed and what didn't: the adjustment adds true positives and removes false negatives, but never touches false positives. So after adjustment "the P, R and consequently F1 score can only increase" ([kim2022towards](../../../literature/kim2022towards.md), p. 3).

## Why it inflates scores

The adjustment rewards a detector for **one** lucky flag per stretch. A long stretch offers many chances for such a flag, even to a detector that knows nothing.

Kim et al. show it with scores drawn at random, uniformly between 0 and 1, which carry no information about the data ([kim2022towards](../../../literature/kim2022towards.md), p. 3):

- with $\delta$ the share of steps below the threshold, a stretch of $\ell$ steps gets no flag at all only if every one of its steps falls below it: a chance of $\delta^{\ell}$, tiny for long stretches;
- so with long stretches, a high threshold still catches every stretch, with very few false alarms;
- and "we can always obtain the F1<sub>PA</sub> close to 1 by changing δ′, except for the case when the length of the anomaly segment is short".

![F1 against the share of steps flagged, for random scores on 20,000 steps with 5% anomalous. Point-wise, the best F1 is 0.10. Adjusted, it is 0.38 with stretches of 10 steps, 0.76 with stretches of 100 and 0.99 with one stretch of 1,000](assets/pa-random.png)

The figure repeats the experiment on a synthetic test set: 20,000 steps, 5% anomalous, cut into stretches of 10, 100 or 1,000 steps, and random scores. The threshold sweeps from flagging almost nothing (left) to flagging everything (right).

- **Point-wise (blue):** the best F1 is 0.10, the value of flagging everything when 5% of the steps are anomalous. Random scores find nothing, as they should.
- **Adjusted (red):** the best F1 is 0.38, 0.76 and 0.99 as the stretches get longer. With one stretch of 1,000 steps, flagging about 0.1% of the steps at random finds it, and the adjustment does the rest.
- **The longer the stretches, the bigger the inflation.** In benchmark datasets, stretches generally range from 100 to 5,000 steps ([kim2022towards](../../../literature/kim2022towards.md), p. 3).

### On real benchmarks

Kim et al. compared random scores with published detectors on five datasets: SWaT (Secure Water Treatment), WADI (Water Distribution), SMD (Server Machine Dataset), and MSL and SMAP, two spacecraft datasets (Mars Science Laboratory, Soil Moisture Active Passive) ([kim2022towards](../../../literature/kim2022towards.md), Table 2, p. 6):

| Dataset | Random scores, adjusted F1 | Random scores, point-wise F1 | Best published detector, adjusted F1 |
|---|---|---|---|
| SWaT | 0.969 | 0.216 | 0.935 |
| WADI | 0.965 | 0.109 | 0.855 |
| MSL | 0.931 | 0.190 | 0.927 |
| SMAP | 0.961 | 0.227 | 0.942 |
| SMD | 0.804 | 0.080 | 0.944 |

- **On four of five datasets, random scores beat every listed detector** once the adjustment is applied.
- **SMD is the exception:** its stretches are short, about 90 steps on average, and few steps are anomalous, so the adjustment helps random scores less ([kim2022towards](../../../literature/kim2022towards.md), p. 6).
- **The two F1s barely agree on rankings:** across five published detectors and three baselines, the rank correlation (Kendall) between adjusted and point-wise F1 was 0.07 on SWaT and 0.43 on WADI ([kim2022towards](../../../literature/kim2022towards.md), p. 5; Figure 4, p. 6).

Their conclusion: "the comparison of TAD [time-series anomaly detection] methods after applying the PA protocol can lead to misguided rankings" ([kim2022towards](../../../literature/kim2022towards.md), p. 1).

### How widespread it is

- The TSLib (Time-Series-Library) benchmark code applies point adjustment before computing precision, recall and F1 for anomaly detection ([TSLib, exp_anomaly_detection.py][tslib-ad], line 186; the adjustment in [utils/tools.py][tslib-tools], lines 95–116). Its threshold is a percentile of the anomaly scores of the training and test data together (exp_anomaly_detection.py, line 173).
- Papers don't always say: the TimesNet paper reports precision, recall and F1 without stating whether point adjustment is applied ([wu2023timesnet](../../../literature/wu2023timesnet.md), "Not stated in the paper"), and neither does the TSLib survey ([wang2026deep](../../../literature/wang2026deep.md), p. 12).

So before comparing two F1 numbers, check whether both are adjusted.

## The alternatives

| Measure | What it does | Trade-off |
|---|---|---|
| **Point-wise F1** | no adjustment: every step counts on its own | no inflation, but it can underestimate a detector when labels cover steps that look normal ([kim2022towards](../../../literature/kim2022towards.md), p. 4) |
| **PA%K** | adjust a stretch only if more than $K$% of its steps are flagged; $K = 0$ is the usual adjustment, $K = 100$ is point-wise ([kim2022towards](../../../literature/kim2022towards.md), pp. 4–5, 7) | $K$ must be chosen; or report the area under F1 as $K$ goes from 0 to 100 |
| **Range-based precision and recall** | score each stretch by whether it is found, how much of it, which part, and in how many pieces ([Tatbul et al., 2018][tatbul], as summarized by [paparrizos2022volume](../../../literature/paparrizos2022volume.md), p. 3) | several parameters to tune, and still a threshold |
| **Threshold-free measures** | [AUROC](../../evaluation/auroc.md) and [AUPRC](../../evaluation/auprc.md), point-wise, over every threshold ([kim2022towards](../../../literature/kim2022towards.md), p. 7) | no threshold to choose, but every step still counts on its own |
| **[VUS (volume under the surface)](vus.md)** | AUROC and AUPRC with a tolerance band around each stretch, averaged over band widths | threshold-free and tolerant to small misalignments |

Two more habits help, whatever the measure ([kim2022towards](../../../literature/kim2022towards.md), pp. 4, 7):

- **Compare with a baseline**, not only with other methods: e.g. the input itself as the anomaly score, or an untrained model. In their tests, most published detectors did not beat such baselines on point-wise F1 (pp. 6–7).
- **Don't pick the threshold on the test data.** Many methods set it after looking at the test set, or use the one that gives the best F1 there; then "the detection result depends significantly on threshold selection" (p. 7).

## Key points

- **Point adjustment:** if any step of an anomalous stretch is flagged, the whole stretch counts as flagged; normal steps are left as they are.
- It **only adds** true positives, so precision, recall and F1 can only go up.
- With long stretches, **random scores** reach an adjusted F1 close to 1; on four of five common benchmarks they beat the published detectors.
- The motivation is real (one alarm per event is often enough), but the measure **can't tell a good detector from a lucky one**.
- Always **say whether F1 is adjusted**; prefer point-wise F1, PA%K, range-based or threshold-free measures such as [VUS](vus.md), and compare with a simple baseline.

## Sources

- Xu, H., et al. (2018), [Unsupervised Anomaly Detection via Variational Auto-Encoder for Seasonal KPIs in Web Applications][xu], WWW 2018, arXiv:1802.03903 (v1): the adjustment rule and its motivation (Section 4.2). Read on 2026-12-02.
- [kim2022towards](../../../literature/kim2022towards.md): how widespread point adjustment is (p. 1), the proof that it only increases F1 and the random-score analysis (Section 3, p. 3), the baseline and PA%K (Sections 4.1, 4.2, pp. 4–5), results on five datasets (Section 5, Table 2, Figure 4, pp. 5–6), recommendations (Section 6, p. 7).
- Tatbul, N., Lee, T. J., Zdonik, S., Alam, M., & Gottschlich, J. (2018), [Precision and Recall for Time Series][tatbul], NeurIPS 2018, arXiv:1803.03639: range-based precision and recall (abstract). Read on 2026-12-02.
- [paparrizos2022volume](../../../literature/paparrizos2022volume.md): the factors of range-based precision and recall (Section 2.2.1, p. 3).
- Time-Series-Library (TSLib), public code at commit `4e938a17` (see [thuml2026time](../../../literature/thuml2026time.md)): [exp_anomaly_detection.py][tslib-ad] (threshold, line 173; adjustment, line 186) and [utils/tools.py][tslib-tools] (the adjustment, lines 95–116). Read on 2026-12-02.
- [wu2023timesnet](../../../literature/wu2023timesnet.md) and [wang2026deep](../../../literature/wang2026deep.md): papers that don't state whether point adjustment is applied.

[xu]: https://arxiv.org/abs/1802.03903
[tatbul]: https://arxiv.org/abs/1803.03639
[tslib-ad]: https://github.com/thuml/Time-Series-Library/blob/4e938a17/exp/exp_anomaly_detection.py
[tslib-tools]: https://github.com/thuml/Time-Series-Library/blob/4e938a17/utils/tools.py
