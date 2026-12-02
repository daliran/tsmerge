# Assets of the evaluation docs

The pictures shown in the evaluation docs of this folder. They are synthetic and illustrative.

- **Plots** are drawn by [make_figures.py](make_figures.py) (how to run it: [the knowledge README](../../README.md#figures)).
- **The diagrams** are rendered from their Mermaid sources with `scripts/render_diagrams.sh` ([how diagrams are made](../../../../engineering/assets/README.md)); `rendered.sha256` records each source's hash at its last render.

| Figure | What it shows | Shown in |
|---|---|---|
| four-cases.png | Forty items, ten real positives and thirty real negatives, with a box around the twelve called positive; the four counts, precision, recall, F1 and accuracy computed from them | [precision-recall-f1.md](../precision-recall-f1.md) |
| threshold-tradeoff.png | The overlapping scores of two classes split by a threshold, and precision, recall and F1 as the threshold moves | [precision-recall-f1.md](../precision-recall-f1.md) |
| auroc-pairs.png | The six items of the AUROC (area under the receiver operating characteristic curve) example on a score line, colored by real class, and the grid of their nine positive-negative pairs: 7 won, 2 lost, so AUROC is 7/9 | [auroc.md](../auroc.md) |
| auprc-example.png | The precision-recall points of the six-score example, average precision as three rectangles (about 0.81), and the random-guessing line at 0.5 | [auprc.md](../auprc.md) |
| mae-vs-rmse.png | Two sets of ten errors with the same MAE (mean absolute error), 1: spread evenly, RMSE (root mean squared error) 1; or one big miss, RMSE 3.16 | [regression-errors.md](../regression-errors.md) |
| mape-problems.png | The MAPE (mean absolute percentage error) near zero (the same error of 1 from 1% to 200%) and its asymmetry (33% when the forecast is too low, 100% when too high) | [regression-errors.md](../regression-errors.md) |
| mase-example.png | MASE (mean absolute scaled error) on a rhythmic series: the naive forecast's average error on the training data (0.86), the model's on new data (0.38), MASE 0.44 | [regression-errors.md](../regression-errors.md) |
| roc-example.png | The ROC (receiver operating characteristic) curve of six scores, three positives and three negatives, built by lowering the threshold one score at a time; its area is 7/9 | [auroc.md](../auroc.md) |
| roc-pr-imbalance.png | The same model scored on balanced data and with ten times as many negatives: the ROC curves are the same, the precision-recall curves and their areas are not | [auprc.md](../auprc.md) |
| evaluation-map.mmd, evaluation-map.png | The map of the measures: what the model outputs (a call, a score, a number) and the goal lead to the measure, with the time-series additions | [overview.md](../overview.md) |
| method-runs.mmd, method-runs.png | A method as a recipe (training data, architecture, hyperparameters, training procedure); two methods differing in one ingredient, each run with three seeds, each run giving a trained model and a score | [comparing-results.md](../comparing-results.md) |
| mean-sd-se.png | Ten runs of one method with their mean, standard deviation band and standard error band; then, as runs are added, the standard deviation settles and the standard error shrinks | [comparing-results.md](../comparing-results.md) |
| paired-runs.png | Two methods run with the same ten seeds: side by side their scores overlap, seed by seed one wins 8 of the 10 runs | [comparing-results.md](../comparing-results.md) |
| selection-optimism.png | Equally good configurations (true accuracy 0.80) scored on 200 items: the best of 50 on one test set and on a new one; the reported accuracy against the number of configurations tried, when chosen and reported on the same data or chosen on validation and reported on test | [model-selection.md](../model-selection.md) |
| grid-vs-random.png | Nine trials of grid search and of random search over two settings, of which only one matters: three values of it tried against nine, and the best score of each | [model-selection.md](../model-selection.md) |
| nested-cv.png | Nested cross-validation: five outer splits, each holding out a test fold, and the four inner splits of one outer training part, each holding out a validation fold | [model-selection.md](../model-selection.md) |
| threshold-rules.png | Test scores of normal and anomalous items, and the test F1 for every threshold, with four threshold rules: a percentile of normal validation scores, an assumed contamination rate, the best F1 on labeled validation data, the best F1 on the test set | [model-selection.md](../model-selection.md) |
