# Scaling

**In one sentence:** the scaler, a mean and a standard deviation per channel, is learned on the base segment only and then kept fixed, so that no statistic from a later data dump leaks into training, the drift between data dumps stays visible, and every model sees inputs on the same scale.

- **Status:** chosen for the protocol: option B below.
- **Builds on:** [normalization](../../knowledge/data-preparation/normalization.md), [normalization in time series](../../knowledge/time-series/data-preparation/normalization.md#per-channel), the [segmented split](segmented-split.md).
- **Related:** each input window is also normalized on its own, inside the model ([RD-0006](../../decisions/RD-0006-per-window-normalization.md)).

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
- **Channels that barely move in the base segment** get two rules of their own ([below](#channels-that-barely-move-in-the-base-segment)).
- The same scaler serves every method, every data dump and the test block.
- On top of this scaler, each input window is normalized on its own inside the model ([RD-0006](../../decisions/RD-0006-per-window-normalization.md)).

## Channels that barely move in the base segment

The scaler divides by the channel's standard deviation in the base segment. Some channels hardly move there and move a lot later, so dividing by it makes them enormous: up to 395 standard deviations in Exchange rate, and 4,007 in the test file of one SMD machine.

### Channels that don't move at all: subtract, don't divide

Their standard deviation is zero, so there is nothing to divide by. The mean is subtracted and the result is left as it is.

- **Which ones:** channels 9 and 12 on SMD's machine 3-11, and SWaT's pump P301.
- **Example:** P301 is always 1 in the base segment and later switches to 2. Scaled, it goes from 0 to 1: the change stays visible, at a normal size.
- **Not the same as channels constant in the whole training file,** which are dropped ([before dividing](segment-sizes.md#before-dividing)).

### Values beyond 10: compress them

In both tasks, after the scaler, a value $x$ of up to 10 standard deviations stays as it is. A larger one is compressed with a logarithm, keeping its sign:

$$x \;\to\; \mathrm{sign}(x) \cdot 10\,\bigl(1 + \ln(|x| / 10)\bigr) \qquad \text{if } |x| > 10$$

| Scaled value | 5 | 10 | 30 | 100 | 4,000 |
|---|---|---|---|---|---|
| Compressed | 5 | 10 | 21 | 33 | 70 |

- **Why:** otherwise one such channel decides the training error almost alone, and in anomaly detection the score of a step too.
- **Why not cut at 10:** in forecasting, the values to predict would be lost. In anomaly detection, the share of normal test rows with a channel beyond 10 is 100%, 88% and 82% on three of the five SMD machines. Those channels would become flat lines, hiding any anomaly in them. Compressed, a larger value stays larger and changes stay visible.
- **It leaks nothing:** the formula is fixed and the same for every channel.
- **The order:** the scaler, then the compression, then the per-window normalization inside the model. The training error, and the anomaly score, are measured on the compressed series, after the per-window normalization is undone.
- **Forecasts are converted back before they are scored.** The compression can be undone exactly: a compressed value $y$ beyond 10 becomes $\mathrm{sign}(y) \cdot 10\,e^{|y|/10 - 1}$. Metrics are then computed on the scaled series, as in the papers ([metrics](metrics.md#forecasting)).
- **What it costs in forecasting:** beyond 10, a small error on the compressed series grows when converted back, in proportion to the value.

#### Why not measure the error on the normalized window

In forecasting, the training error could instead be measured on each normalized window, where every channel is divided by its own spread. It was compared with compression by how the error splits among the channels, for a simple forecast that repeats the mean of the input window, over the training parts of the data dumps (default sizes, default cut). The table gives the share of the largest channel; lower is better:

| Dataset | Channels | Nothing done | Normalized window | Compression |
|---|---|---|---|---|
| ETTh1 | 7 | 25% | 17% | 25% |
| ETTh2 | 7 | 60% | 100% | **38%** |
| Weather | 21 | 23% | 93% | **12%** |
| Exchange rate | 8 | 72% | 100% | **42%** |
| Traffic | 862 | 4% | 2% | 2% |

Many windows are almost flat, such as hours without rain, and dividing by almost nothing makes a later change enormous. A minimum size to divide by helps only when it is as large as 1 standard deviation, and then does no better than compression.
