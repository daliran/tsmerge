# Kinds of drift

**In one sentence:** a drift can happen at once, by alternating old and new, by slowly sliding from old to new, or by bringing back something seen before, and each shape asks something different of the model.

- **Builds on:** [Distribution shift](distribution-shift.md).
- **Used by:**
  - [Drift detection](drift-detection.md)
  - [Responding to drift](responding-to-drift.md)
  - [Drift in time series](../time-series/drift/drift-in-time-series.md)

## Four shapes

[Distribution shift](distribution-shift.md) says *what* changes. Drift also has a shape in time. Call the data the model learned from the **old concept**, and what replaces them the **new concept** ([lu2018learning](../../literature/lu2018learning.md), p. 3, Fig. 4):

| Shape | How it happens | Example |
|---|---|---|
| **Sudden** | the new concept replaces the old one at once | a new product comes out, and an advertising model suddenly faces items it has never seen |
| **Gradual** | old and new alternate, the new one more and more often | new kinds of spam appear next to the old ones, and slowly take over |
| **Incremental** | the old concept slowly turns into the new one | a traffic camera's lens wears out, and its images get a bit worse every week |
| **Recurring** | an old concept comes back | the Christmas season returns every year |

(Examples from [D2L, 4.7.2–4.7.3][d2l], and from the kinds of drift found in real datasets: e.g. gradual drift in a spam collection, recurring drift in a newsgroup collection, seasonal change in electricity data, [lu2018learning](../../literature/lu2018learning.md), p. 12.)

![Four signals whose level moves from an old concept to a new one: at once (sudden, a new product launched); by alternating, the new one more and more often (gradual, new kinds of spam); by sliding slowly from one to the other (incremental, a camera lens wearing out); and by switching to the new concept and back to the old one (recurring, the Christmas season)](assets/drift-types.png)

### The same shapes on other kinds of data

The shapes don't depend on the kind of data. The two figures below are synthetic and illustrative.

**Images from a camera.** Each row is one shape; each image, one moment in time:

![Four rows of small images of a house under the sky. Sudden: from time 5 the colors turn warm and faded, as if the camera was replaced. Gradual: line drawings of the house appear among the photos at times 3, 5, 7 and 8. Incremental: each image is a bit blurrier than the one before, as if the lens was wearing out. Recurring: the grass turns to snow at times 3 and 4, back to grass, then snow again at 7 and 8](assets/drift-types-images.png)

- **Sudden:** a camera is replaced by a new model, and from then on every image has different colors.
- **Gradual:** users start uploading drawings instead of photos; for a while both arrive, the drawings more and more often.
- **Incremental:** the lens wears out, so every image is a little blurrier than the last.
- **Recurring:** winter brings snow, then grass returns, then snow again; a model that forgot the snowy images must learn them again.

**A shop's sales.** The share of sales going to each kind of product, quarter by quarter over two years:

![Four bar charts of a shop's sales shares over eight quarters, split into everyday items, a new gadget and Christmas decorations. Sudden: the gadget takes 40% of sales from quarter 5 on. Gradual: quarters with and without the gadget alternate, those with it more and more often. Incremental: the gadget's share grows a little every quarter. Recurring: Christmas decorations jump in quarters 4 and 8, the end of each year](assets/drift-types-shopping.png)

- **Sudden:** a new gadget is launched, and takes a large share of sales at once.
- **Gradual:** some quarters look like the old shop, some like the new one, the new kind more and more often.
- **Incremental:** the gadget's share grows a little every quarter.
- **Recurring:** Christmas decorations sell in the last quarter of every year.

**Gradual or incremental?** Both take time, but differ in what lies in between. In a gradual drift each item follows either the old concept or the new one. In an incremental drift the items follow something in between, a mix of the two ([lu2018learning](../../literature/lu2018learning.md), p. 3).

## Why the shape matters

- **Sudden, gradual, incremental:** the goal is to notice the change and recover quickly ([lu2018learning](../../literature/lu2018learning.md), p. 3).
- **Recurring:** the goal is to reuse what was learned the last time the concept was seen ([lu2018learning](../../literature/lu2018learning.md), p. 3). A model that forgot it must learn it again from scratch.

**Size matters too.** A drift can be small or large: how far the new data are from the old is its **severity**. A small drift may need only a small update to the model; a large one may need a new model ([lu2018learning](../../literature/lu2018learning.md), pp. 7–8; [responding to drift](responding-to-drift.md)).

**Real data are messier.** In real data, the exact start and end of a drift are usually unknown, and several shapes can mix ([lu2018learning](../../literature/lu2018learning.md), p. 12).

## Key points

- Four shapes: **sudden** (at once), **gradual** (old and new alternate), **incremental** (old slowly becomes new), **recurring** (old comes back).
- For the first three, notice and recover fast; for **recurring** drift, reuse what was learned before.
- A drift also has a **severity**: small drifts need small updates, large ones may need a new model.
- In real data, start and end are unknown and shapes mix.

## Sources

- Zhang, A., Lipton, Z. C., Li, M., & Smola, A. J., *Dive into Deep Learning* (D2L), [Sections 4.7.2 and 4.7.3][d2l]: the examples (a new product, spam, a degrading camera lens, Christmas). Read on 2026-11-18.
- [lu2018learning](../../literature/lu2018learning.md): the four shapes (p. 3, Fig. 4), what each asks of a learner (p. 3), severity (pp. 7–8), drift in real datasets (p. 12).

[d2l]: https://d2l.ai/chapter_linear-classification/environment-and-distribution-shift.html
