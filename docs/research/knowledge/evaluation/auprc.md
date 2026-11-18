# AUPRC

**In one sentence:** AUPRC (area under the precision-recall curve) judges a score over every threshold by how precise its alarms are at each level of recall, so, unlike AUROC (area under the receiver operating characteristic curve), it shows when most alarms are false because positives are rare.

- **Builds on:** [Precision, recall and F1](precision-recall-f1.md), [AUROC](auroc.md).
- **Used by:**
  - [Anomaly detection in time series](../time-series/tasks/anomaly-detection.md)
  - [VUS](../time-series/evaluation/vus.md)

## The precision-recall curve

The precision-recall curve "shows precision values for corresponding sensitivity (recall) values" ([Saito & Rehmsmeier, 2015][saito]): one point per [threshold](precision-recall-f1.md#the-threshold), built like the [ROC (receiver operating characteristic) curve](auroc.md#building-the-curve), by lowering the threshold one score at a time.

- **Recall**, $tp/(tp + fn)$, on the horizontal axis: of the real positives, how many were found.
- **Precision**, $tp/(tp + fp)$, on the vertical axis: of the alarms raised, how many were real.

Neither formula uses the true negatives, $tn$: the curve looks only at the positives and at the alarms.

### The same small example

The six scores of the [AUROC example](auroc.md#a-small-example), three positives and three negatives:

| Threshold passes | 0.9 | 0.8 | 0.7 | 0.4 |
|---|---|---|---|---|
| Real class | positive | negative | positive | positive |
| Recall | 1/3 | 1/3 | 2/3 | 1 |
| Precision | 1 | 1/2 | 2/3 | 3/4 |

Once recall reaches 1, at 0.4, lowering the threshold further only adds false alarms.

## The baseline moves with the share of positives

On the ROC curve, random guessing is always the diagonal. On the precision-recall curve it is a horizontal line at the **share of positives**, $P/(P + N)$, with $P$ positives and $N$ negatives ([Saito & Rehmsmeier, 2015][saito]):

- with as many positives as negatives, the line is at 0.5;
- with one positive for every ten negatives, it's at 0.09 ([Saito & Rehmsmeier, 2015][saito]).

A random model raises alarms that are real only as often as positives occur, at any recall.

So the area under the curve changes with the share of positives too: for a random model it is 0.5 "only for balanced class distributions, whereas it is P / (P + N) for the general case" ([Saito & Rehmsmeier, 2015][saito]).

Two consequences:

- **Read AUPRC against its baseline:** 0.3 is poor with half the items positive, and far above random with 1% positive.
- **Compare AUPRC values only on the same data:** a different share of positives moves the number, even when the model ranks the items just as well.

## Why it says more when positives are rare

Precision mixes the two classes, so it changes when their proportion does; recall and the false positive rate do not ([Fawcett, 2006][fawcett], Section 4.2).

A worked case: 10 positives among 1,000 negatives, and a threshold that finds all 10 positives with 10 false alarms.

- **On the ROC curve:** recall is 1 and the false positive rate is $10/1000 = 0.01$, a point almost in the perfect corner.
- **On the precision-recall curve:** precision is $10/20 = 0.5$, half the alarms are false.

The same model, scored on data with ten times more negatives, keeps the same ROC curve while its precision-recall curve drops ([Fawcett, 2006][fawcett], Section 4.2, Figure 5). The figure shows this on synthetic scores:

![The same model on balanced data and with ten times as many negatives: the ROC curves are the same, AUROC 0.87 for both; the precision-recall curves differ, average precision 0.87 against 0.50, above baselines of 0.50 and 0.09](assets/roc-pr-imbalance.png)

On imbalanced data, the reading of ROC plots "can be deceptive", and the study recommends precision-recall plots "as the most informative visual analysis tool" ([Saito & Rehmsmeier, 2015][saito]).

## Computing the area

The usual way to compute it is **average precision** (AP): the precision at each threshold, weighted by how much recall it adds ([scikit-learn, `average_precision_score`][sk-ap]):

$$\text{AP} = \sum_n (R_n - R_{n-1})\, P_n$$

with $P_n$ and $R_n$ the precision and recall at the $n$-th threshold.

In the example, recall rises by $1/3$ three times, at precisions 1, 2/3 and 3/4:

$$\text{AP} = \tfrac{1}{3} \cdot 1 + \tfrac{1}{3} \cdot \tfrac{2}{3} + \tfrac{1}{3} \cdot \tfrac{3}{4} \approx 0.81$$

against a baseline of $3/6 = 0.5$.

**Not by joining the points with straight lines:** unlike on the ROC curve, straight lines between precision-recall points (the trapezoidal rule) "can be too optimistic" ([scikit-learn, `average_precision_score`][sk-ap]); "ROC analysis uses linear and PRC analysis uses non-linear interpolation" ([Saito & Rehmsmeier, 2015][saito]). Different ways of computing the area give different numbers, so results are comparable only when computed the same way.

**Only the order of the scores matters,** as for AUROC: both curves depend only on which items sit above each threshold. One consequence: tiny score differences that change the order can move the result. A recent anomaly detection paper warns that a measure derived from AUPRC, "like its parent AUC-PR, only cares about the relative ranking of the scores rather than their actual values", so score differences of order $10^{-5}$ gave one model "a significantly higher" score ([anon2026when](../../literature/anon2026when.md), p. 21).

## AUROC or AUPRC

| | [AUROC](auroc.md) | AUPRC |
|---|---|---|
| Axes | true positive rate against false positive rate | precision against recall |
| Random guessing | 0.5, always | the share of positives |
| Changes with the share of positives | no | yes |
| Uses the true negatives | yes | no |
| Shows | how well the scores rank positives above negatives | how trustworthy the alarms are |

When positives are rare, as anomalies are, the two can tell different stories: a high AUROC with an AUPRC close to its baseline means the scores rank well, but most alarms are false.

## Key points

- The **precision-recall curve** plots precision against recall, one point per threshold; it never uses the true negatives.
- **AUPRC** is its area, usually computed as **average precision**, $\sum_n (R_n - R_{n-1}) P_n$, not with straight lines between points.
- Random guessing scores the **share of positives**, not 0.5: read AUPRC against that baseline, and compare values only on the same data.
- When positives are rare it shows what AUROC hides: **how many alarms are false**.

## Sources

- Saito, T., & Rehmsmeier, M. (2015), [The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets][saito], *PLOS ONE* 10(3), e0118432: the curve, its moving baseline and the area of a random model, interpolation, the recommendation for imbalanced data. Read on 2026-11-18.
- Fawcett, T. (2006), [An introduction to ROC analysis][fawcett], *Pattern Recognition Letters* 27(8), 861–874: precision is sensitive to class skew, ROC curves are not (Section 4.2, Figure 5). Read on 2026-11-18.
- scikit-learn 1.9 documentation, [`average_precision_score`][sk-ap]: the average precision formula and why it doesn't interpolate linearly. Read on 2026-11-18.
- [anon2026when](../../literature/anon2026when.md): rank-based measures moved by tiny score differences (p. 21).

[saito]: https://doi.org/10.1371/journal.pone.0118432
[fawcett]: https://doi.org/10.1016/j.patrec.2005.10.010
[sk-ap]: https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html
