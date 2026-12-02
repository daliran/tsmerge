# Drift in time series

**In one sentence:** a series changes all the time, but a trend or a seasonality that carries on is a pattern a model can learn, while drift is a change in the rules that produce the series; for forecasting, drift splits into a change of the values themselves (temporal shift), which per-window normalization largely removes, and a change of how the future follows from the past (concept drift), which it can't.

- **Builds on:**
  - [Distribution shift](../../drift/distribution-shift.md)
  - [Kinds of drift](../../drift/kinds-of-drift.md)
  - [Stationarity](../structure/stationarity.md)
  - [Forecasting](../tasks/forecasting.md)
  - [Anomaly detection in time series](../tasks/anomaly-detection.md)
  - [Normalization in time series](../data-preparation/normalization.md)
- **Used by:** [Continual learning in time series](../learning/continual-learning-in-time-series.md), [Model selection in time series](../evaluation/model-selection-in-time-series.md), the [method](../../../method/README.md).

## Words used here

- **Look-back** and **horizon:** the past steps a forecaster is given, and the future steps it must produce ([forecasting](../tasks/forecasting.md#the-task)).
- **Marginal distribution:** how the values of one quantity are spread, on their own: their level, their spread, how often each value occurs.
- **Conditional distribution:** how one quantity is spread *given* another, e.g. the next day's values given the last week's. It describes the rule that links them.
- **Driver** (exogenous variable): another series that influences the one being forecast, e.g. the outside temperature for a building's power load.

## The idea

In the generic setting, drift means new data differ from the training data ([distribution shift](../../drift/distribution-shift.md)). In a series that is not enough, because a series is *expected* to change: it rises, it repeats every day, its level wanders. Most real series are not [stationary](../structure/stationarity.md), and that alone is no problem for a forecaster.

The useful question is: **does the rule that produces the series still hold?**

An office's electricity use is an everyday example:

- **year after year it grows** as the company hires: a trend;
- **every day it peaks in the afternoon,** every weekend it drops: seasonality;
- both continue, so a model that learned them keeps forecasting well;
- **then the company moves to remote work.** The afternoon peak shrinks, weekdays look like weekends. The rule changed: that is drift, and a model trained before it is now wrong.

## Patterns, non-stationarity and drift

| | What changes | Does the rule hold? | For a forecaster |
|---|---|---|---|
| **Trend** | the level, steadily | yes: the direction carries on | learnable from the past |
| **Seasonality** | the expected value, by hour, day or month, at a fixed period | yes: the cycle repeats | learnable from the past |
| **Non-stationarity** | any statistic over time (mean, spread, autocorrelation) | maybe: it includes trends and seasons, and also drift | says only that the statistics move, not whether that is predictable |
| **Drift** | the process itself: a new level, a new rhythm, a new link between series | no | what was learned stops holding |

(Trend and seasonality from [patterns](../structure/patterns.md); non-stationarity from [stationarity](../structure/stationarity.md); drift as a change over time of the distribution a model learned from, from [lu2018learning](../../../literature/lu2018learning.md), pp. 2–3.)

So a non-stationary series isn't necessarily drifting, and the table's last two rows overlap: drift is the unpredictable part of non-stationarity. The names are not used consistently: one forecasting paper calls changes in a series' own "mean, variance, and autocorrelation structure" non-stationarity, or temporal drift ([anon2026tackling](../../../literature/anon2026tackling.md), p. 1).

![Four hourly series of 40 days, each with the mean of the last 48 steps, and the error of a linear forecaster fitted on the first 15 days. Stationary noise: error 0.09 before day 21 and 0.11 after. Trend and seasonality, whose mean keeps climbing: error 0.10 before and 0.21 after. A level shift of 3 at day 21: error 0.11 before and 1.75 after, with a peak near 10 right after the shift. A new rhythm at day 21, the period going from 24 to 16 hours: error 0.08 before and 0.62 after](assets/what-changes.png)

The figure fits one forecaster on the first 15 days of each series (a linear map from the last 48 hours to the next 24) and tracks its error. The error columns compare forecasts made after the fitting period but before day 21 with those made after it:

- **Stationary (row 1):** the error stays low throughout.
- **Trend and seasonality (row 2):** the series is not stationary (its mean climbs all along), yet the error stays low; it creeps up a little as the values rise beyond anything seen in fitting.
- **Level shift (row 3):** the mean jumps once. The error jumps sixteenfold and stays high.
- **New rhythm (row 4):** the mean doesn't move at all, so the mean alone would never show this drift; the error rises almost eightfold.

The mean moves in rows 2 and 3 alike, but only row 3 is drift. And row 4 drifts with a flat mean. What tells them apart is whether the model's learned rule still works. (The numbers are from this synthetic example; how much each change hurts depends on the model.)

## Two shifts specific to forecasting

A forecaster maps a look-back window to a horizon window. Two different things can change over time, and a forecasting paper names them, building on the general distinction between a change of the inputs and a change of the rule ([distribution shift](../../drift/distribution-shift.md#three-things-that-can-change)):

| | Temporal shift | Concept drift |
|---|---|---|
| **Definition** | "the marginal probability distributions changing over time, while the conditional distributions are the same" | "the conditional distributions changing over time, while the marginal probability distributions are the same" |
| **Other names** | "virtual shift" | "real concept drift" |
| **In a forecasting window** | the values of the look-back and of the horizon are spread differently, e.g. a different mean and variance | the link between a driver and the target changes |
| **Where it occurs** | "on any given time series data", target or driver | it "involves multiple correlated time series and is not an inherent issue in univariate time series analysis" |
| **Common remedy** | per-window normalization (below) | not solved by normalization |

(Definitions 2.1 and 2.2 and the other names from [anon2026tackling](../../../literature/anon2026tackling.md), p. 2; the forecasting view from Appendix B, p. 13; the remedy from pp. 2–3, p. 5. The general names "virtual drift" and "actual drift" for the same split: [lu2018learning](../../../literature/lu2018learning.md), p. 3.)

Written with the look-back $\mathbf{Y}^L$, the horizon $\mathbf{Y}^H$ and a driver's look-back $\mathbf{X}^L$, the paper's two examples are ([anon2026tackling](../../../literature/anon2026tackling.md), p. 2):

- **temporal shift:** $\mathrm{P}(\mathbf{Y}^H) \neq \mathrm{P}(\mathbf{Y}^L)$: the horizon's values are spread differently from the look-back's;
- **concept drift:** $\mathrm{P}(\mathbf{Y}^H_i \mid \mathbf{X}^L_i) \neq \mathrm{P}(\mathbf{Y}^H_j \mid \mathbf{X}^L_j)$ for some times $i$ and $j$: the same driver history is followed by a different future.

![Top: a driver x and a target y with y equal to twice x plus noise; at step 200 both jump to a higher level with a wider spread; plotted against each other, the points before and after lie on the same line, the later ones further up. Bottom: the same driver, unchanged in level and spread; at step 200 y switches from twice x to minus twice x; plotted against each other, the points form two crossing lines](assets/temporal-vs-concept.png)

- **Temporal shift (top):** both series move to new values, but every point still lies on the same line $y = 2x$. A model that learned the line, and is fed values in a scale it knows, still works.
- **Concept drift (bottom):** the values look the same before and after, but the line itself turns: a rise in $x$ used to bring a rise in $y$, now a fall. Nothing in the values alone reveals it; only the pairs do.

**What the two names leave out.** In that paper's definitions the condition is always the driver $\mathbf{X}$; a change in how a series follows its *own* past, such as the new rhythm in row 4 above, is a change of a conditional distribution too, but falls under neither name as defined ([anon2026tackling](../../../literature/anon2026tackling.md), pp. 2–3, p. 13; this reading is ours). In real data, the two kinds also "co-exist" ([anon2026tackling](../../../literature/anon2026tackling.md), p. 9).

## Per-window normalization against temporal shift

Many forecasters remove temporal shift before the model sees the data. The best-known form is **RevIN** (reversible instance normalization), introduced against exactly this problem ([Kim et al., 2022][revin-page]):

> "Statistical properties such as mean and variance often change over time in time series, i.e., time-series data suffer from a distribution shift problem."

### How it works

For every input window, and each channel separately ([Kim et al., 2022][revin-page]; [RevIN code][revin-code]; [wang2026deep](../../../literature/wang2026deep.md), p. 3, Eq. 1):

1. **Measure:** compute the window's mean $\mu$ and standard deviation $\sigma$.
2. **Normalize:** $\tilde{x} = (x - \mu)/\sigma$, then a learned scale $\gamma$ and shift $\beta$, one pair per channel: $\gamma \tilde{x} + \beta$.
3. **Forecast** in this normalized scale.
4. **Denormalize the output:** undo the learned scale and shift, then multiply by the *input window's* $\sigma$ and add its $\mu$.

The method is "symmetrically structured to remove and restore the statistical information of a time-series instance" ([Kim et al., 2022][revin-page]). Without the learned $\gamma$ and $\beta$ it is plain instance normalization, which PatchTST applies to each channel "to help mitigating the distribution shift effect between the training and testing data" ([Nie et al., 2023][patchtst], p. 5). It is the same per-window normalization discussed in [normalization in time series](../data-preparation/normalization.md#once-or-for-every-window).

### A worked example

Two four-step windows of the same daily wave, one before a drift and one after the level tripled and the swings doubled:

| | Window | Mean $\mu$ | Std. dev. $\sigma$ | Normalized |
|---|---|---|---|---|
| **Before** | 9, 10, 11, 10 | 10 | $\sqrt{0.5} \approx 0.71$ | −1.41, 0, 1.41, 0 |
| **After** | 29, 31, 33, 31 | 31 | $\sqrt{2} \approx 1.41$ | −1.41, 0, 1.41, 0 |

(Standard deviation over the window: for "before", the squared deviations are 1, 0, 1, 0, whose mean is 0.5.)

1. **The model sees the same input twice:** after normalizing, the two windows are identical. Whatever the model learned on the first applies to the second.
2. **It predicts the wave goes on:** next normalized value −1.41.
3. **Denormalize:** before, $10 + 0.71 \times (-1.41) = 9$; after, $31 + 1.41 \times (-1.41) = 29$. Both correct, though the model never saw values near 30.

Now a concept drift: the window after is again 9, 10, 11, 10, but the wave has reversed, and the true next value is 11. Normalizing gives the same input, the model again answers 9, and it is wrong: normalization can't tell that the rule changed.

### Fitted for real

![Three test periods for a forecaster that predicts 6 steps of a target y, which follows a driver x 6 steps later. Like training: the raw model MSE 0.17, the per-window normalized one 0.21. Temporal shift, level 30 and spread 2 instead of 10 and 1: the raw model forecasts near 10, MSE 384.44; the normalized one follows the truth, MSE 0.85. Concept drift, y now moving opposite to x: both forecast a rise while y falls, MSE 2.63 and 2.62](assets/window-normalization.png)

The figure uses a simple learned forecaster: it finds the 5 training windows closest to the current one and averages what followed them, so, like most networks, it can only answer with values it has seen. It is fitted once, on a period at level 10 with spread 1, in two versions: on the raw values, and on windows normalized as above (without the learned scale and shift).

- **Like training:** both do well.
- **Temporal shift:** the raw model still answers around 10, the level it knows: an error of 384. Normalized, the same model is fine: 0.85, which is its training error of 0.21 times 4, since a spread twice as large makes squared errors four times larger.
- **Concept drift:** both fail alike (2.63 and 2.62): they copy the rule they learned, and the rule is gone.

### What it can't do

- **Concept drift is left to the model.** A forecasting paper that targets concept drift still applies RevIN first, calling the handling of temporal shift "a prerequisite for effectively managing concept drift" ([anon2026tackling](../../../literature/anon2026tackling.md), p. 5). The rest has to come from the model or from retraining it ([responding to drift](../../drift/responding-to-drift.md)).
- **The horizon is assumed to share the look-back's level.** The output is restored with the *input window's* mean and spread; if the series moves strongly within the horizon, the model must predict that movement itself.
- **It removes information.** Each window's level and spread are gone from the model's view; when the level itself matters, that is a loss. Removing too much is called over-stationarization, and the Non-stationary Transformer adds an attention mechanism against it ([wang2026deep](../../../literature/wang2026deep.md), p. 9).

A lighter variant is NLinear's: subtract the window's last value before the model and add it back after, "a simple normalization for the input sequence" for "when there is a distribution shift in the dataset" ([Zeng et al., 2022][dlinear], p. 4).

## In anomaly detection

For an anomaly detector, drift changes what "normal" means, which cuts both ways ([distribution shift](../../drift/distribution-shift.md#in-anomaly-detection); [cao2023anomaly](../../../literature/cao2023anomaly.md), pp. 2–3):

- **false alarms:** normal behavior under new conditions looks unfamiliar and gets flagged;
- **missed anomalies:** an anomaly that shares the look of the training data can go unnoticed.

Per-window normalization helps against the first, but hides anomalies that move a whole window's level or spread ([normalization in time series](../data-preparation/normalization.md#in-anomaly-detection)). So in anomaly detection, a slow drift and a level-shift anomaly can look alike, and telling them apart is the hard part.

## Key points

- A series is expected to change; **trend and seasonality** are patterns that carry on and can be learned. **Drift** is a change in the rules that produce the series.
- **Non-stationary is not the same as drifting:** a steady trend is non-stationary but predictable; a new rhythm can drift with a flat mean.
- **Temporal shift:** the values move (marginal distributions), the rule stays. **Concept drift:** the rule linking a driver to the target changes (conditional distributions), the values may not.
- **Per-window normalization** (RevIN: normalize each window, forecast, restore the window's mean and spread) removes most temporal shift: two windows that differ only in level and spread become the same input.
- It **can't fix concept drift**, assumes the horizon keeps the look-back's level, and removes each window's level, which can hide anomalies.

## Sources

- Kim, T., Kim, J., Tae, Y., Park, C., Choi, J.-H., & Choo, J. (2022), Reversible Instance Normalization for Accurate Time-Series Forecasting against Distribution Shift, ICLR 2022, [OpenReview][revin]. The paper's PDF on OpenReview could not be fetched (it requires a browser check); the abstract was read on the authors' [project page][revin-page] and the method in their [official code][revin-code]: the motivation, the learnable affine transformation, removing and restoring a window's statistics, the order of the steps. Read on 2026-12-02.
- Nie, Y., Nguyen, N. H., Sinthong, P., & Kalagnanam, J. (2023), [A Time Series is Worth 64 Words: Long-term Forecasting with Transformers][patchtst], ICLR 2023, arXiv:2211.14730 (v2): instance normalization against distribution shift (p. 5). Read on 2026-12-02.
- Zeng, A., Chen, M., Zhang, L., & Xu, Q. (2022), [Are Transformers Effective for Time Series Forecasting?][dlinear], arXiv:2205.13504 (v3): NLinear (p. 4). Read on 2026-12-02.
- [anon2026tackling](../../../literature/anon2026tackling.md): non-stationarity as "temporal drift" (p. 1), temporal shift and concept drift with their formal reading (p. 2), normalization as the remedy for temporal shift (pp. 2–3, p. 5), the two co-existing (p. 9), the distinction in words (Appendix B, p. 13).
- [lu2018learning](../../../literature/lu2018learning.md): drift as a change of the distribution over time (pp. 2–3), virtual and actual drift (p. 3).
- [wang2026deep](../../../literature/wang2026deep.md): the per-window normalization formula (p. 3, Eq. 1), over-stationarization (p. 9).
- [cao2023anomaly](../../../literature/cao2023anomaly.md): false alarms and missed anomalies under shift (pp. 2–3).

[revin]: https://openreview.net/forum?id=cGDAkQo1C0p
[revin-page]: https://seharanul17.github.io/RevIN/
[revin-code]: https://github.com/ts-kim/RevIN
[patchtst]: https://arxiv.org/abs/2211.14730
[dlinear]: https://arxiv.org/abs/2205.13504
