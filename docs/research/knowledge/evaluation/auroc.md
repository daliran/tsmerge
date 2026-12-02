# AUROC

**In one sentence:** pick one real positive and one real negative at random; AUROC (area under the receiver operating characteristic curve) is the chance that the model gives the positive the higher score.

- **Builds on:** [Precision, recall and F1](precision-recall-f1.md).
- **Used by:**
  - [AUPRC (area under the precision-recall curve)](auprc.md)
  - [Anomaly detection in time series](../time-series/tasks/anomaly-detection.md)
  - [VUS (volume under the surface)](../time-series/evaluation/vus.md)
  - [Model selection](model-selection.md)

## Words used here

Each item has two numbers or labels attached, and they come from different places:

| Word | What it is | Where it comes from |
|---|---|---|
| **Real class** | the true answer: the item *is* a **positive** (what we are looking for, e.g. an anomaly) or a **negative** (e.g. a normal item) | the labels of the test data, known to us; the model never sees them |
| **Score** | a number the model computes for the item: the higher, the more the model thinks it is a positive, e.g. an anomaly score | the model's output |
| **Threshold** | a cut-off value we choose on the score scale | our choice, not the model's |
| **Call** | the model's yes-or-no answer: **called positive** if the score is at or above the threshold, **called negative** otherwise | the score compared with the threshold |

So the **real class** is the truth, the **score** is what the model measures, and the **call** depends on where we put the threshold. Comparing calls with real classes gives the hits and the mistakes: a **false alarm** is a real negative called positive ([precision, recall and F1](precision-recall-f1.md#positives-negatives-and-calls)).

AUROC uses only the **real classes** and the **scores**; it needs no threshold.

## The idea

Precision, recall and F1 need a [threshold](precision-recall-f1.md#the-threshold) to turn scores into calls, and change when it moves. AUROC judges the scores themselves, without any threshold.

It asks one question: **does the model score the positives above the negatives?** ([Fawcett, 2006][fawcett], Section 7)

| AUROC | Meaning |
|---|---|
| **1** | every positive scores above every negative: a perfect ranking |
| **0.5** | no better than random guessing |
| **below 0.5** | worse than random: the scores are mostly upside down |

In anomaly detection, for example, it is the chance that a random anomaly gets a higher anomaly score than a random normal item.

## A small example

Six test items. For each, we know its **real class** from the labels, and the model has given it a **score**:

| Item | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Real class (truth) | positive | negative | positive | positive | negative | negative |
| Score (from the model) | 0.9 | 0.8 | 0.7 | 0.4 | 0.3 | 0.2 |

A perfect model would give all three positives higher scores than all three negatives. This one almost does: the negative at 0.8 is placed above two positives.

AUROC measures "almost" by comparing the items **two at a time**: take one real positive and one real negative, and check whether the positive got the higher score. If it did, the pair is **won**; if not, **lost**.

There are $3 \times 3 = 9$ such pairs:

![Left: the six items on a line by score, from 0.2 to 0.9, colored by real class: negatives at 0.2, 0.3 and 0.8, positives at 0.4, 0.7 and 0.9. Right: a grid of the nine positive-negative pairs; the positive at 0.9 wins all three pairs; the positives at 0.7 and 0.4 win against the negatives at 0.3 and 0.2 but lose against the negative at 0.8; 7 of 9 pairs are won, so AUROC is 7/9, about 0.78](assets/auroc-pairs.png)

- **Left:** the items on the score line, colored by their real class. The negative at 0.8 sits among the positives.
- **Right:** every pair. The positive at 0.9 wins all three; the positives at 0.7 and 0.4 each lose one, against the negative at 0.8.

The positives win **7 of the 9 pairs**: **AUROC $= 7/9 \approx 0.78$**. Pick one positive and one negative at random, and there is a 78% chance the model scored the positive higher.

## The curve behind the name

The same number is the area under a curve, the ROC (receiver operating characteristic) curve. It shows what happens at every threshold, using two rates ([Fawcett, 2006][fawcett], Sections 2 and 3):

- **true positive rate** (the recall), $tp/(tp + fn)$: of the real positives, how many are called positive;
- **false positive rate**, $fp/(fp + tn)$: of the real negatives, how many are called positive by mistake.

To draw it, set the **threshold** at each score in turn, from the highest down. At each threshold, the items scoring at or above it are **called positive**; compare those calls with the real classes, and compute the two rates ([Fawcett, 2006][fawcett], Sections 4 and 5):

| Threshold | Called positive | Real positives among them | Real negatives among them | True positive rate | False positive rate |
|---|---|---|---|---|---|
| above 0.9 | none | 0 | 0 | 0/3 | 0/3 |
| 0.9 | 0.9 | 1 | 0 | 1/3 | 0/3 |
| 0.8 | 0.9, 0.8 | 1 | 1 | 1/3 | 1/3 |
| 0.7 | 0.9, 0.8, 0.7 | 2 | 1 | 2/3 | 1/3 |
| 0.4 | 0.9 … 0.4 | 3 | 1 | 3/3 | 1/3 |
| 0.3 | 0.9 … 0.3 | 3 | 2 | 3/3 | 2/3 |
| 0.2 | all six | 3 | 3 | 3/3 | 3/3 |

Each row is one point of the curve: false positive rate across, true positive rate up. Lowering the threshold past a real positive moves the curve **up**; past a real negative, **right**.

![The ROC curve of the six scores: up at 0.9, right at 0.8, up at 0.7 and 0.4, right at 0.3 and 0.2; the shaded area is 0.78, above the diagonal of random guessing](assets/roc-example.png)

Reading it ([Fawcett, 2006][fawcett], Sections 3 and 3.1):

- **the top-left corner** $(0, 1)$ is perfect: every positive found, no false alarm;
- **the diagonal** is random guessing, with an area of 0.5;
- **the closer the curve hugs the top-left corner,** the larger the area, and the better the ranking.

The shaded area is the same $7/9$ as the count of pairs ([Fawcett, 2006][fawcett], Section 7). A tie between a positive and a negative counts as half a pair, and draws a diagonal step.

## What it ignores

- **The threshold:** AUROC says how well the scores rank, not how well any one threshold works.
- **The actual score values:** only their order matters ([Fawcett, 2006][fawcett], Section 4.1). Doubling every score changes nothing, and the scores need not be probabilities.
- **How rare the positives are:** each rate divides by one class only, so adding more negatives leaves the curve unchanged ([Fawcett, 2006][fawcett], Section 4.2).

The last point is the catch. When positives are rare, a false positive rate of 1% can still mean more false alarms than real finds, and the ROC curve won't show it: on imbalanced data it "can be deceptive" ([Saito & Rehmsmeier, 2015][saito]). [AUPRC (area under the precision-recall curve)](auprc.md) shows it.

AUROC is a common measure in anomaly detection; [cao2023anomaly](../../literature/cao2023anomaly.md), for example, reports it averaged over three runs (p. 6).

## Key points

- **AUROC** is the chance that a random positive scores above a random negative: 1 is perfect, 0.5 is random.
- It is the area under the **ROC curve**: true positive rate against false positive rate, one point per threshold.
- It needs **no threshold** and looks only at the **order** of the scores.
- It **ignores how rare the positives are**, so it can look good while most alarms are false; check [AUPRC](auprc.md) too.

## Sources

- Fawcett, T. (2006), [An introduction to ROC analysis][fawcett], *Pattern Recognition Letters* 27(8), 861–874: the rates (Section 2), ROC space and random guessing (Sections 3 and 3.1), building the curve and ties (Sections 4 and 5), relative scores (Section 4.1), class skew (Section 4.2), the area and its probability meaning (Section 7). Read on 2026-11-18.
- Saito, T., & Rehmsmeier, M. (2015), [The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets][saito], *PLOS ONE* 10(3), e0118432: ROC plots on imbalanced data (abstract). Read on 2026-11-18.
- [cao2023anomaly](../../literature/cao2023anomaly.md): AUROC as the measure of an anomaly detection paper (p. 6).

[fawcett]: https://doi.org/10.1016/j.patrec.2005.10.010
[saito]: https://doi.org/10.1371/journal.pone.0118432
