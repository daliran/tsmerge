# AUPRC

**In one sentence:** AUPRC (area under the precision-recall curve) asks how many of the model's alarms are real while it finds more and more of the positives; unlike AUROC (area under the receiver operating characteristic curve), it drops when most alarms are false.

- **Builds on:** [Precision, recall and F1](precision-recall-f1.md), [AUROC](auroc.md).
- **Used by:**
  - [Anomaly detection in time series](../time-series/tasks/anomaly-detection.md)
  - [VUS (volume under the surface)](../time-series/evaluation/vus.md)
  - [Model selection](model-selection.md)

## Words used here

As in [precision, recall and F1](precision-recall-f1.md#positives-negatives-and-calls):

- a **positive** is an item that is what we are looking for, e.g. an anomaly; a **negative** is one that isn't, e.g. a normal item. The words say nothing about good or bad;
- the model gives each item a **score**: higher means "more likely a positive", e.g. a higher anomaly score;
- an **alarm** is an item the model calls positive, because its score is above the **threshold**; it is real if the item is a real positive, false if it is a real negative.

## The idea

Lower the [threshold](precision-recall-f1.md#the-threshold) one score at a time, as for the [ROC curve](auroc.md#the-curve-behind-the-name), and at each step note two numbers ([Saito & Rehmsmeier, 2015][saito]):

- **recall:** of the real positives, how many have been found so far;
- **precision:** of the alarms raised so far, how many are real.

Plotting precision against recall gives the **precision-recall curve**; AUPRC is the area under it. A good model keeps precision high while recall climbs: it finds the positives without raising many false alarms.

Neither number uses the true negatives: the curve looks only at the positives and at the alarms.

## A small example

The six scores of the [AUROC example](auroc.md#a-small-example), three positives and three negatives. Lowering the threshold past each of the top four scores:

| Threshold passes | 0.9 | 0.8 | 0.7 | 0.4 |
|---|---|---|---|---|
| Real class | positive | negative | positive | positive |
| Recall | 1/3 | 1/3 | 2/3 | 1 |
| Precision | 1 | 1/2 | 2/3 | 3/4 |

After 0.4 every positive has been found; going lower only adds false alarms.

**The area** is usually computed as **average precision** (AP): the precision at each step where recall rises, weighted by how much it rises ([scikit-learn, `average_precision_score`][sk-ap]):

$$\text{AP} = \sum_n (R_n - R_{n-1})\, P_n$$

with $P_n$ and $R_n$ the precision and recall at the $n$-th threshold. Here recall rises by $1/3$ three times, at precisions 1, 2/3 and 3/4:

$$\text{AP} = \tfrac{1}{3} \cdot 1 + \tfrac{1}{3} \cdot \tfrac{2}{3} + \tfrac{1}{3} \cdot \tfrac{3}{4} \approx 0.81$$

![The six-score example in precision-recall space: points at recall 1/3 with precision 1 and 1/2, at 2/3 with 2/3, and at 1 with 3/4, 3/5 and 1/2, each labeled by its threshold; three shaded rectangles of width 1/3 and heights 1, 0.67 and 0.75 make up the average precision, about 0.81; a dashed line at 0.5 marks random guessing](assets/auprc-example.png)

Each point is one threshold (its label). Average precision adds up three rectangles: each time recall rises by 1/3, the precision reached there counts for that width. The points are not joined by straight lines: that would make the area larger than what the model achieves (see [two cautions](#two-cautions)). The dashed line is random guessing, at the share of positives, 3/6.

## Random guessing scores the share of positives

For AUROC, random guessing always scores 0.5. For AUPRC it scores the **share of positives** in the data, $P/(P + N)$, with $P$ positives and $N$ negatives ([Saito & Rehmsmeier, 2015][saito]):

- half the items positive: random scores 0.5;
- one positive per ten negatives: random scores 0.09;
- 1% positives: random scores 0.01.

The reason: a random alarm is real only as often as positives occur.

So:

- **Read AUPRC against that baseline:** 0.3 is poor when half the items are positive, and very good when 1% are. In the example, 0.81 compares with a baseline of $3/6 = 0.5$.
- **Compare AUPRC values only on the same data:** a different share of positives moves the number, even for a model that ranks just as well.

## Why it matters when positives are rare

Take 10 positives among 1,000 negatives, and a threshold that finds all 10 positives along with 10 false alarms:

- **ROC curve:** true positive rate 1, false positive rate $10/1000 = 0.01$. The point is almost in the perfect corner.
- **Precision-recall curve:** precision $10/20 = 0.5$. Half the alarms are false.

AUROC sees 10 false alarms out of 1,000 negatives, a small share. AUPRC sees 10 false alarms out of 20, a large one. Precision mixes the two classes, so it reacts when negatives outnumber positives; the ROC rates don't ([Fawcett, 2006][fawcett], Section 4.2).

![The same model on balanced data and with ten times as many negatives: the ROC curves are the same, AUROC 0.87 for both; the precision-recall curves differ, average precision 0.87 against 0.50, above baselines of 0.50 and 0.09](assets/roc-pr-imbalance.png)

The figure scores the same model twice: on balanced data, and with ten times as many negatives. AUROC stays at 0.87. AUPRC drops from 0.87 to 0.50, still well above its new baseline of 0.09. That's why, on imbalanced data, precision-recall plots are recommended as "the most informative visual analysis tool" ([Saito & Rehmsmeier, 2015][saito]).

## AUROC or AUPRC

| | [AUROC](auroc.md) | AUPRC |
|---|---|---|
| Question | does the model rank positives above negatives? | are the alarms real? |
| Random guessing | 0.5, always | the share of positives |
| Changes with how rare the positives are | no | yes |

When positives are rare, as anomalies are, the two can disagree: a high AUROC with an AUPRC near its baseline means the scores rank well, but most alarms are false.

## Two cautions

- **How the area is computed matters.** Joining the points with straight lines (the trapezoidal rule) "can be too optimistic" ([scikit-learn, `average_precision_score`][sk-ap]); average precision avoids it. Different tools give different numbers, so compare values computed the same way.
- **Only the order of the scores matters,** as for AUROC. So tiny score differences that reorder items can move the result: in one anomaly detection study, differences of about $10^{-5}$ gave a model "a significantly higher" score on a measure derived from AUPRC ([anon2026when](../../literature/anon2026when.md), p. 21).

## Key points

- The **precision-recall curve** plots precision (are the alarms real?) against recall (are the positives found?), one point per threshold.
- **AUPRC** is its area, usually computed as **average precision**.
- Random guessing scores the **share of positives**, not 0.5: read AUPRC against that baseline, and compare values only on the same data.
- When positives are rare, it shows what AUROC hides: **how many alarms are false**.

## Sources

- Saito, T., & Rehmsmeier, M. (2015), [The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets][saito], *PLOS ONE* 10(3), e0118432: the curve, its baseline and the area of a random model, the recommendation for imbalanced data. Read on 2026-11-18.
- Fawcett, T. (2006), [An introduction to ROC analysis][fawcett], *Pattern Recognition Letters* 27(8), 861–874: precision is sensitive to class skew, ROC curves are not (Section 4.2). Read on 2026-11-18.
- scikit-learn 1.9 documentation, [`average_precision_score`][sk-ap]: the average precision formula and why it doesn't use straight lines. Read on 2026-11-18.
- [anon2026when](../../literature/anon2026when.md): rank-based measures moved by tiny score differences (p. 21).

[saito]: https://doi.org/10.1371/journal.pone.0118432
[fawcett]: https://doi.org/10.1016/j.patrec.2005.10.010
[sk-ap]: https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html
