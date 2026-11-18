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

## Comparing old and new data

The usual setup uses two **windows**, i.e. two stretches of data ([lu2018learning](../../literature/lu2018learning.md), pp. 4–5):

- a **reference window** of older data, from when the model was known to work;
- a **recent window** of the latest data, which moves forward as new data arrive.

At each step, a number measures how different the two windows are (for example, the difference of their averages), and an alarm goes off when it crosses a threshold.

![Top: a monitored quantity, e.g. a feature's average or the model's error rate, whose level rises at one point; a reference window at the start and a recent window sliding forward. Bottom: the difference between the averages of the two windows stays low, then rises after the change, and crosses the alarm threshold a little later](assets/drift-detection.png)

## Late alarms and false alarms

A detector makes two kinds of mistakes ([lu2018learning](../../literature/lu2018learning.md), pp. 7, 12):

- **Late alarms:** a detector needs enough new data to be sure, so it always reacts some time after the change. In the figure, the alarm comes a while after the drift begins.
- **False alarms and missed drifts:** an alarm with no real change, or a real change with no alarm.

Every setting trades one against the other:

- **a low threshold or a short recent window** reacts sooner, but raises more false alarms;
- **a high threshold or a long recent window** raises fewer false alarms, but reacts later.

## Key points

- Detection asks whether **recent data still look like older data**, comparing groups of items, never single ones.
- Watch the **model's error** (simple, but needs true answers and reacts after the damage) or the **data themselves** (no true answers needed, but costlier and needs choices).
- The usual setup compares a **reference window** with a **recent window**.
- Every detector trades **late alarms** against **false alarms**.

## Sources

- [lu2018learning](../../literature/lu2018learning.md): the question and why groups of items (pp. 3–4), error-based and data-based detection (pp. 4–5, 7), windows (pp. 4–5), delay and false alarms (pp. 7, 12), true answers often unavailable (p. 14).
