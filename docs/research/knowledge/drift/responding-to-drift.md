# Responding to drift

**In one sentence:** once data change, a model can be left alone, fed adjusted inputs, retrained from scratch, updated with the new data, or kept next to other models; each choice trades how fast it adapts against how much of the past it keeps and what it costs.

- **Builds on:**
  - [Distribution shift](distribution-shift.md)
  - [Kinds of drift](kinds-of-drift.md)
  - [Drift detection](drift-detection.md)
  - [Normalization in time series](../time-series/data-preparation/normalization.md)
- **Used by:** [Continual learning](../learning/continual-learning/continual-learning.md), [Splitting](../time-series/data-preparation/splitting.md).

## The options

| Response | What it does | Keeps the past? | Cost |
|---|---|---|---|
| **Do nothing** | keep the model as it is | yes | none, if the model still works |
| **Adapt the inputs** | transform the new data so they look like the old, e.g. rescale them | yes | almost none; fixes only simple changes |
| **Retrain on recent data** | train a new model from scratch on the latest data | no | a full training |
| **Retrain on all data** | train a new model from scratch on everything seen so far | yes | a full training on ever more data, all of it stored |
| **Update the model** | continue training the current model on the new data | partly: new learning can overwrite old | a short training |
| **Keep several models** | one model per concept; combine them or pick one | yes | storing and running several models |

(From [lu2018learning](../../literature/lu2018learning.md), pp. 9–11, and [D2L, 4.7.3][d2l].)

## Each option in more detail

### Do nothing

Sometimes "the models work despite covariate, label, or concept shift" ([D2L, 4.7.3][d2l]). A change of the inputs alone leaves what the model learned intact ([distribution shift](distribution-shift.md#why-the-kind-matters)), so a model that copes well with the new inputs may need nothing. Keep watching to be sure ([drift detection](drift-detection.md)), since nothing else will tell you when it stops working.

### Adapt the inputs

Some changes can be removed before the model sees them. If a sensor's readings all rise by the same amount, subtracting the new average puts them back where the model expects. For time series, normalizing each window does this for changes of level and scale ([normalization in time series](../time-series/data-preparation/normalization.md#normalization-or-the-learning-method)).

- **Strength:** free, and works from the first window after the change.
- **Limit:** it can't fix a change of the rule, and it can hide changes that matter, e.g. an anomaly that shifts a whole window's level.

### Retrain from scratch

Train a new model and replace the old one. Simple, but it needs a detector to say when ([lu2018learning](../../literature/lu2018learning.md), p. 9). The main choice is how much data to train on: "A small window can better reflect the latest data distribution, but a large window provides more data for training a new model" ([lu2018learning](../../literature/lu2018learning.md), p. 10).

- **On recent data only:** follows the present closely, but forgets the past, and a short window gives little data to learn from.
- **On all data so far:** keeps everything, but mixes old and new concepts in one training set, and its cost grows without end ([joint training](../learning/joint-training.md#why-it-isnt-always-used)).

### Update the model

Continue training the current model on the new data: "perform a few update steps with the new data rather than training from scratch" ([D2L, 4.7.3][d2l]).

- **Suits slow changes:** e.g. a click-rate predictor following products that slowly gain or lose popularity, or a traffic camera whose lens slowly wears out ([D2L, 4.7.3][d2l]).
- **Cheap:** needs only the new data, and a short training.
- **Risk:** training on new data can overwrite what the model knew about old data ([continual learning](../learning/continual-learning/continual-learning.md)).
- **Partial updates:** when only part of the data changed, updating only the part of the model that covers it is "arguably more efficient than retraining" ([lu2018learning](../../literature/lu2018learning.md), p. 11).

### Keep several models

Keep a model per concept, and combine their predictions or pick the one that fits best. Pays off when old concepts come back: "preserving and reusing old models can save significant effort to retrain a new model for recurring concepts" ([lu2018learning](../../literature/lu2018learning.md), p. 10). A retailer could keep its Christmas model for next December instead of learning it again.

- **How they're combined:** often by a weighted vote, where models that did well recently weigh more, and a new model is added when the data change ([lu2018learning](../../literature/lu2018learning.md), p. 10).
- **Cost:** storing every model, and running one or more of them on each input.

## A toy comparison

How the options behave can be seen on a toy problem. The quantity to predict has a level that follows a concept: concept A (level 0) for periods 1–4, concept B (level 3) for periods 5–8, then A again for periods 9–12. Each "model" simply predicts the average of the data it was trained on, and is scored on the next period: an error around 1 means it got the level right (what's left is noise), around 10 means it predicted the wrong concept.

![Top: the concept over 12 periods: A, then B for periods 5 to 8, then A again. Bottom: the error of four responses on each period. Doing nothing: low on A, high (about 10) all through B, low again when A returns. Retraining on the last 2 periods: high at periods 5 and 9, the first period of each change, about 3 at periods 6 and 10, then low. Retraining on all periods so far: high at 5, then slowly falling, still above 2 at period 12. Keeping one model per period and using the best on the last period: high at 5 and 9, then low from the very next period](assets/responses-simulation.png)

- **Every response misses the first period after a change** (5 and 9): none can know in advance.
- **Doing nothing** fails for the whole of concept B, but is right again as soon as A returns: an old model is valuable when old concepts recur.
- **Retraining on recent data** recovers in two periods: the window first mixes old and new, then holds only the new.
- **Retraining on all data** recovers slowly, and never fully: old and new are mixed in its training data, and the old concept's share shrinks only as new data pile up.
- **Keeping several models** recovers in one period, because it already has a model for each concept and only has to pick the right one.

The toy exaggerates the differences (a real model is not an average), but the patterns are those described above.

## Choosing

- **By the shape of the drift** ([kinds of drift](kinds-of-drift.md)): a lasting change calls for retraining or updating; a **recurring** one for keeping several models ([lu2018learning](../../literature/lu2018learning.md), pp. 9–11).
- **By its severity:** a small drift can be handled by updating the current model; a large one by "discarding the old learner and retraining a new one" ([lu2018learning](../../literature/lu2018learning.md), p. 8).
- **By what can be stored:** retraining on all data needs every past item; updating needs only the new data; keeping several models needs the models.

## Key points

- **Do nothing** if the model still works, and keep watching.
- **Adapt the inputs** to remove simple changes, such as a shift in level, for free.
- **Retrain from scratch** on recent data (follows the present, forgets the past) or on all data (keeps everything, costs more and more).
- **Update the model** with a few training steps on the new data: cheap, but can overwrite what was learned.
- **Keep several models** when old concepts come back: they recover fastest when a concept returns.
- Every response misses the first stretch after a change; they differ in how fast they recover.
- Choose by the drift's **shape** and **severity**, and by what can be **stored**.

## Sources

- Zhang, A., Lipton, Z. C., Li, M., & Smola, A. J., *Dive into Deep Learning* (D2L), [Section 4.7.3, Correction of Distribution Shift][d2l]: models that work despite shift, updating with new data, slow changes. Read on 2026-11-18.
- [lu2018learning](../../literature/lu2018learning.md): retraining and the window trade-off (pp. 9–10), keeping several models for recurring drift and how they are combined (p. 10), partial updates (p. 11), the options matched to kinds of drift (pp. 9–11), severity (p. 8).

[d2l]: https://d2l.ai/chapter_linear-classification/environment-and-distribution-shift.html
