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

## Each option in short

- **Do nothing.** Sometimes "the models work despite covariate, label, or concept shift" ([D2L, 4.7.3][d2l]). Keep watching to be sure ([drift detection](drift-detection.md)).
- **Adapt the inputs.** Some changes can be removed before the model sees them. If a sensor's readings all rise by the same amount, subtracting the new average puts them back where the model expects. For time series, normalizing each window does this for changes of level and scale ([normalization in time series](../time-series/data-preparation/normalization.md#normalization-or-the-learning-method)). It can't fix a change of the rule.
- **Retrain from scratch.** Simple, but it needs a detector to say when ([lu2018learning](../../literature/lu2018learning.md), p. 9). The main choice is how much data: "A small window can better reflect the latest data distribution, but a large window provides more data for training a new model" ([lu2018learning](../../literature/lu2018learning.md), p. 10). Recent data only follows the present and forgets the past; all data keeps everything, but mixes old and new concepts and grows without end ([joint training](../learning/joint-training.md)).
- **Update the model.** "Perform a few update steps with the new data rather than training from scratch" ([D2L, 4.7.3][d2l]). Cheap, and suited to slow changes, like a click-rate predictor following products that slowly gain or lose popularity ([D2L, 4.7.3][d2l]). The risk: training on new data can overwrite what the model knew about old data ([continual learning](../learning/continual-learning/continual-learning.md)).
- **Keep several models.** Pays off when old concepts come back: "preserving and reusing old models can save significant effort" ([lu2018learning](../../literature/lu2018learning.md), p. 10). A retailer could keep its Christmas model for next December instead of learning it again.

## Choosing

- **By the shape of the drift** ([kinds of drift](kinds-of-drift.md)): a lasting change calls for retraining or updating; a **recurring** one for keeping several models ([lu2018learning](../../literature/lu2018learning.md), pp. 9–11).
- **By its severity:** a small drift can be handled by updating the current model; a large one by "discarding the old learner and retraining a new one" ([lu2018learning](../../literature/lu2018learning.md), p. 8).
- **By what can be stored:** retraining on all data needs every past item; updating needs only the new data; keeping several models needs the models.

## Key points

- **Do nothing** if the model still works, and keep watching.
- **Adapt the inputs** to remove simple changes, such as a shift in level, for free.
- **Retrain from scratch** on recent data (follows the present, forgets the past) or on all data (keeps everything, costs more and more).
- **Update the model** with a few training steps on the new data: cheap, but can overwrite what was learned.
- **Keep several models** when old concepts come back.
- Choose by the drift's **shape** and **severity**, and by what can be **stored**.

## Sources

- Zhang, A., Lipton, Z. C., Li, M., & Smola, A. J., *Dive into Deep Learning* (D2L), [Section 4.7.3, Correction of Distribution Shift][d2l]: models that work despite shift, updating with new data, slow changes. Read on 2026-11-18.
- [lu2018learning](../../literature/lu2018learning.md): retraining and the window trade-off (pp. 9–10), keeping several models for recurring drift (p. 10), the options matched to kinds of drift (pp. 9–11), severity (p. 8).

[d2l]: https://d2l.ai/chapter_linear-classification/environment-and-distribution-shift.html
