# Precision, recall and F1

**In one sentence:** when a model makes yes-or-no calls, precision says how many of its "yes" were right, recall how many of the real "yes" it found, and F1 combines the two.

- **Builds on:** nothing: a starting point.
- **Used by:**
  - [AUROC (area under the receiver operating characteristic curve)](auroc.md)
  - [AUPRC (area under the precision-recall curve)](auprc.md)
  - [Comparing results](comparing-results.md)
  - [Anomaly detection in time series](../time-series/tasks/anomaly-detection.md)
  - [Classification](../time-series/tasks/classification.md)
  - [Point adjustment](../time-series/evaluation/point-adjustment.md)
  - [Model selection](model-selection.md)

## Positives, negatives and calls

These measures apply to a model that answers a yes-or-no question about each item. Three words describe that setting.

**Positive and negative** are just the names of the two answers:

- **positive** means "yes, this item is what we are looking for";
- **negative** means "no, it isn't".

They say nothing about good or bad: a positive is simply the case the question asks about, usually the rare one we want to find.

| Question | A positive is | A negative is |
|---|---|---|
| Is this step anomalous? | an anomalous step | a normal step |
| Is this email spam? | a spam email | a legitimate email |
| Does this patient have the disease? | a patient with the disease | a patient without it |

**Real class and call** are the two sides compared:

- the **real class** is the true answer: each item *is* a real positive or a real negative;
- a **call** is the model's answer for one item: it *calls* the item positive or negative.

A call can be right or wrong. The model can call a real negative positive (a false alarm), or call a real positive negative (a miss).

Many models don't make calls directly: they give a score, and a [threshold](#the-threshold) turns the score into a call.

## Counting hits and misses

Compare each call with the truth, and count four cases ([Precision and recall][precision]):

- **true positives** ($tp$): "yes" calls on real positives;
- **false positives** ($fp$): "yes" calls on real negatives;
- **false negatives** ($fn$): "no" calls on real positives;
- **true negatives** ($tn$): "no" calls on real negatives.

| Measure | Formula | Question it answers |
|---|---|---|
| **Precision** | $\dfrac{tp}{tp + fp}$ | of the cases called positive, how many were real positives? |
| **Recall** | $\dfrac{tp}{tp + fn}$ | of the real positives, how many were called positive? |
| **F1** | $\dfrac{2 \cdot \text{precision} \cdot \text{recall}}{\text{precision} + \text{recall}}$ | both at once: their harmonic mean |

![Forty items: ten real positives on the left, thirty real negatives on the right. A box marks the twelve the model called positive: eight real positives and four real negatives. So tp = 8, fp = 4, fn = 2, tn = 26; precision 8/12 = 0.67, recall 8/10 = 0.80, F1 0.73, accuracy 34/40 = 0.85](assets/four-cases.png)

In the figure, the model calls 12 items positive:

- **precision** looks inside the box: 8 of the 12 calls are real positives, $8/12 = 0.67$;
- **recall** looks at the real positives: 8 of the 10 are inside the box, $8/10 = 0.80$.

In anomaly detection, for example, the positives are the anomalous steps: precision asks how many of the flagged steps were real anomalies, recall how many of the real anomalies were flagged.

## Accuracy

**Accuracy** is the share of all calls, "yes" and "no", that were right ([Precision and recall][precision]):

$$\text{accuracy} = \frac{tp + tn}{tp + tn + fp + fn}$$

It's the only one of these measures that counts true negatives. The TSLib (Time-Series-Library) benchmark reports accuracy for [classification](../time-series/tasks/classification.md) and F1 for anomaly detection ([wang2026deep](../../literature/wang2026deep.md), p. 11); its overview figure lists both measures for both tasks (Figure 8, p. 10).

When one answer is rare, as anomalies are, accuracy is misleading: always answering "normal" scores high while finding nothing. In the figure above, calling every item negative would still get 30 of 40 right, an accuracy of 0.75, with a recall of 0. Precision and recall look only at the rare class, which is why anomaly detection uses them.

## The threshold

A model usually gives a score, not a call; a **threshold** turns scores into calls. Lowering it raises recall (or leaves it unchanged) and usually lowers precision; raising it does the opposite ([Precision and recall][precision]: "usually precision will decrease as the recall increases").

![Left: the scores of real negatives and real positives overlap; a threshold line splits them, and everything to its right is called positive. Right: as the threshold rises, precision rises and recall falls; F1 peaks in between](assets/threshold-tradeoff.png)

- **Left:** the two classes' scores overlap, so no threshold separates them perfectly: wherever it goes, some negatives sit to its right (false positives) and some positives to its left (false negatives).
- **Right:** moving the threshold up removes false positives, so precision rises, but also loses real positives, so recall falls. F1 is highest where the two are balanced.

So these measures describe one threshold, not the model.

Threshold-free alternatives: [AUROC (area under the receiver operating characteristic curve)](auroc.md), [AUPRC (area under the precision-recall curve)](auprc.md).

## Key points

- **Precision** $= tp/(tp+fp)$: of the calls made, how many were right.
- **Recall** $= tp/(tp+fn)$: of the real cases, how many were found.
- **F1**: their harmonic mean. **Accuracy** $= (tp+tn)/(tp+tn+fp+fn)$: the share of all calls that were right, misleading when one class is rare.
- All depend on the **threshold** that turns scores into calls.

## Sources

- [Precision and recall (Wikipedia)][precision]: definitions, the accuracy formula, and the precision-recall trade-off. Read on 2026-11-09.
- [wang2026deep](../../literature/wang2026deep.md): the TSLib benchmark's measures, F1 for anomaly detection and accuracy for classification (p. 11).

[precision]: https://en.wikipedia.org/wiki/Precision_and_recall
