# Distribution shift

**In one sentence:** distribution shift is when the data a model meets differ from the data it learned from; the inputs, how common each outcome is, or the rule linking them can change.

- **Builds on:** [Stationarity](../time-series/structure/stationarity.md).
- **Used by:**
  - [Kinds of drift](kinds-of-drift.md)
  - [Drift detection](drift-detection.md)
  - [Responding to drift](responding-to-drift.md)
  - [Drift in time series](../time-series/drift/drift-in-time-series.md)

## The idea

A model learns from examples and assumes that new data will look like them. When they don't, it can fail: "In many cases training and test sets do not come from the same distribution. This is called distribution shift" ([D2L, 4.7][d2l]).

When the change happens over time, while the model is in use, it's called **drift** ([lu2018learning](../../literature/lu2018learning.md), p. 2). It's the opposite of a [stationary](../time-series/structure/stationarity.md) process, whose statistics don't change over time.

Examples from different fields ([D2L, 4.7.2][d2l]):

- **shopping:** a recommender keeps suggesting Santa hats long after Christmas;
- **email:** a spam filter works until spammers write messages unlike any it has seen;
- **vision:** a face detector fails on close-ups, because none were in its training data;
- **advertising:** a model isn't updated when a new product comes out, and keeps ignoring it.

## Three things that can change

Think of each example as an input $x$ (an email, an image, a patient's symptoms) and an outcome $y$ (spam or not, what the image shows, the diagnosis). Three things can change:

| Kind | What changes | What stays the same | Example |
|---|---|---|---|
| **Covariate shift** | the inputs | the rule from input to outcome | trained on photos, used on cartoons |
| **Label shift** | how common each outcome is | what each outcome looks like | the same symptoms, but one disease becomes more common |
| **Concept drift** | the rule from input to outcome | the inputs | the same words come to mean something else, e.g. what counts as fashionable, or job titles |

(Kinds and examples from [D2L, 4.7.1][d2l]; the split of the data into inputs and rule from [lu2018learning](../../literature/lu2018learning.md), p. 3.)

![Two classes split by a line: covariate shift moves the points but not the line; label shift leaves each class as it was but makes one rarer; concept drift leaves the points where they were but moves the line, so some points change class](assets/kinds-of-shift.png)

### On other kinds of data

**Images.** A model learns to answer "is there a house in the picture?" from labeled photos. Each row shows the examples it learned from, then the new data it meets (synthetic and illustrative):

![Three rows of small labeled images. Covariate shift: the model learned from photos of scenes with and without a house; the new data are line drawings of the same scenes, labeled the same way. Label shift: it learned from half houses, half empty scenes; the new data look the same but only one image in four has a house. Concept drift: it learned that a small shed is "no house"; in the new data the same shed images are labeled "house"](assets/shift-images.png)

- **Covariate shift:** the inputs look different (drawings instead of photos), but a house is still a house. A model trained only on photos may not recognize the drawings.
- **Label shift:** each image looks like the training ones, but houses have become rare. The model still recognizes a house, but expects houses far more often than they now appear.
- **Concept drift:** the images are the same, but the rule changed: a small shed now counts as a house. What the model learned is now wrong for sheds.

**Emails.** A spam filter learned from last year's emails:

| Kind | What happens | What changed |
|---|---|---|
| **Covariate shift** | people start writing more emails from their phones: shorter, more abbreviations | the inputs; spam is still spam |
| **Label shift** | a spam wave: the share of spam jumps from 20% to 60% | how common spam is; each spam email looks like before |
| **Concept drift** | users start marking newsletters they once read as spam | the rule; the same emails now get a different label |

(Illustrative examples of the three kinds defined in [D2L, 4.7.1][d2l].)

In real data, the kinds often come together ([lu2018learning](../../literature/lu2018learning.md), p. 3).

The names aren't used consistently: some authors call any change over time "concept drift" ([lu2018learning](../../literature/lu2018learning.md), pp. 2–3). Here, **concept drift** means a change of the rule.

## Why the kind matters

- **The rule changes (concept drift):** what the model learned is now wrong. It must be updated ([lu2018learning](../../literature/lu2018learning.md), p. 3).
- **Only the inputs change (covariate shift):** what the model learned still holds. It may cope, if the new inputs resemble ones it has seen; it may fail, if they're unlike anything it saw, like the close-ups for the face detector.
- **Only how common the outcomes are changes (label shift):** the model still recognizes each outcome, but its balance of answers is off, e.g. it underestimates a disease that has become common.

**What can be seen.** A change of the inputs shows in the data themselves. A change of the rule shows only when the true outcomes are known, which often comes later, or never. So without labels, only input changes are visible.

## In anomaly detection

An anomaly detector learns what normal data look like, and flags anything different. So a shift hits it from both sides ([cao2023anomaly](../../literature/cao2023anomaly.md), pp. 2–3):

- **false alarms:** normal data under new conditions, e.g. new lighting in a camera image, look different and get flagged;
- **missed anomalies:** an anomaly that shares the look of the training data can go unnoticed.

Data from the training distribution are called **in-distribution** (ID); data from a different one, **out-of-distribution** (OOD) ([cao2023anomaly](../../literature/cao2023anomaly.md), p. 2).

## Key points

- **Distribution shift:** new data differ from the training data. Over time, it's called **drift**.
- Three kinds: **covariate shift** (the inputs change), **label shift** (how common each outcome is changes), **concept drift** (the rule changes).
- A changed rule makes what was learned wrong; changed inputs alone may or may not hurt.
- Without labels, only changes of the inputs can be seen.
- In anomaly detection, a shift causes **false alarms** and can hide anomalies.

## Sources

- Zhang, A., Lipton, Z. C., Li, M., & Smola, A. J., *Dive into Deep Learning* (D2L), [Section 4.7, Environment and Distribution Shift][d2l]: definition (4.7, 4.7.6), covariate, label and concept shift with examples (4.7.1), everyday cases (4.7.2). Read on 2026-11-18.
- [lu2018learning](../../literature/lu2018learning.md): drift over time, inputs and rule, kinds that come together, names (pp. 2–3).
- [cao2023anomaly](../../literature/cao2023anomaly.md): anomaly detection under shift, ID and OOD (pp. 2–3).

[d2l]: https://d2l.ai/chapter_linear-classification/environment-and-distribution-shift.html
