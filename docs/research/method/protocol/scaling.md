# Scaling

**In one sentence:** the scaler, a mean and a standard deviation per channel, is learned on the base segment only and then kept fixed, so that no statistic from a later data dump leaks into training, the drift between data dumps stays visible, and every model sees inputs on the same scale.

- **Status:** chosen for the protocol: option B below.
- **Builds on:** [normalization](../../knowledge/data-preparation/normalization.md), [normalization in time series](../../knowledge/time-series/data-preparation/normalization.md#per-channel), the [segmented split](segmented-split.md).
- **Related:** whether each input window is also normalized on its own is an open question, [RQ-0001](../../questions/RQ-0001-normalization-and-drift.md).

## Why it is a choice

Every channel is standardized before training: its mean is subtracted and the result divided by its standard deviation ([normalization](../../knowledge/data-preparation/normalization.md)). The mean and standard deviation must be learned on training data only ([the rule not to break](../../knowledge/time-series/data-preparation/splitting.md#the-rule-not-to-break)).

With one training period, that is clear. With a base segment and data dumps that arrive later, "training data" can mean three things.

## The options

![One channel whose level rises from one data dump to the next, scaled three ways: learned on all segments, the base segment already sits below zero; learned on the base segment only, the base is centered on zero and the later data dumps rise above it; learned on each segment, every segment is centered on zero and the same raw value gets a different scaled value in each data dump](assets/scaling.png)

The figure shows one channel whose level rises at every data dump (top), scaled in the three ways below.

### A. Learned on all segments at once

- **How:** one mean and one standard deviation, computed over the base segment and every data dump.
- **What it gives:** one scale for every model; simple.
- **What it costs:** when the original model is trained, the scale already contains data dumps that haven't arrived yet. In the figure, the base segment sits below zero because the later, higher data dumps pulled the mean up. Information from the future leaks into training, and part of the drift is hidden.

### B. Learned on the base segment only, then kept fixed

- **How:** the mean and standard deviation of the base segment, used unchanged for every later data dump.
- **What it gives:**
  - **No leak:** the scale uses only what the plant had when the original model was trained.
  - **The drift stays visible:** in the figure, each data dump rises above the previous one, as in the raw data. The methods meet the drift they are meant to handle.
  - **One scale for every model:** a value means the same thing in every data dump, so task vectors measured on different data dumps act on the same inputs and can be added.
- **What it costs:** later data can fall outside the range seen in the base segment, as the last data dumps do in the figure. That is the drift itself, and handling it is what the methods are compared on.

### C. Learned on each segment on its own

- **How:** each data dump gets its own mean and standard deviation.
- **What it gives:** the level drift between data dumps disappears ([normalization or the learning method?](../../knowledge/time-series/data-preparation/normalization.md#normalization-or-the-learning-method)).
- **What it costs:**
  - **The drift is removed before the methods see it,** so the comparison measures only what is left.
  - **The same raw value means different things in different data dumps:** in the figure, the raw value 14 becomes +2.5, 0 and −2.5 in the three data dumps. Each task vector is learned on its own scale, so adding them mixes incompatible inputs.
  - **At prediction time,** the statistics of the incoming data dump are needed before it is complete.

## The decision

**B, the base segment only.** It is the only option that matches the setting: when the original model is trained, the plant has only the base segment. It keeps the drift for the methods to handle, and it gives every task vector the same inputs, which task arithmetic needs.

- The scaler is learned on the base segment's training part, never on its validation or test tails.
- The same scaler serves every method, every data dump and the test block.
- Normalizing each input window on its own, on top of this, is the separate question [RQ-0001](../../questions/RQ-0001-normalization-and-drift.md).
