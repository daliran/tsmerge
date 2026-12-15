# Update methods

The ways of updating the model that this work compares, and what each one needs.

- **What a method needs** decides which [scenarios](scenarios.md) allow it.
- **How it works** is in [knowledge/](../knowledge/README.md): each method's name links to its doc.
- **Why these methods and forms, and not others,** is in [RD-0003](../decisions/RD-0003-update-methods.md).

## The methods

| Method | What it does | Old data it needs | Models it stores | Compute per update |
|---|---|---|---|---|
| Keeping the original model | No update at all | none | the original model | none |
| [Joint training](../knowledge/learning/joint-training.md) | Retrains from scratch on all the data seen so far | all | one model | a full training, on more data each time |
| [Windowed fine-tuning](../knowledge/drift/responding-to-drift.md#update-the-model) | Fine-tunes the original model once on the last few data dumps, pooled together | the last few data dumps | the original model and one model | one fine-tuning run, on several data dumps |
| [Sequential fine-tuning](../knowledge/learning/continual-learning/sequential-fine-tuning.md) | Fine-tunes the current model on each new data dump, one after another | none | one model | one fine-tuning run |
| [Running-average fine-tuning](../knowledge/learning/continual-learning/model-merging/continual-merging.md#fine-tuning-from-the-running-merge-best-in-time) | Fine-tunes each new data dump starting from a weighted running average of the models so far, then adds the new model to that average, which is the model used | none | the running average and the latest model | one fine-tuning run, then an average |
| [Experience replay](../knowledge/learning/continual-learning/replay.md) | Sequential fine-tuning that mixes windows from earlier data dumps, kept in a buffer, into each batch: half of it | a small buffer | one model | one fine-tuning run |
| [Task arithmetic](../knowledge/learning/continual-learning/model-merging/task-arithmetic.md) | Fine-tunes the original model on each data dump separately, and adds the resulting task vectors to it, each with a weight tuned on held-out data ([forms](#task-arithmetic)) | none; the weights are tuned on held-out data | the original model and one task vector per data dump | one fine-tuning run, then a sum |
| [Specialists and router](../knowledge/learning/continual-learning/parameter-isolation.md#specialists) | Keeps one task vector per operating mode; for each input, a router picks the one to use | none | the original model and one task vector per mode | one fine-tuning run; several models ready at prediction time |

Every task vector is measured from the same original model, never from another fine-tuned model: that is what makes task vectors comparable and addable. The one exception is starting over, after which new task vectors are measured from the new original model.

## Forms of the methods

Two methods are tried in several forms, sub-methods that change one part of how they work.

### Task arithmetic

| Form | What changes | Why it is here |
|---|---|---|
| **Standard** | each task vector has its own weight, set by two numbers tuned on held-out data: a total strength, and a recency factor that weighs newer task vectors more ([training](protocol/training.md#each-methods-own-settings)) | the reference for the other forms |
| Equal weights | every task vector gets the same weight: the recency factor fixed at 1 | shows what tuning the weights is worth |
| Newest task vector alone | only the latest task vector is added, with weight 1: the original model fine-tuned on the latest data dump | a recency baseline, which needs no old data |
| Running merge | only the sum of the task vectors is kept, not each one, so only the original model and the model in use are stored | for a plant with no room for task vectors ([continual merging](../knowledge/learning/continual-learning/model-merging/continual-merging.md)) |
| Starting over | a new original model is trained once enough data has arrived, and new task vectors are measured from it | for a plant that starts with little history |
| TIES (TrIm, Elect Sign & merge) | trims each task vector, elects one sign per weight and keeps only the changes that agree | reduces the interference between task vectors ([interference reduction](../knowledge/learning/continual-learning/model-merging/interference-reduction.md)) |
| DARE (Drop And REscale) | drops changes at random and rescales the rest | another way to reduce interference, nearly free |
| TSV (Task Singular Vectors) | keeps the main directions of each task vector's weight matrices and makes them orthogonal | a third way to reduce interference, from the singular value decomposition |
| OPCM (Orthogonal Projection-based Continual Merging), as in its paper | adds each new task vector without the directions the merge already holds | built for merging one task vector at a time ([continual merging](../knowledge/learning/continual-learning/model-merging/continual-merging.md)) |
| The coefficient of BECAME (Bayesian continual learning with adaptive model merging) | sets each task vector's weight from the Fisher information, computed on its own data dump | weights from curvature, with no old data ([continual merging](../knowledge/learning/continual-learning/model-merging/continual-merging.md#a-bayesian-coefficient-became)) |

### Sequential fine-tuning

| Form | What changes | Why it is here |
|---|---|---|
| **Standard** | plain fine-tuning | the reference |
| L2-SP (L2 penalty toward the starting point) | adds a penalty on the distance from the previous model, the same for every weight | keeps the model close to what it knew, at no extra cost ([regularization](../knowledge/learning/continual-learning/regularization.md#variants-and-relatives)) |
| EWC (elastic weight consolidation) | the same penalty, stronger for the weights that mattered most, measured by the Fisher information | the classic regularization method, a small step from L2-SP ([regularization](../knowledge/learning/continual-learning/regularization.md#elastic-weight-consolidation-ewc)) |

## How they are compared

The forms of each method are compared in two steps:

1. **the forms against each other,** with the standard form as the reference;
2. **the standard form, and the best one,** against every other method.

Which forms each scenario needs is in the [scenarios](scenarios.md).
