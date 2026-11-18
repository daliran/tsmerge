# AUROC

**In one sentence:** AUROC (area under the receiver operating characteristic curve) judges a score over every threshold at once: it is the chance that a random positive scores above a random negative.

- **Builds on:** [Precision, recall and F1](precision-recall-f1.md).
- **Used by:**
  - [AUPRC](auprc.md)
  - [Anomaly detection in time series](../time-series/tasks/anomaly-detection.md)
  - [VUS](../time-series/evaluation/vus.md)

## Why a curve

Precision, recall and F1 describe one [threshold](precision-recall-f1.md#the-threshold), not the model. The ROC (receiver operating characteristic) curve shows every threshold at once.

It plots two rates against each other ([Fawcett, 2006][fawcett], Sections 2 and 3):

| Rate | Formula | Question it answers |
|---|---|---|
| **True positive rate** (recall) | $\dfrac{tp}{tp + fn}$ | of the real positives, how many were called positive? |
| **False positive rate** | $\dfrac{fp}{fp + tn}$ | of the real negatives, how many were called positive by mistake? |

The true positive rate goes on the vertical axis, the false positive rate on the horizontal one.

## Building the curve

Sort the items by score, highest first, then lower the threshold one score at a time ([Fawcett, 2006][fawcett], Sections 4 and 5):

- with the threshold above every score, nothing is called positive: the point $(0, 0)$;
- each time it passes a positive, the curve steps **up**;
- each time it passes a negative, the curve steps **right**;
- with the threshold below every score, everything is called positive: the point $(1, 1)$.

On a finite set of items the curve is a staircase. When a positive and a negative have the same score, they are passed together and the curve takes one diagonal step ([Fawcett, 2006][fawcett], Section 5).

### A small example

Six items, three positives and three negatives:

| Score | 0.9 | 0.8 | 0.7 | 0.4 | 0.3 | 0.2 |
|---|---|---|---|---|---|---|
| Real class | positive | negative | positive | positive | negative | negative |

![The ROC curve of the six scores: up at 0.9, right at 0.8, up at 0.7 and 0.4, right at 0.3 and 0.2; the shaded area is 0.78, above the diagonal of random guessing](assets/roc-example.png)

The model ranks most positives above most negatives, but not all: the negative at 0.8 sits above two positives.

## Reading the curve

A few points and lines have a fixed meaning ([Fawcett, 2006][fawcett], Sections 3 and 3.1):

- **$(0, 1)$, the top-left corner:** perfect classification, every positive found and no false alarm;
- **the diagonal $y = x$:** random guessing; a model that calls "positive" at random finds that same share of the positives and of the negatives;
- **below the diagonal:** worse than random; reversing every call would move the point above it.

The closer the curve hugs the top-left corner, the better the scores separate the two classes.

## The area under the curve

**AUROC** is the area under the ROC curve. It is a share of the unit square, so it lies between 0 and 1; random guessing, the diagonal, gives 0.5 ([Fawcett, 2006][fawcett], Section 7).

The area has a direct meaning: it "is equivalent to the probability that the classifier will rank a randomly chosen positive instance higher than a randomly chosen negative instance", the same quantity as the Wilcoxon test of ranks ([Fawcett, 2006][fawcett], Section 7).

In the example, take every positive-negative pair, $3 \times 3 = 9$ pairs, and count those where the positive scores higher:

- the positive at 0.9 beats all three negatives: 3;
- the positive at 0.7 beats 0.3 and 0.2: 2;
- the positive at 0.4 beats 0.3 and 0.2: 2.

That's $7$ of $9$ pairs: AUROC $= 7/9 \approx 0.78$, the shaded area in the figure.

With a tie, a pair counts as half: that's the diagonal step.

## What it measures, and what it doesn't

- **No threshold:** it judges the scores, not one choice of threshold.
- **Only the order matters:** the curve "shows the ability of the classifier to rank the positive instances relative to the negative instances" ([Fawcett, 2006][fawcett], Section 4.1). Any change of the scores that keeps their order, such as doubling them, leaves AUROC unchanged; the scores need not be probabilities.
- **It doesn't change with the share of positives:** both rates divide by one class only, so "if the proportion of positive to negative instances changes in a test set, the ROC curves will not change" ([Fawcett, 2006][fawcett], Section 4.2).
- **One number hides where curves cross:** a model with a higher AUROC can still be worse in one region of the curve, e.g. at the low false positive rates that matter most when false alarms are costly ([Fawcett, 2006][fawcett], Section 7).

That third point is a strength and a weakness. When positives are rare, a small false positive rate can still mean many more false alarms than real finds, and the ROC curve doesn't show it. The visual reading of ROC plots on imbalanced data "can be deceptive" ([Saito & Rehmsmeier, 2015][saito]); [AUPRC (area under the precision-recall curve)](auprc.md) is the measure that shows it.

![The same model on balanced data and with ten times as many negatives: the two ROC curves are the same, AUROC 0.87 for both; the precision-recall curves differ](assets/roc-pr-imbalance.png)

In anomaly detection, AUROC is a common threshold-free measure: [cao2023anomaly](../../literature/cao2023anomaly.md), for example, reports AUROC averaged over three independent runs (p. 6).

## Key points

- The **ROC curve** plots the true positive rate (recall) against the false positive rate, one point per threshold.
- **AUROC** is its area: the chance that a random positive scores above a random negative. 1 is perfect, 0.5 is random guessing.
- It needs **no threshold** and depends only on the **order** of the scores.
- It **ignores the share of positives**: useful to compare models, but it can look good while most alarms are false when positives are rare; see [AUPRC](auprc.md).

## Sources

- Fawcett, T. (2006), [An introduction to ROC analysis][fawcett], *Pattern Recognition Letters* 27(8), 861–874: the rates (Section 2), ROC space and random guessing (Sections 3 and 3.1), building the curve and ties (Sections 4 and 5), relative scores (Section 4.1), class skew (Section 4.2), the area and its probability meaning (Section 7). Read on 2026-11-18.
- Saito, T., & Rehmsmeier, M. (2015), [The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets][saito], *PLOS ONE* 10(3), e0118432: ROC plots on imbalanced data (abstract). Read on 2026-11-18.
- [cao2023anomaly](../../literature/cao2023anomaly.md): AUROC as the measure of an anomaly detection paper (p. 6).

[fawcett]: https://doi.org/10.1016/j.patrec.2005.10.010
[saito]: https://doi.org/10.1371/journal.pone.0118432
