# Assets of the evaluation docs

The pictures shown in the evaluation docs of this folder. They are synthetic and illustrative.

- **Plots** are drawn by [make_figures.py](make_figures.py) (how to run it: [the knowledge README](../../README.md#figures)).
- **The diagrams** are rendered from their Mermaid sources with `scripts/render_diagrams.sh` ([how diagrams are made](../../../../engineering/assets/README.md)); `rendered.sha256` records each source's hash at its last render.

| Figure | What it shows | Shown in |
|---|---|---|
| four-cases.png | Forty items, ten real positives and thirty real negatives, with a box around the twelve called positive; the four counts, precision, recall, F1 and accuracy computed from them | [precision-recall-f1.md](../precision-recall-f1.md) |
| threshold-tradeoff.png | The overlapping scores of two classes split by a threshold, and precision, recall and F1 as the threshold moves | [precision-recall-f1.md](../precision-recall-f1.md) |
| auroc-pairs.png | The six items of the AUROC example on a score line, colored by real class, and the grid of their nine positive-negative pairs: 7 won, 2 lost, so AUROC is 7/9 | [auroc.md](../auroc.md) |
| roc-example.png | The ROC (receiver operating characteristic) curve of six scores, three positives and three negatives, built by lowering the threshold one score at a time; its area is 7/9 | [auroc.md](../auroc.md) |
| roc-pr-imbalance.png | The same model scored on balanced data and with ten times as many negatives: the ROC curves are the same, the precision-recall curves and their areas are not | [auprc.md](../auprc.md) |
| evaluation-map.mmd, evaluation-map.png | The map of the measures: what the model outputs (a call, a score, a number) and the goal lead to the measure, with the time-series additions | [overview.md](../overview.md) |
| method-runs.mmd, method-runs.png | A method as a recipe (training data, architecture, hyperparameters, training procedure); two methods differing in one ingredient, each run with three seeds, each run giving a trained model and a score | [comparing-results.md](../comparing-results.md) |
| mean-sd-se.png | Ten runs of one method with their mean, standard deviation band and standard error band; then, as runs are added, the standard deviation settles and the standard error shrinks | [comparing-results.md](../comparing-results.md) |
| paired-runs.png | Two methods run with the same ten seeds: side by side their scores overlap, seed by seed one wins 8 of the 10 runs | [comparing-results.md](../comparing-results.md) |
