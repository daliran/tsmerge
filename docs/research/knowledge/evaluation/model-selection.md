# Model selection

**In one sentence:** every choice made by looking at data, from the learning rate to the anomaly threshold, is made on validation data and never on the test data, because a score used to pick the winner is optimistic, and more so the more candidates were tried.

- **Builds on:**
  - [Precision, recall and F1](precision-recall-f1.md)
  - [AUROC (area under the receiver operating characteristic curve)](auroc.md)
  - [AUPRC (area under the precision-recall curve)](auprc.md)
  - [Comparing results](comparing-results.md)
- **Used by:** [Model selection in time series](../time-series/evaluation/model-selection-in-time-series.md).

## Words used here

- **Configuration:** one complete set of choices, e.g. learning rate 0.001, 4 layers, 20 epochs. A **candidate** is one configuration under consideration.
- **Model selection:** choosing among candidates by how well they score on data.
- **Optimism** (also **selection bias**): the amount by which the winner's score overstates how it will do on new data.
- **Oracle:** a choice made with knowledge that wouldn't be available in use, e.g. the test labels.

## The idea

A teacher who writes the exam after watching which questions a class practiced has no idea how much the class learned. The exam only measures something if it is kept away from the practice.

Data play the same game. A score measures how a model does on new data only if nothing about the model was decided with that data. Each time a choice is made by looking at scores, the scores used for it stop being a fair measure, and a separate, untouched set of data is needed to measure the result.

## Three roles of data

| Role | Used for | Never used for |
|---|---|---|
| **Training** | fitting the model's weights | judging the model |
| **Validation** (also "development set") | comparing candidates and making every choice: hyperparameters, epoch, threshold | reporting the final score |
| **Test** | one final measurement of the chosen model | any choice, directly or indirectly |

- **Validation:** the validation set is used "to compare their performances and decide which one to take" ([Training, validation and test data sets][wiki-tvt]).
- **Test:** "the test data set is used to obtain the performance characteristics such as accuracy, sensitivity, specificity, F-measure", and it "should never be used for validating the training model or fine-tuning hyperparameters" ([Training, validation and test data sets][wiki-tvt]).
- **Why three, not two:** the validation score of the winner is itself optimistic: "Since this procedure can itself lead to some overfitting to the validation set, the performance of the selected network should be confirmed by measuring its performance on a third independent set of data called a test set" ([Training, validation and test data sets][wiki-tvt]).

## What counts as a choice

Anything decided by looking at scores on data is a choice, including ones that don't feel like "training":

| Choice | Example | Where it is explained |
|---|---|---|
| **Hyperparameters** | learning rate, weight decay, batch size | [training neural networks](../learning/training-neural-networks.md) |
| **Architecture** | number of layers, window length, model family | [comparing results](comparing-results.md#what-a-method-is) |
| **Checkpoint or epoch** | the epoch with the lowest validation loss (early stopping) | [training neural networks](../learning/training-neural-networks.md#early-stopping) |
| **Merging coefficient** | the scaling coefficient λ of task arithmetic | [task arithmetic](../learning/continual-learning/model-merging/task-arithmetic.md) |
| **Threshold** | the anomaly score above which an item is flagged | [below](#thresholds-in-anomaly-detection) |
| **Feature selection** | which features to keep | [Cawley & Talbot, 2010][cawley], p. 2080 |

The last row is a known trap: "feature selection prior to performance evaluation" causes an analogous selection bias ([Cawley & Talbot, 2010][cawley], p. 2080). The rule is to treat every choice as part of fitting: "model selection must be treated as an integral part of the model fitting process and performed afresh every time a model is fitted to a new sample of data" ([Cawley & Talbot, 2010][cawley], p. 2080).

## Why choosing on test is optimistic

A measured score is the true quality of a model plus some luck: which items happened to land in the test set. Among many candidates, the one with the highest measured score is likely to be one that got lucky. Report that score, and the luck is reported as quality.

The scikit-learn guide puts it this way: when settings are tuned on the test set, "the parameters can be tweaked until the estimator performs optimally. This way, knowledge about the test set can 'leak' into the model and evaluation metrics no longer report on generalization performance" ([scikit-learn, Cross-validation][sk-cv]).

Looking counts as choosing. Running on the test set, seeing a weak result, changing a setting and running again is selection on test, even if no search was ever run.

### A worked example

Five configurations, all equally good: each would score 0.80 accuracy on unlimited data. Each is scored once on the same test set of 200 items:

| Configuration | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Accuracy on the test set | 0.78 | 0.84 | 0.75 | 0.81 | **0.85** |
| Accuracy on a fresh test set | 0.805 | 0.84 | 0.80 | 0.745 | **0.81** |

- Picking the best by its test score gives configuration 5 and a reported **0.85**.
- On a fresh test set, the same model scores **0.81**: the 0.85 was mostly luck. All five are equally good, so any of them was as good a pick.
- With 200 items, the measured accuracy typically strays by about $\sqrt{0.8 \times 0.2 / 200} \approx 0.028$ from the true value (the standard error of a proportion), so a spread from 0.75 to 0.85 among five equal models is ordinary.

![Left: fifty configurations, all with true accuracy 0.80, scored on one test set of 200 items; their scores spread from about 0.75 to 0.865; the best, 0.865, scores 0.805 on a new test set. Right: the reported accuracy against the number of configurations tried, averaged over 4,000 repeats: picking and reporting on the same data rises from 0.800 with one configuration to 0.833 with 5, 0.843 with 10 and 0.868 with 100, whether the data are test or validation data; picking on validation and reporting on test stays at 0.800](assets/selection-optimism.png)

- **Left:** the same story with fifty configurations: the winner scores 0.865 on the test set used to pick it, and 0.805 on a new one.
- **Right, orange:** the more configurations are tried, the higher the reported score, although every configuration is equally good: 0.833 with 5, 0.843 with 10, 0.868 with 100. Picking on validation and reporting the validation score (dashed) is just as optimistic: that is why the validation score isn't the final number.
- **Right, blue:** pick on validation, report on test, and the reported score stays at the true 0.80, however many configurations were tried.

### How large it gets in practice

Cawley and Talbot measured the effect on thirteen benchmark datasets. They compared choosing the hyperparameters of a kernel classifier once on all the data and then cross-validating (external), with choosing them afresh inside each fold (internal) ([Cawley & Talbot, 2010][cawley], Section 5.3, p. 2102):

- the external protocol was optimistic on all thirteen datasets, e.g. an error rate of 26.3% instead of 27.5% on breast cancer, and 3.7% instead of 4.3% on thyroid (Table 8);
- in many cases the bias is "of similar magnitude to the typical difference observed between competitive learning algorithms", and in some "large enough to conceal even the true difference between even state-of-the-art and uncompetitive learning algorithms" (p. 2103);
- it appeared "even when the number of hyper-parameters is small (in this case only two)" (p. 2103).

The size depends on the data: it is "primarily dependent on the size of the dataset and the stability of the model" ([scikit-learn, Nested versus non-nested cross-validation][sk-nested]). Small test sets and many candidates make it worse; the figure above shows the second.

## Search strategies

Choosing needs candidates. The two basic ways to produce them:

| Strategy | How | Strength | Weakness |
|---|---|---|---|
| **Grid search** | a list of values per setting; try every combination | simple, covers each listed value | the number of trials is the product of the list lengths, so it "grows exponentially with the number of hyper-parameters" ([Bergstra & Bengio, 2012][bergstra], p. 282) |
| **Random search** | draw each setting at random from a range, for a fixed number of trials | "A budget can be chosen independent of the number of parameters and possible values" ([scikit-learn, Tuning the hyper-parameters][sk-grid]) | the trials don't cover the space evenly |

Why random search often wins: usually only a few settings matter. "for most data sets only a few of the hyper-parameters really matter, but that different hyper-parameters are important on different data sets" ([Bergstra & Bengio, 2012][bergstra], abstract). A grid spends its trials repeating the same few values of the setting that matters; random search tries a new value every time ([Bergstra & Bengio, 2012][bergstra], Figure 1, p. 284).

![Nine trials over two settings, of which only the first matters (the score is a bump around 0.62). Grid search tries the important setting at three values, 1/6, 1/2 and 5/6, and its best score is 0.49. Random search tries nine different values and its best score here is 0.99](assets/grid-vs-random.png)

- **Grid (left):** nine trials, but only three distinct values of the important setting; the best scores 0.49.
- **Random (right):** nine distinct values; in this draw the best scores 0.99. Over 10,000 repeated draws, random search's best averages 0.84 and beats the grid's 0.49 in 92% of them (computed by the figure's script).

In practice, random search "is able to find models that are as good or better within a small fraction of the computation time" than a grid over the same space ([Bergstra & Bengio, 2012][bergstra], abstract). The paper also proposes it as the baseline for smarter, adaptive search methods (abstract).

### How many trials

A simple rule for the budget: if the good configurations fill a share $v$ of the search space, the chance that at least one of $T$ random trials lands among them is ([Bergstra & Bengio, 2012][bergstra], Section 4, p. 296):

$$P = 1 - (1 - v)^T$$

- With $T = 60$: $1 - 0.99^{60} \approx 0.45$ for the best 1% of the space, and $1 - 0.95^{60} \approx 0.95$ for the best 5%.

The trade-off: more trials find better candidates, but cost more compute and make the winner's validation score more optimistic (the figure above). The optimism doesn't matter if the final number comes from the test set.

## Cross-validation

A single validation set has two weaknesses: it takes data away from training, and the choice "can depend on a particular random choice for the pair of (train, validation) sets" ([scikit-learn, Cross-validation][sk-cv]).

**k-fold cross-validation** reuses the data instead ([scikit-learn, Cross-validation][sk-cv]):

1. split the non-test data into $k$ parts (folds);
2. for each fold: train on the other $k - 1$, score on this one;
3. the candidate's score is the average of the $k$ scores.

"A test set should still be held out for final evaluation, but the validation set is no longer needed when doing CV [cross-validation]" ([scikit-learn, Cross-validation][sk-cv]).

**Cost:** 10 candidates with 5 folds means 50 trainings, plus one final training of the winner on all the non-test data.

Folds drawn at random assume the items are interchangeable. For data ordered in time they aren't: see [model selection in time series](../time-series/evaluation/model-selection-in-time-series.md).

### Nested cross-validation

Sometimes the question isn't "which configuration?" but "how good is this whole procedure, search included?", e.g. when the data are too few to spare a test set, or when two learning methods, each with its own tuning, are compared. Cawley and Talbot argue that "we should instead compare learning algorithm/model selection procedure combinations", which needs "more rigorous and computationally intensive protocols", such as nested cross-validation ([Cawley & Talbot, 2010][cawley], p. 2080).

Nested cross-validation runs two loops ([scikit-learn, Nested versus non-nested cross-validation][sk-nested]):

- **inner loop:** on the training part only, cross-validate every candidate and pick one;
- **outer loop:** score the picked candidate on a fold the inner loop never saw; average over the outer folds.

![Five outer splits, each holding out a different fold as test. For outer split 1, its training part (folds 2 to 5) is split again into four inner splits, each holding out a different fold as validation. The steps: run the inner loop on the outer training part only, retrain the winner on that whole part, score it on the outer test fold; report the average of the five outer scores](assets/nested-cv.png)

- The outer test fold plays the role of the test set: no choice ever sees it.
- The inner loop may pick a different configuration in each outer split. That is expected: the score describes the procedure, "the generalization error of the underlying model and its (hyper)parameter search" ([scikit-learn, Nested versus non-nested cross-validation][sk-nested]).
- **Cost:** 5 outer folds × 4 inner folds × 10 candidates is 200 trainings, plus 5 retrainings of the winners.

## Thresholds in anomaly detection

An anomaly detector gives each item a score; a **threshold** turns the score into a call, anomalous or normal ([anomaly detection](../anomaly-detection/anomaly-detection.md#how-it-works-in-general)). Precision, recall and F1 depend on it ([precision, recall and F1](precision-recall-f1.md#the-threshold)), so the threshold is a choice like any other, and the rules above apply to it.

| Rule | Needs | How |
|---|---|---|
| **Best F1 on labeled validation data** | validation data with labeled anomalies | try every threshold on the validation scores, keep the one with the highest F1 (or a target precision or recall) |
| **Percentile of normal scores** | validation data known to be normal | $t = \text{percentile}(s_{\text{normal}}, 100 - q)$: about $q$% of normal items like those will be flagged |
| **Assumed contamination** | a guess $c$ of the share of anomalies | $t = \text{percentile}(s, 100 - c)$ on the training or validation scores: the top $c$% of them are flagged |
| **Best F1 on the test set** | the test labels | an oracle: not a valid choice |

- **Assumed contamination** is how scikit-learn's isolation forest sets its threshold when `contamination` is given as a number (with the default, `'auto'`, "the threshold is determined as in the original paper"): `contamination` is "the amount of contamination of the data set, i.e. the proportion of outliers in the data set. Used when fitting to define the threshold on the scores of the samples"; the offset is set "in such a way we obtain the expected number of outliers (samples with decision function < 0) in training" ([scikit-learn, IsolationForest][sk-iforest]). The rule is only as good as the guess.
- **The oracle** is common in papers: one study tuned every threshold to "those that yielded the best score" ([kim2022towards](../../literature/kim2022towards.md), p. 6; on the test set, as the literature note reads it), and notes that methods "set the threshold after investigating the test dataset or simply use the optimal threshold that yields the best F1" (p. 7). It is selection on test, so it is optimistic.

![Left: the test scores of 4,900 normal items and 100 anomalies, overlapping between about 1 and 3, with four threshold lines. Right: the F1 on the test set for every threshold, peaking near 0.69; the four rules land at 0.59 (99th percentile of normal validation scores, threshold 2.23), 0.61 (assumed contamination of 2%, threshold 2.40), 0.64 (best F1 on labeled validation data, threshold 2.58) and 0.69 (best F1 on the test set, the oracle, threshold 2.77)](assets/threshold-rules.png)

- **The four rules land close together** here, between 0.59 and 0.69, because validation and test data come from the same source and the contamination guess is right.
- **The oracle is the highest by construction:** it is the top of the curve it is scored on.
- **A wrong guess costs more:** with the same scores, assuming 0.5% contamination gives an F1 of 0.50, and 5% gives 0.45 (computed by the figure's script).
- **The oracle's optimism:** over 300 repeats, the best threshold on one test set averaged an F1 of 0.606 there, and 0.582 on a fresh test set (computed by the figure's script).

**The alternative:** measures that need no threshold, [AUROC](auroc.md) and [AUPRC](auprc.md), judge the scores over every threshold at once, so nothing has to be chosen; the same paper suggests them for this reason ([kim2022towards](../../literature/kim2022towards.md), p. 7). They judge the ranking, not the calls a deployed detector would make with its threshold ([AUROC](auroc.md#what-it-ignores)), so a validated threshold is still needed in use.

### Choosing a detector without labels

Every rule above that compares candidates needs labeled anomalies in the validation data, and these are often missing. The natural label-free signal is the error the detector already computes, e.g. its reconstruction error on validation data: lower error, better model? The evidence says it isn't reliable:

- **A model can rebuild anomalies too:** sometimes an autoencoder can "'generalize' so well that it can also reconstruct the abnormal inputs well", so their error stays low and they are missed ([Gong et al., 2019][gong], Section 1).
- **Label-free methods measured:** in a study of 39 outlier-detection datasets and 297 candidate models, none of the existing stand-alone label-free selection methods "is significantly different from random model selection" ([Ma et al., 2021][ma], Section 5.3).

It remains an open problem. A practical consequence (this doc's reasoning, not a sourced result): treat a label-free choice as an assumption, and when a few labeled anomalies exist, check the choice against them.

## Reporting fairly

- **Say where each choice was made:** which data set the hyperparameters, the epoch, the threshold.
- **Label anything chosen on test.** To compare with papers that report an oracle threshold, report it under its name, e.g. "best F1 on test (oracle threshold)", next to the number obtained with a validated threshold. Never rank an oracle number against a validated one.
- **Give every method the same chance.** Biased protocols don't just raise every score: "combinations that are more prone to over-fitting in model selection are favored by biased protocols" ([Cawley & Talbot, 2010][cawley], p. 2095). The same search space size and number of trials for every method keep the comparison fair.
- **Report how many configurations were tried,** since the optimism of a validation score grows with it.
- **Repeat over seeds,** as for any comparison ([comparing results](comparing-results.md)).

## Key points

- **Three roles:** training fits the weights, validation makes every choice, the test set measures the final model once.
- **A choice** is anything decided by looking at scores: hyperparameters, architecture, epoch, merging coefficient, threshold, feature selection.
- **The winner's score is optimistic** on the data used to pick it, the more so the more candidates were tried: the best of 100 equal configurations reported 0.868 for a true 0.80.
- **Random search** beats a grid for the same budget when only a few settings matter; $1 - (1 - v)^T$ gives the chance of hitting the best share $v$ in $T$ trials.
- **Cross-validation** averages over folds; **nested cross-validation** scores the whole procedure, search included.
- **Anomaly thresholds** come from labeled validation data, a percentile of normal scores, or an assumed contamination rate; the best F1 on test is an oracle. Threshold-free AUROC and AUPRC avoid the choice. Choosing a detector without labels is unreliable: in one large study, no stand-alone label-free method differed significantly from random selection.
- **Report** where each choice was made, and label anything chosen on test.

## Sources

- Cawley, G. C., & Talbot, N. L. C. (2010), [On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation][cawley], *Journal of Machine Learning Research* 11, 2079–2107: selection as part of fitting, feature selection bias, comparing algorithm and selection combinations, nested cross-validation (p. 2080), biased protocols favoring some combinations (p. 2095), the external and internal protocols and their bias (Section 5.3, Table 8, pp. 2102–2103). Read on 2026-12-02.
- Bergstra, J., & Bengio, Y. (2012), [Random Search for Hyper-Parameter Optimization][bergstra], *Journal of Machine Learning Research* 13, 281–305: grid size and the curse of dimensionality (p. 282), grid and random trials with low effective dimensionality (Figure 1, p. 284), the chance of hitting a target (Section 4, p. 296), few settings matter and random search's efficiency (abstract). Read on 2026-12-02.
- [Training, validation, and test data sets (Wikipedia)][wiki-tvt]: the three roles, and why the selected model is confirmed on a third set. Read on 2026-12-02.
- scikit-learn 1.9.1 documentation, read on 2026-12-02:
  - [Cross-validation: evaluating estimator performance][sk-cv]: overfitting on the test set, the validation set, k-fold cross-validation;
  - [Nested versus non-nested cross-validation][sk-nested]: what nested cross-validation estimates, and what the bias depends on;
  - [Tuning the hyper-parameters of an estimator][sk-grid]: grid and randomized search, budgets;
  - [IsolationForest][sk-iforest]: the `contamination` parameter and the threshold it sets.
- Gong, D., et al. (2019), [Memorizing Normality to Detect Anomaly: Memory-augmented Deep Autoencoder for Unsupervised Anomaly Detection][gong], ICCV (International Conference on Computer Vision) 2019, arXiv:1904.02639 (v2): autoencoders that reconstruct anomalies well (Section 1). Read on 2026-12-02.
- Ma, M. Q., Zhao, Y., Zhang, X., & Akoglu, L. (2021), [A Large-scale Study on Unsupervised Outlier Model Selection: Do Internal Strategies Suffice?][ma], arXiv:2104.01422 (v2): label-free selection no better than random (Section 5.3). Read on 2026-12-02.
- [kim2022towards](../../literature/kim2022towards.md): thresholds chosen as the best score on test (p. 6), how common that is, and threshold-free measures as the alternative (p. 7).
- The figures are computed by [assets/make_figures.py](assets/make_figures.py) on synthetic data.

[cawley]: https://jmlr.org/papers/v11/cawley10a.html
[bergstra]: https://jmlr.org/papers/v13/bergstra12a.html
[wiki-tvt]: https://en.wikipedia.org/wiki/Training,_validation,_and_test_data_sets
[sk-cv]: https://scikit-learn.org/stable/modules/cross_validation.html
[sk-nested]: https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html
[sk-grid]: https://scikit-learn.org/stable/modules/grid_search.html
[sk-iforest]: https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html
[gong]: https://arxiv.org/abs/1904.02639
[ma]: https://arxiv.org/abs/2104.01422
