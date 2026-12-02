# Forecast evaluation

**In one sentence:** a forecasting benchmark slides a window of look-back plus horizon through the test period, one step at a time, and averages the squared and absolute errors over every window, every horizon step and every channel, on normalized data, giving one MSE (mean squared error) and one MAE (mean absolute error) per horizon.

- **Builds on:**
  - [Regression errors](../../evaluation/regression-errors.md)
  - [Forecasting](../tasks/forecasting.md)
  - [Windows](../data-preparation/windows.md)
  - [Splitting](../data-preparation/splitting.md)
  - [Normalization in time series](../data-preparation/normalization.md)
- **Used by:** the [method](../../../method/README.md).

## Words used here

| Word | What it is |
|---|---|
| **Look-back** $L$ | the past steps the model is given; also called the context ([windows](../data-preparation/windows.md#windows-for-forecasting)) |
| **Horizon** $H$ | how many future steps the model predicts at once |
| **Forecast origin** | the last step the model has seen; the forecast starts right after it |
| **Channel** | one variable of a multivariate series, e.g. the temperature or the power load |
| **Test window** | one look-back plus the horizon that follows it, cut from the test period |

## The idea

A forecast is judged by its **errors** on data the model has never seen ([regression errors](../../evaluation/regression-errors.md)). A long-term forecaster, though, doesn't give one number: it gives $H$ steps for each of $C$ channels, and it can be asked from any point of the test period.

So a benchmark has to decide how to turn all of that into one number. The common recipe, used by the TSLib (Time-Series-Library) benchmark and by TimesNet, makes four choices:

1. **Normalize** each channel with statistics from the training part only.
2. **Slide** a test window through the whole test period, one step at a time.
3. **Average** the errors over the windows, the horizon steps and the channels: one MSE and one MAE.
4. **Repeat for each horizon**, typically 96, 192, 336 and 720 steps, each a separate run.

The sections below take these in turn.

## Look-back and horizons

The usual long-term setting is a **look-back of 96 steps** and **horizons of 96, 192, 336 and 720 steps**; the small ILI (influenza-like illness) dataset uses a look-back of 36 and horizons of 24 to 60 ([wang2026deep](../../../literature/wang2026deep.md), p. 12; [wu2023timesnet](../../../literature/wu2023timesnet.md), Table 2 caption, p. 7).

- **Each horizon is its own experiment:** the model is trained to output $H$ steps, so a 96-step model and a 720-step model are different models.
- **The look-back matters:** the long-term results depend strongly on it, so TSLib also reports a second set of runs where the look-back is searched in $\{96, 192, 336, 512\}$ together with the other hyperparameters ([wang2026deep](../../../literature/wang2026deep.md), pp. 12–13).
- **Short-term forecasting is scored differently:** on the M4 data, with percentage and scaled errors (SMAPE, symmetric mean absolute percentage error, and MASE, mean absolute scaled error) instead of MSE and MAE ([forecasting](../tasks/forecasting.md)). This doc covers the long-term setting.

## Rolling through the test period

Why it matters: one forecast from one origin is one lucky or unlucky draw. Scoring from every possible origin uses the whole test period.

The series is split by time into training, validation and test parts ([splitting](../data-preparation/splitting.md)); in TSLib, "the raw data is partitioned into separate windows for training, validation, and testing" ([wang2026deep](../../../literature/wang2026deep.md), p. 11). On the test part:

![Top: a series split by time into training, validation and test parts. Bottom: test windows, each a look-back (given) followed by a horizon (scored); the first window's look-back lies before the test period, and each following window starts one step later, up to the last window, which ends with the test period](assets/forecast-rolling-windows.png)

- **Every step is a forecast origin.** The window moves one step at a time, so consecutive windows share all but one step. In the TSLib code, the test windows start at every position, and the first one's look-back reaches back before the test period, so that the first test step can be forecast too ([TSLib, data_loader.py][tslib-loader], lines 63 and 114–115).
- **The model is trained once.** It is not updated between windows. This differs from **time-series cross-validation**, also called "evaluation on a rolling forecasting origin", where the model is fitted again at each origin on everything before it ([FPP3, 5.10][fpp-tscv]; [splitting](../data-preparation/splitting.md#mitigations)).
- **The number of windows shrinks as the horizon grows:** a test period of $T$ steps gives $T - H + 1$ windows when each look-back may start before it. FPP3 advises a test set "at least as large as the maximum forecast horizon required" ([FPP3, 5.8][fpp-accuracy]).

## Averaging: windows, steps, channels

Why it matters: the single number hides three averages, and two results are comparable only if they average the same things.

With $N$ test windows, $H$ horizon steps and $C$ channels, the benchmark MSE is the plain mean of every squared error ([TSLib, metrics.py][tslib-metrics]):

$$\text{MSE} = \frac{1}{N\,H\,C} \sum_{n=1}^{N} \sum_{h=1}^{H} \sum_{c=1}^{C} \left(\hat{y}_{n,h,c} - y_{n,h,c}\right)^2$$

and the MAE is the same with absolute errors. Every channel and every step ahead counts the same, so a step 700 steps ahead weighs as much as the first one.

## On normalized data

Why it matters: channels have different units and ranges. Averaged raw, the channel with the largest values decides the result ([scale dependence](../../evaluation/regression-errors.md#scale-dependence)).

So the errors are computed **after** standard scaling, each channel with the mean and standard deviation of its training part ([normalization](../data-preparation/normalization.md#per-channel)):

- in the TSLib code, the scaler is fitted on the training part and applied to the whole series (data_loader.py, lines 74–77);
- the forecasts are transformed back to the original units only if the `--inverse` option is set, which is off by default ([TSLib, run.py][tslib-run], line 41; [exp_long_term_forecasting.py][tslib-lt], lines 204–209).

The mean cancels out in an error, so a normalized error is the raw error divided by the channel's training standard deviation: an MSE of 0.4 means a squared error of 0.4 standard deviations squared, on average.

### A worked example

One test window, a horizon of 3 steps, two channels. The training part gave a standard deviation of 5 for the temperature and 100 for the power load.

| Channel | True values | Forecast | Raw errors | Normalized errors (raw ÷ standard deviation) |
|---|---|---|---|---|
| Temperature (°C) | 22, 24, 25 | 21, 22, 22 | 1, 2, 3 | 0.2, 0.4, 0.6 |
| Power load (kW) | 600, 550, 450 | 580, 600, 500 | 20, −50, −50 | 0.2, −0.5, −0.5 |

- **Raw MSE:** $(1 + 4 + 9 + 400 + 2500 + 2500) / 6 = 902.3$. The temperature contributes 14 of the 5,414: the number is all about the power load.
- **Normalized MSE:** $(0.04 + 0.16 + 0.36 + 0.04 + 0.25 + 0.25) / 6 = 1.10 / 6 = 0.18$. The two channels now contribute about equally (0.56 and 0.54).
- **Normalized MAE:** $(0.2 + 0.4 + 0.6 + 0.2 + 0.5 + 0.5) / 6 = 2.4 / 6 = 0.40$.

A benchmark would repeat this for every test window and average.

## The error grows with the horizon

"The forecast error increases as the forecast horizon increases, as we would expect" ([FPP3, 5.10][fpp-tscv]): the further ahead, the less the past says about the future ([forecasting](../tasks/forecasting.md)).

![Left: the squared error of a toy linear forecaster per step ahead, rising from about 0.06 at the first step to about 0.7 beyond 400 steps; the MSE over the first H steps is 0.414 for H = 96, 0.488 for 192, 0.572 for 336 and 0.648 for 720. Right: one test window with H = 720: the forecast follows the daily rhythm but not the slow wandering of the level](assets/forecast-error-horizon.png)

The figure scores a toy forecaster as a benchmark would: one linear map from the last 96 steps to the next 720, fitted by least squares on the training part of a standardized synthetic series (a daily and a weekly rhythm, a slowly wandering level, and noise).

- **Left:** the error per step ahead rises fast over the first hundred steps, then levels off. Each horizon's MSE averages the first $H$ steps, so the reported numbers grow with $H$: 0.414, 0.488, 0.572, 0.648.
- **Right:** far ahead, the forecast keeps the rhythm but can't know where the level will wander.
- **Averaging hides the shape:** the H = 720 number mixes the good first steps with the poor later ones.

Real benchmark results show the same trend. TimesNet's MSE on one electricity-transformer dataset (ETTm1) is 0.338, 0.374, 0.410 and 0.478 for horizons 96 to 720, and on the exchange-rate dataset 0.107 rising to 0.964 ([wu2023timesnet](../../../literature/wu2023timesnet.md), Table 13, p. 21). It is a tendency, not a law: on ILI the same model scores 2.317, 1.972, 2.238 and 2.027 for horizons 24 to 60.

## What makes numbers comparable

A benchmark number is comparable with another only if they were produced the same way. Each item below changes the number on its own:

| Choice | Why it changes the number |
|---|---|
| **Look-back** | results depend strongly on it ([wang2026deep](../../../literature/wang2026deep.md), p. 12) |
| **Horizon** | errors grow with it, so compare the same $H$, or the same set of $H$ averaged |
| **Normalization and inverse** | normalized and original units give different numbers; only the scaled ones are comparable across channels |
| **Split and test period** | a different test stretch is a different exam ([splitting](../data-preparation/splitting.md)) |
| **Channels** | predicting all channels or one target channel averages different errors |
| **MSE or MAE** | they reward different forecasts ([regression errors](../../evaluation/regression-errors.md#mae-or-rmse)) |
| **Averaging across datasets or horizons** | TimesNet reports averages over the four horizons ([wu2023timesnet](../../../literature/wu2023timesnet.md), Table 2, p. 7); the TSLib survey reports only averages over datasets ([wang2026deep](../../../literature/wang2026deep.md), Figure 9, p. 12) |
| **Runs and seeds** | one run is one draw ([comparing results](../../evaluation/comparing-results.md)) |

Even inside one paper the settings can drift: TimesNet marks two baselines as having "some mismatches between our input-output setting and their papers" ([wu2023timesnet](../../../literature/wu2023timesnet.md), Table 13 footnote, p. 21). TSLib's answer is to train and test every model "based on the same training strategies and test sets" ([wang2026deep](../../../literature/wang2026deep.md), p. 11).

## Key points

- A benchmark scores a forecaster by **sliding a window** (look-back, then horizon) through the test period **one step at a time**, with the model trained once.
- The reported **MSE and MAE** average every squared or absolute error: over the test windows, the **horizon steps** and the **channels**, all weighted equally.
- The errors are computed on **standardized data**, with training statistics, so every channel counts alike; a normalized error is the raw error over the channel's standard deviation.
- Results are reported **per horizon**, commonly 96, 192, 336 and 720 after a look-back of 96; the error usually **grows with the horizon**.
- Numbers compare only with the **same** look-back, horizon, scaling, split, channels and measure.

## Sources

- [wang2026deep](../../../literature/wang2026deep.md): the TSLib benchmark protocol, look-back and horizons, look-back searching (pp. 11–13), results averaged over datasets (Figure 9, p. 12).
- [wu2023timesnet](../../../literature/wu2023timesnet.md): input and prediction lengths (Table 2 caption, p. 7), results averaged over horizons (Table 2, p. 7), per-horizon results and the mismatch footnote (Table 13, p. 21).
- Time-Series-Library (TSLib), public code at commit `4e938a17` (see [thuml2026time](../../../literature/thuml2026time.md)): [data_loader.py][tslib-loader] (training-only scaling, lines 74–77; test windows at every position, lines 63 and 114–115), [utils/metrics.py][tslib-metrics] (MSE and MAE as plain means), [run.py][tslib-run] (`--inverse` off by default, line 41), [exp_long_term_forecasting.py][tslib-lt] (inverse transform only when asked, lines 204–209). Read on 2026-12-02.
- Hyndman, R. J., & Athanasopoulos, G., *Forecasting: Principles and Practice*, 3rd ed.:
  - [Section 5.8, Evaluating point forecast accuracy][fpp-accuracy]: the size of the test set. Read on 2026-12-02.
  - [Section 5.10, Time series cross-validation][fpp-tscv]: the rolling forecasting origin, and the error growing with the horizon. Read on 2026-12-02.

[tslib-loader]: https://github.com/thuml/Time-Series-Library/blob/4e938a17/data_provider/data_loader.py
[tslib-metrics]: https://github.com/thuml/Time-Series-Library/blob/4e938a17/utils/metrics.py
[tslib-run]: https://github.com/thuml/Time-Series-Library/blob/4e938a17/run.py
[tslib-lt]: https://github.com/thuml/Time-Series-Library/blob/4e938a17/exp/exp_long_term_forecasting.py
[fpp-accuracy]: https://otexts.com/fpp3/accuracy.html
[fpp-tscv]: https://otexts.com/fpp3/tscv.html
