# Assets of the evaluation docs

The figures shown in the evaluation docs of this folder, all drawn by [make_figures.py](make_figures.py) (how to run it: [the knowledge README](../../README.md#figures)). They are synthetic and illustrative.

| Figure | What it shows | Shown in |
|---|---|---|
| roc-example.png | The ROC (receiver operating characteristic) curve of six scores, three positives and three negatives, built by lowering the threshold one score at a time; its area is 7/9 | [auroc.md](../auroc.md) |
| roc-pr-imbalance.png | The same model scored on balanced data and with ten times as many negatives: the ROC curves are the same, the precision-recall curves and their areas are not | [auroc.md](../auroc.md), [auprc.md](../auprc.md) |
