# Injected anomalies and faults

**In one sentence:** anomalies or sensor faults are added on purpose to a series believed to be clean, so that where they are, what kind they are and how strong they are is known exactly; this gives ground truth that real labels rarely do, at the price that injected anomalies may not look like real ones.

- **Builds on:** [Kinds of anomalies](../../anomaly-detection/kinds-of-anomalies.md), [Anomaly detection in time series](../tasks/anomaly-detection.md).
- **Used by:** the [method](../../../method/README.md).

## The idea

Real anomalies are rare and labeling them is costly: "labeling datasets are often laborious and expensive" ([Lai et al., 2021][lai], p. 1). The labels that exist can also be wrong ([anomaly detection in time series](../tasks/anomaly-detection.md)).

Injection turns the problem around: start from data without anomalies, add some, and the labels are known by construction. In the words of a study on sensor faults, "injecting faults into a dataset gives us an accurate "ground truth"" ([Sharma et al., 2010][sharma], p. 14).

It is common practice: "Introducing synthetic outliers into anomaly-free data is a very common strategy to evaluate detection algorithms" ([Lai et al., 2021][lai], p. 5).

## What gets injected

### Anomalies

The kinds follow the [kinds of anomalies](../../anomaly-detection/kinds-of-anomalies.md). One benchmark splits time-series outliers into two families ([Lai et al., 2021][lai], pp. 4–5):

| Family | Kind | What it is |
|---|---|---|
| **Point** | global | a point far from all the others |
| | contextual | a point far from its neighbors in time |
| **Pattern** | shapelet | a stretch whose shape differs from the normal one |
| | seasonal | a stretch with an unusual cycle |
| | trend | a stretch that shifts the mean of the series for good |

A study that chooses detectors this way injects nine types: spikes, contextual, flip (the stretch reversed in time), speedup, noise, cutoff, scale, wander (an added linear trend) and average ([Goswami et al., 2023][goswami], p. 4; Appendix A.5, pp. 17–18).

### Sensor faults

For sensors, the faults have names of their own ([Sharma et al., 2010][sharma], pp. 5–6):

| Fault | What happens | How it can be injected |
|---|---|---|
| **SHORT** | "A sharp change in the measured value between two successive data points": a one-sample spike | one value multiplied up or down |
| **NOISE** | "The variance of the sensor readings increases", over many successive samples | random noise added to a stretch |
| **CONSTANT** | "The sensor reports a constant value for a large number of successive samples", unrelated to what is measured | a stretch replaced by, or shifted to, a fixed level |
| **Offset** | the value differs from the true one "by a constant amount" | a constant added |
| **Gain, drift** | the measured values change at a different rate than the true ones (gain), or the sensor's calibration changes during the deployment (drift) | the values of a stretch scaled, or slowly shifted |

(The "How it can be injected" column is a summary; the study itself injects SHORT, NOISE and CONSTANT faults, pp. 14–19.)

A stuck sensor that keeps repeating a normal-looking value is close to a CONSTANT fault, but harder to see, since its level isn't unusual.

## How it is done

1. **Start from clean data:** "Ideally, before injecting faults, we should ensure that the dataset does not have any faulty samples" ([Sharma et al., 2010][sharma], p. 13).
2. **Choose the kind, the place and the strength.** The place can follow the data: one study injects anomalies only at the beginning of a cycle, found from the series' periodicity, since "Natural anomalies do not occur randomly" ([Goswami et al., 2023][goswami], p. 17).
3. **Record the labels:** the injected steps are positive, the rest negative.
4. **One kind at a time, on separate copies,** so that each result can be traced to one kind: the nine types are injected "randomly, one at a time, across multiple copies of the original time-series" ([Goswami et al., 2023][goswami], p. 4).

## What it is used for

- **Testing a detector with exact ground truth,** one kind of anomaly at a time, which makes it "convenient to analyze and interpret how the existing algorithms behave" ([Lai et al., 2021][lai], p. 6).
- **Controlling the strength:** "we are able to control the intensity of a fault and can thereby explore the limits of performance of each detection method" ([Sharma et al., 2010][sharma], p. 14).
- **Choosing a detector without real labels.** The reasoning: "A good anomaly detection model will perform well on data with synthetically injected anomalies"; the injected steps serve as pseudo-labels, and the model with the best "adjusted F1 score" on them is chosen ([Goswami et al., 2023][goswami], p. 4). How that fares against other label-free signals is in [model selection in time series](model-selection-in-time-series.md#choosing-an-anomaly-detector-without-labels).
- **Making a known fault part of the training data,** to see how a method copes with, or recovers from, data it shouldn't have learned from.

## Pitfalls

- **Injected anomalies may not look like real ones:** "real anomalies might be of a different type compared to injected ones" ([Goswami et al., 2023][goswami], p. 4). Results on injected anomalies hold for the kinds injected.
- **The "clean" data may not be clean:** "there may already be anomalies for which our pseudo-labels will be negative" ([Goswami et al., 2023][goswami], p. 4). A real anomaly left in the data counts as a false alarm when it is found.
- **Too easy:** a benchmark of anomaly detection is "trivial if it can be solved with a single line of standard library MATLAB code" ([Wu and Keogh, 2021][wu], p. 2), and 316 of the 367 series of one benchmark that mixes real and synthetic data are ([Wu and Keogh, 2021][wu], p. 3). Their own archive inserts anomalies "in a way such that the resulting dataset is completely plausible and natural", trying "to thread the needle between being too easy, and too difficult" ([Wu and Keogh, 2021][wu], p. 7).
- **Too faint:** for short or weak faults, "the data with injected faults is very similar to data without injected faults" ([Sharma et al., 2010][sharma], p. 16), so a missed fault may be one that no method could find.
- **Real data still matter:** "validating in real-world datasets could be preferred by researchers" ([Lai et al., 2021][lai], p. 9). Injection complements real labeled anomalies; it doesn't replace them.

## Key points

- **Injection gives exact labels:** where, what kind and how strong, which real data rarely give.
- **Anomalies** are injected by kind (points, or stretches with an odd shape, cycle or trend); **sensor faults** have their own names: spikes (SHORT), noise (NOISE), stuck values (CONSTANT), offsets, gain and drift.
- **Start from clean data, inject one kind at a time, and place anomalies plausibly.**
- **Uses:** testing detectors, varying the strength, choosing a model without real labels, and training on known-faulty data.
- **Limits:** injected anomalies may differ from real ones, hidden real anomalies become false alarms, and the injection can be too easy or too faint.

## Sources

- Lai, K.-H., Zha, D., Xu, J., Zhao, Y., Wang, G., & Hu, X. (2021), [Revisiting Time Series Outlier Detection: Definitions and Benchmarks][lai], NeurIPS 2021 Datasets and Benchmarks Track (proceedings paper, main text): labeling costs and synthetic data (Section 1, p. 1), the taxonomy (Section 3.2, pp. 4–5), synthetic outliers as common practice (Section 3.3, pp. 5–6), real-world validation (Section 5, p. 9). Read on 2026-12-14.
- Goswami, M., Challu, C., Callot, L., Minorics, L., & Kan, A. (2023), [Unsupervised Model Selection for Time-series Anomaly Detection][goswami], ICLR 2023, arXiv:2210.01078 (v3): injection for model selection and its limits (Section 3, p. 4), the nine types and their placement (Appendix A.5, pp. 17–18). Read on 2026-12-14.
- Sharma, A. B., Golubchik, L., & Govindan, R. (2010), [Sensor Faults: Detection Methods and Prevalence in Real-World Datasets][sharma], ACM Transactions on Sensor Networks 6(3); page numbers from the authors' preprint: the fault definitions (Section 2, pp. 5–6), why inject and clean data (Section 4, pp. 13–14), injected faults and their intensity (Sections 4.1–4.2, pp. 14–19). Read on 2026-12-14.
- Wu, R., & Keogh, E. J. (2021), [Current Time Series Anomaly Detection Benchmarks are Flawed and are Creating the Illusion of Progress][wu], IEEE TKDE; arXiv:2009.13807 (v5): triviality (Section 2.2, pp. 2–3), plausible synthetic anomalies (Section 3.2, p. 7). Read on 2026-12-14.

[lai]: https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/file/ec5decca5ed3d6b8079e2e7e7bacc9f2-Paper-round1.pdf
[goswami]: https://arxiv.org/abs/2210.01078
[sharma]: https://qed.usc.edu/papers/SharmaGG10.pdf
[wu]: https://arxiv.org/abs/2009.13807
