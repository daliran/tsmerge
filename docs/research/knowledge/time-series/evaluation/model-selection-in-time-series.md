# Model selection in time series

**In one sentence:** in a time series, every choice is made on validation data that come before the test period, either one block at the end of the training period or several blocks at rolling origins, and anomaly thresholds that use the test scores, the test labels or point adjustment make the reported numbers optimistic.

- **Builds on:**
  - [Model selection](../../evaluation/model-selection.md)
  - [Splitting](../data-preparation/splitting.md)
  - [Point adjustment](point-adjustment.md)
  - [Drift in time series](../drift/drift-in-time-series.md)
- **Used by:** the [method](../../../method/README.md).

## Words used here

- **Validation block:** a stretch of the series held out to compare candidates; the **last block** is the end of the training period, right before the test period.
- **Origin:** the step where training data end and a validation block begins; **rolling origins** are several such steps, one after another ([splitting](../data-preparation/splitting.md#mitigations)).
- **Anomaly ratio:** the share of steps assumed to be anomalous, used to set a threshold.

## The idea

The generic rules hold unchanged ([model selection](../../evaluation/model-selection.md)): choose on validation data, measure once on test data, and treat the threshold as a choice. Time adds three twists:

- **order:** validation data must come before the test period, and ordinary cross-validation, whose folds train on later data, is risky: acceptable at best for stationary series, out when the series changes over time (see the study [below](#two-ways-to-hold-out-validation-data));
- **drift:** the closest data to the test period are the most relevant, but also the fewest, and the rules can change between validation and test;
- **stretches:** anomalies last several steps, and benchmark practices built on that ([point adjustment](point-adjustment.md)) add their own optimism to a threshold chosen on test.

## Validation comes before the test period

The splitting rules apply to validation data too ([splitting](../data-preparation/splitting.md#the-rule-not-to-break)): split by time, and learn nothing from later data. Ordinary k-fold cross-validation breaks them; time-series splitters exist because other methods "would lead to training on future data and evaluating on past data" ([scikit-learn, TimeSeriesSplit][sk-tss]).

This covers every choice: a threshold, a scaler, a stopping epoch, a merging coefficient. Each is learned from data before the test period.

## Two ways to hold out validation data

![A: the series split into training, then a validation block at the end of the training period, then the test period. B: four rolling origins; at each, training runs up to the origin and a short validation block follows; the later steps are unused at that origin, and the test period at the end is never used to choose](assets/ts-validation-options.png)

| | Last block | Rolling origins |
|---|---|---|
| **What** | one validation block, the end of the training period | several validation blocks, each after its own origin; the candidate's score is their average |
| **Called** | "Holdout", the simple out-of-sample procedure ([Cerqueira et al., 2019][cerqueira], Section 2.1) | time-series cross-validation ([FPP3, 5.10][fpp-tscv]); with random origins, repeated holdout ([Cerqueira et al., 2019][cerqueira], Section 2.1) |
| **Strength** | the closest data to the test period: it sees the latest regime | more validation data, more reliable ([splitting](../data-preparation/splitting.md#mitigations)) |
| **Weakness** | short and noisy; one block is one measurement | older blocks may reflect a regime that has since changed |
| **Cost** | one training per candidate | one training per candidate and origin |

For forecasting, FPP3 recommends the second: "A good way to choose the best forecasting model is to find the model with the smallest RMSE [root mean squared error] computed using time series cross-validation" ([FPP3, 5.10][fpp-tscv]).

What works best depends on the series. A study of 62 real-world series and three synthetic ones compared these schemes as estimators of a model's error on new data ([Cerqueira et al., 2019][cerqueira], abstract):

- for stationary series, cross-validation approaches "can be applied";
- for real-world series, "when different sources of non-stationary variation are at play, the most accurate estimates are produced by out-of-sample methods that preserve the temporal order of observations";
- among those, the holdout repeated over several randomized testing periods "provides the most accurate performance estimates" (Section 5.1).

### A worked example

**The forecaster:** simple exponential smoothing (SES) predicts the next value as a weighted average of the latest value and the previous forecast ([FPP3, 8.1][fpp-ses]):

$$\hat{y}_{t+1} = \alpha \, y_t + (1 - \alpha) \, \hat{y}_t, \qquad 0 \le \alpha \le 1$$

A large $\alpha$ follows the latest values; a small one averages over a long past. The one choice is $\alpha$, among 0.05, 0.1, 0.2, 0.3, 0.5, 0.7 and 0.9, by the mean squared one-step error on validation data. SES has nothing to train, so each origin here just scores one more block; a trained model would also be retrained at each origin.

Two kinds of synthetic series, 300 of each, 1,200 steps: the first 1,000 are the training period, the last 200 the test period. The choice is made either on the last 50 steps of the training period, or on five blocks of 50 (steps 750 to 999). The result is how much the chosen $\alpha$'s test error exceeds that of the best $\alpha$ in hindsight.

![Top: one series of each kind, with the validation blocks and the test period shaded: one whose level wanders at a steady pace, and one whose level starts moving much faster at step 930. Bottom: how often each alpha was chosen. Stable series: the last block's choices spread from 0.05 to 0.5, with a test error 6.0% above the best; the rolling origins choose 0.2 or 0.3, 1.3% above the best. Changed series: the rolling origins choose mostly 0.3 and 0.5, 12.7% above the best; the last block chooses mostly 0.5 and 0.7, 4.0% above the best](assets/ts-selection-drift.png)

- **Stable series (left):** five blocks give a steadier choice: 1.3% above the best, against 6.0% for the last block alone, whose 50 steps are too few to tell the candidates apart.
- **Changed late (right):** the series speeds up at step 930, so only the last block lies entirely in the new regime. It picks the faster settings the test period needs: 4.0% above the best, against 12.7% for the five blocks, which average mostly over the old regime.
- **Neither is always better:** more validation data reduce noise; recent validation data track change. The figure computes both on toy series; the trade-off is the one the table describes.

## Early stopping on a validation tail

Early stopping picks the epoch with the lowest validation loss ([training neural networks](../../learning/training-neural-networks.md#early-stopping)). In time series, the validation data are usually the tail of the training period, right before the test period. The tail inherits the trade-off above:

- **close to the test period:** the chosen epoch suits the most recent regime, which helps if that regime carries on into the test period;
- **short:** its loss is noisy, and the epoch with the lowest validation loss is, like any winner, optimistic on the data that picked it ([model selection](../../evaluation/model-selection.md#why-choosing-on-test-is-optimistic));
- **exposed to drift:** if the rules change between the tail and the test period, the epoch, the hyperparameters and the threshold were all chosen for a regime that no longer holds ([drift in time series](../drift/drift-in-time-series.md)). Nothing measured on the tail can show it.

**Check that the tail is held out.** Benchmark code doesn't always hold it out: the Time-Series-Library, for one, stops training on a validation tail that is also trained on ([its problems](../../../method/time-series-library.md#problems-found)).

## Anomaly thresholds on time-series benchmarks

### The pooled-percentile threshold

A common rule on time-series anomaly-detection benchmarks, used for example by the Time-Series-Library ([its problems](../../../method/time-series-library.md#problems-found)):

1. **Scores:** each step's anomaly score, computed on the training series and on the test series.
2. **Pool:** the training and test scores are put together.
3. **Threshold:** the $(100 - r)$th percentile of the pool, where $r$, the **anomaly ratio**, is the percentage of steps assumed to be anomalous.
4. **Calls:** a test step is flagged if its score is above the threshold; point adjustment often follows ([point adjustment](point-adjustment.md)).

This is the generic assumed-contamination rule ([model selection](../../evaluation/model-selection.md#thresholds-in-anomaly-detection)), with one time-series twist: the percentile is taken over the training and test scores pooled.

**A worked example,** anomaly ratio 20%:

- training scores 0.1, 0.2, 0.2, 0.3, 0.3, 0.4; test scores 0.3, 0.5, 0.9, 1.2;
- **pooled:** the 80th percentile of all ten scores is 0.58, so the test steps scoring 0.9 and 1.2 are flagged;
- **training only:** the 80th percentile of the six training scores is 0.3, so 0.5, 0.9 and 1.2 are flagged.

The test scores pulled the threshold up. (Percentiles with linear interpolation, numpy's default.)

### Why it uses the test period

- **The test scores shape the threshold.** No label is used, but the threshold depends on the whole test period's scores, which a detector running live doesn't have when it must decide. Under drift, the pool shifts the threshold toward the test period's scores. Whether that is acceptable depends on the setting: offline analysis of a finished record may allow it, live detection can't. The same paper that criticizes test-tuned thresholds admits that "pre-defining the TAD [time-series anomaly detection] threshold without any access to the test dataset is often impractical in the real world" ([kim2022towards](../../../literature/kim2022towards.md), p. 7). Say which setting a number assumes.
- **The anomaly ratio is a choice.** Set to the share of anomalous steps in the test labels, it uses the test labels; tuned until the test F1 is highest, it is a threshold chosen on test, with the optimism of any choice made on test ([model selection](../../evaluation/model-selection.md#thresholds-in-anomaly-detection)).

![Point-wise F1 on a drifted test period (4% of steps anomalous) against the assumed anomaly ratio, from 0.1% to 15%. With the percentile of the training scores only, F1 is 0.61 at 0.1% and falls as the ratio grows, 0.41 at 4%. With the percentile of training and test scores together, F1 rises from 0.13 at 0.1% to its best, 0.61, at 1%, then falls, 0.51 at 4%](assets/ts-threshold-pool.png)

- **The ratio matters a lot:** with pooled scores, F1 goes from 0.13 to 0.61 depending on the ratio alone.
- **The best ratio isn't the true share:** 4% of the test steps are anomalous, yet the best F1 comes at 1% (pooled) or at the smallest ratio tried, 0.1% (training only). Finding it means scoring on test.
- **The pool changes the answer:** the test period's normal scores drifted up, so the training-only threshold flags more of them as the ratio grows; the pooled one adapts, because it has seen the test scores.

### Point-adjusted best F1: doubly optimistic

Two sources of optimism often meet in one number:

- **point adjustment** counts a whole stretch as found once one of its steps is flagged, so it "can only increase" precision, recall and F1 ([kim2022towards](../../../literature/kim2022towards.md), p. 3; [point adjustment](point-adjustment.md#why-it-inflates-scores));
- **the threshold** is the one that gives the best score on the test set ([kim2022towards](../../../literature/kim2022towards.md), pp. 6–7).

![F1 of two detectors on test series of 20,000 steps, 5% anomalous in stretches of 100, averaged over 20 repeats. Random scores: 0.09 point-wise with a threshold from validation, 0.10 with the best threshold on test, 0.77 adjusted with a threshold from validation, 0.82 adjusted with the best threshold on test. A weak detector: 0.14, 0.14, 0.89 and 0.91](assets/ts-double-optimism.png)

- **Point-wise (first two groups):** the threshold chosen on test adds little here; random scores stay near 0.10, the F1 of flagging every step when 5% of them are anomalous.
- **Adjustment does most of the inflation:** random scores jump to 0.77, the weak detector to 0.89, even with a threshold chosen on validation.
- **The test-chosen threshold adds on top:** 0.82 and 0.91. Together they turn random scores into a number a paper could report as a strong result; on real benchmarks, random scores beat published detectors this way on four of five datasets ([kim2022towards](../../../literature/kim2022towards.md), Table 2, p. 6).
- **The honest number** is point-wise F1 with a threshold chosen on validation data, or a threshold-free measure such as [VUS (volume under the surface)](vus.md).

## Choosing an anomaly detector without labels

Validation data for anomaly detection often hold no labeled anomalies. Why the detector's own error is a doubtful guide, and how label-free selection fares in general, is in [model selection](../../evaluation/model-selection.md#choosing-a-detector-without-labels). For time series, one study measured that signal, the forecast or reconstruction error on validation data:

- **The intuition is stated as such:** "If a model can forecast or reconstruct time-series well it must also be a good anomaly detector" is the reasoning behind prediction error as a selection signal ([Goswami et al., 2023][goswami], Section 3, p. 3).
- **Its flaw:** "Low prediction errors are desirable for all points except anomalies, but we do not know where anomalies are without labels" ([Goswami et al., 2023][goswami], p. 4).
- **Measured:** choosing by mean squared prediction error "performs almost on par with the oracle on NASA [National Aeronautics and Space Administration], respiration (RESP) and server machine dataset (SMD), but worse than random model selection on the electrocardiogram (ECG), Arterial Blood Pressure (ABP) and acceleration datasets"; no single label-free signal chose the best model on all datasets, and signals based on injected synthetic anomalies did better than prediction error ([Goswami et al., 2023][goswami], Section 5.4, p. 8).

**An open caveat:** stopping a detector's training at its lowest validation reconstruction or forecast error is the same signal applied to epochs. No source read here measures whether that epoch detects best; treat it as an assumption, and when a few labeled anomalies exist, check the choice against them.

## Key points

- **Validation comes before the test period;** ordinary k-fold cross-validation trains on the future.
- **Last block or rolling origins:** the last block tracks the latest regime but is noisy; several origins are steadier but may average over a regime that has changed. In the toy example, each won in one of the two scenarios.
- **A validation tail close to the test period** suits early stopping, unless the series drifts in between; check that the tail isn't also trained on.
- **The pooled-percentile threshold** is the $(100 - r)$th percentile of training and test scores pooled, with $r$ an assumed anomaly ratio; the pool uses the test scores, and a ratio taken from or tuned on the test labels is a choice made on test.
- **Point adjustment plus a test-chosen threshold** is doubly optimistic: random scores reached 0.82 in the example; report point-wise F1 with a validated threshold, or VUS.
- **Label-free selection by reconstruction or forecast error** works on some datasets and fails on others: low error doesn't guarantee good detection.

## Sources

- [kim2022towards](../../../literature/kim2022towards.md): point adjustment only increases F1 (p. 3), thresholds chosen as the best score on test (pp. 6–7), random scores on five benchmarks (Table 2, p. 6), the difficulty of thresholds without the test set (p. 7).
- [time-series-library.md](../../../method/time-series-library.md): how the Time-Series-Library applies these rules, and its problems.
- Hyndman, R. J., & Athanasopoulos, G., *Forecasting: Principles and Practice*, 3rd edition, OTexts: [Section 5.10, Time series cross-validation][fpp-tscv] (choosing a model by its cross-validated error) and [Section 8.1, Simple exponential smoothing][fpp-ses] (the formula). Read on 2026-12-02.
- Cerqueira, V., Torgo, L., & Mozetič, I. (2019), [Evaluating time series forecasting models: An empirical study on performance estimation methods][cerqueira], arXiv:1905.11744 (v1): holdout and repeated holdout (Section 2.1), results on stationary and real-world series (abstract, Section 5.1). Read on 2026-12-02.
- Goswami, M., Challu, C., Callot, L., Minorics, L., & Kan, A. (2023), [Unsupervised Model Selection for Time-series Anomaly Detection][goswami], ICLR 2023, arXiv:2210.01078 (v3): prediction error as a selection signal and its flaw (Section 3, pp. 3–4), results (Section 5.4, p. 8). Read on 2026-12-02.
- scikit-learn 1.9.1 documentation, [TimeSeriesSplit][sk-tss]: why ordinary cross-validation doesn't fit time-ordered data. Read on 2026-12-02.
- eBay, [RANSynCoders README][psm]: the name of the PSM (Pooled Server Metrics) dataset. Read on 2026-12-02.
- The figures are computed by [assets/make_figures.py](assets/make_figures.py) on synthetic data.

[sk-tss]: https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html
[psm]: https://github.com/eBay/RANSynCoders
[fpp-tscv]: https://otexts.com/fpp3/tscv.html
[fpp-ses]: https://otexts.com/fpp3/ses.html
[cerqueira]: https://arxiv.org/abs/1905.11744
[goswami]: https://arxiv.org/abs/2210.01078
