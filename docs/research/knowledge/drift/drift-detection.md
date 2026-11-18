# Drift detection

**In one sentence:** drift detection notices that data have changed, either by watching the model's error rise or by comparing recent data with older data, and it always trades raising the alarm late against raising it by mistake.

- **Builds on:** [Distribution shift](distribution-shift.md), [Kinds of drift](kinds-of-drift.md).
- **Used by:** [Responding to drift](responding-to-drift.md).

## The question

A model can't respond to a change nobody noticed. Drift detection asks, again and again as new data arrive: **do the recent data still look like the older ones?** ([lu2018learning](../../literature/lu2018learning.md), pp. 3–4)

A single new item can't answer it: one odd email or one strange reading proves nothing. So detection always compares **groups** of items, and asks whether their difference is larger than chance would give ([lu2018learning](../../literature/lu2018learning.md), pp. 3–4).

## Two ways to watch

| Watch | How | Needs the true answers? | Example |
|---|---|---|---|
| **The model's error** | raise an alarm when the error rate rises clearly above its usual level | yes | a spam filter whose users start marking more and more missed spam |
| **The data themselves** | compare the recent data with older data, and raise an alarm when they differ clearly | no | the readings of a sensor, or the words in incoming emails, start to look different |

(From [lu2018learning](../../literature/lu2018learning.md), pp. 4–5.)

- **Watching the error** is the most common way, and simple. But it needs the true answers, which often arrive late or never, and it notices a drift only once the model is already making mistakes ([lu2018learning](../../literature/lu2018learning.md), pp. 4, 7, 14).
- **Watching the data** works without true answers, and can say what changed. But it costs more to compute, and someone has to choose which data to compare and over which periods ([lu2018learning](../../literature/lu2018learning.md), p. 5).

Without true answers, as in most anomaly detection, only the second way is possible.

## Watching the error, step by step

A widely used way to watch the error has two alarm levels ([lu2018learning](../../literature/lu2018learning.md), pp. 4, 7):

1. **Track the error rate** as the true answers come in, together with how uncertain it is: with few items the rate is rough, with many it is precise.
2. **Remember the best level reached:** the lowest error rate so far, plus its uncertainty.
3. **Warning:** when the error rate rises about 2 uncertainties above that best level. The detector starts building a new model on the newest data, while the old one keeps working.
4. **Drift:** when it rises about 3 uncertainties above. The new model replaces the old one; the data gathered between warning and drift are its training set.

![The error rate so far, around 12% for the first 600 items, then rising after the change at item 600, when the true error rate jumps from 10% to 30%; it crosses the warning level near item 690 and the drift level near item 930](assets/error-based-detection.png)

In the figure, the model's true error rate jumps from 10% to 30% at item 600. The warning comes about 90 items later, the drift alarm about 330 items later. This rate is averaged over everything seen since the start, so it moves slowly once many items have been seen: the longer the model ran without trouble, the later a change is noticed. Detectors that compare a recent window with older data, below, avoid this.

## Is the difference real?

The recent data will always differ a little from the older data, by chance. So a detector needs a test of whether the difference is larger than chance would give: without it, a difference can't say "how likely it is that the change is caused by concept drift and not noise or random sample selection bias" ([lu2018learning](../../literature/lu2018learning.md), p. 4).

This is a **two-sample test**: do these two groups of items come from the same distribution? Common ways to answer it reshuffle the items between the two groups many times (a permutation test) or resample them (bootstrapping), and check how often a difference as large appears by chance ([lu2018learning](../../literature/lu2018learning.md), p. 4).

## Comparing old and new data

The usual setup uses two **windows**, i.e. two stretches of data ([lu2018learning](../../literature/lu2018learning.md), pp. 4–5):

- a **reference window** of older data, from when the model was known to work;
- a **recent window** of the latest data, which moves forward as new data arrive.

At each step, a number measures how different the two windows are, and an alarm goes off when it crosses a threshold. The number can be ([lu2018learning](../../literature/lu2018learning.md), p. 5):

- **simple:** the difference of the two windows' averages, as in the figure below;
- **a distance between the two distributions,** which also catches changes in spread or shape, not only in level, e.g. the KL (Kullback–Leibler) divergence.

**What to watch, without true answers.** Each input feature can be watched on its own, or all together. Watching the wrong ones misses the drift: "the distribution drift may not be included in the target features" ([lu2018learning](../../literature/lu2018learning.md), p. 4).

![Top: a monitored quantity, e.g. a feature's average or the model's error rate, whose level rises at one point; a reference window at the start and a recent window sliding forward. Bottom: the difference between the averages of the two windows stays low, then rises after the change, and crosses the alarm threshold a little later](assets/drift-detection.png)

## Late alarms and false alarms

A detector makes two kinds of mistakes ([lu2018learning](../../literature/lu2018learning.md), pp. 7, 12):

- **Late alarms:** a detector needs enough new data to be sure, so it always reacts some time after the change. In the figure, the alarm comes a while after the drift begins.
- **False alarms and missed drifts:** an alarm with no real change, or a real change with no alarm.

Detectors are compared by four numbers: how many real drifts they catch, how many false alarms they raise, how many drifts they miss, and how late they are ([lu2018learning](../../literature/lu2018learning.md), p. 12).

Every setting trades one against the other:

- **a low threshold or a short recent window** reacts sooner, but raises more false alarms;
- **a high threshold or a long recent window** raises fewer false alarms, but reacts later.

## Key points

- Detection asks whether **recent data still look like older data**, comparing groups of items, never single ones.
- Watch the **model's error** (simple, but needs true answers and reacts after the damage) or the **data themselves** (no true answers needed, but costlier and needs choices).
- Watching the error: a **warning** level (start a new model) and a **drift** level (replace the old one), about 2 and 3 uncertainties above the best error rate.
- A detector needs a **test** of whether a difference is larger than chance: a two-sample test.
- The usual setup compares a **reference window** with a **recent window**, by their averages or by a distance between their distributions.
- Every detector trades **late alarms** against **false alarms**.

## Sources

- [lu2018learning](../../literature/lu2018learning.md): the question and why groups of items (pp. 3–4), error-based and data-based detection (pp. 4–5, 7), warning and drift levels (pp. 4, 7), the hypothesis test (p. 4), distances and features (pp. 4–5), how detectors are judged (p. 12), windows (pp. 4–5), delay and false alarms (pp. 7, 12), true answers often unavailable (p. 14).
