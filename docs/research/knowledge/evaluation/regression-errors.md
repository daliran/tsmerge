# Regression errors

**In one sentence:** when a model predicts numbers, its errors are summarized by their average size (the mean absolute error, the mean squared error and its square root), by errors without units when series on different scales are compared, or by the share of variation the model explains (R²).

- **Builds on:** nothing: a starting point.
- **Used by:**
  - [Comparing results](comparing-results.md)
  - [Forecasting](../time-series/tasks/forecasting.md)
  - [Imputation](../time-series/tasks/imputation.md)
  - [Forecast evaluation](../time-series/evaluation/forecast-evaluation.md)

## Errors and their averages

A **forecast error** is "the difference between an observed value and its forecast" ([FPP3, 5.8][fpp-accuracy]), written $e_t$. The same holds for any predicted number, e.g. an imputed value.

Accuracy "can only be determined by considering how well a model performs on new data" ([FPP3, 5.8][fpp-accuracy]).

The errors are summarized by:

| Measure | Formula | Note |
|---|---|---|
| **MAE** (mean absolute error) | average of $\lvert e_t \rvert$ | in the units of the data |
| **MSE** (mean squared error) | average of $e_t^2$ | in squared units; punishes large errors more than small ones |
| **RMSE** (root mean squared error) | $\sqrt{\text{MSE}}$ | back in the units of the data; still punishes large errors more |

FPP3 defines MAE and RMSE ([FPP3, 5.8][fpp-accuracy]); MSE is RMSE before the square root, and its units are the square of the data's ([Mean squared error][mse]).

### MAE or RMSE

- **MAE** is "easy to both understand and compute": an MAE of 2 means the predictions are off by 2 units on average ([FPP3, 5.8][fpp-accuracy]).
- **RMSE** (and MSE) weigh large errors more: one error of 10 counts as much as a hundred errors of 1.
- They reward different predictions: minimizing the MAE "will lead to forecasts of the median, while minimising the RMSE will lead to forecasts of the mean" ([FPP3, 5.8][fpp-accuracy]).

![Two sets of ten errors. Left: ten errors of 1, MAE 1.00, RMSE 1.00. Right: nine errors of 0 and one of 10, MAE 1.00, RMSE 3.16](assets/mae-vs-rmse.png)

The two sets of errors above have the same MAE, 1: the average size is the same. But the RMSE is 1 for ten small misses and 3.16 for one big miss: squaring makes the big error count a hundred times more than an error of 1, so RMSE sees it.

So the two answer different questions:

- **MAE:** how far off are the predictions, typically?
- **RMSE:** are there large misses? When RMSE is much larger than MAE, a few errors are much bigger than the rest.

So MAE suits a reader who wants a typical error in plain units; RMSE or MSE suit cases where large misses are much worse than small ones.

## Scale dependence

All three are **scale-dependent**: they are computed from the errors alone, which are on the scale of the data.

FPP3 says this of measures based only on $e_t$, naming MAE and RMSE: they "cannot be used to make comparisons between series that involve different units" ([FPP3, 5.8][fpp-accuracy]).
The same holds for MSE, which is built from the same errors.

An MAE of 2 is small for a series in the thousands and large for one between 0 and 1. And an error in degrees can't be compared with one in euros.

One way to get a common scale is to compute the errors on normalized data ([normalization](../time-series/data-preparation/normalization.md)).
The numbers then depend on the scaling used, and are comparable only with results that use the same one.

## Scale-free errors

The other way is to make the errors themselves unit-free, by dividing them by something on the same scale ([FPP3, 5.8][fpp-accuracy]).

### Percentage errors

Divide each error by the true value: $p_t = 100\, e_t / y_t$. The usual summary is the **MAPE** (mean absolute percentage error), the average of $\lvert p_t \rvert$ ([FPP3, 5.8][fpp-accuracy]). It reads simply: a MAPE of 5 means the predictions are off by 5% on average.

It is easy to read, but has three problems ([FPP3, 5.8][fpp-accuracy]):

- **true values at or near zero:** the MAPE becomes infinite, undefined, or extreme;
- **it needs a meaningful zero:** a percentage error on temperatures in Celsius makes no sense, since 0 °C is an arbitrary point;
- **it is not symmetric:** it puts "a heavier penalty on negative errors than on positive errors", i.e. on predictions that are too high.

![Left: the same error of 1, as a percentage of true values 100, 50, 10, 2 and 0.5: 1%, 2%, 10%, 50%, 200%. Right: a forecast of 100, off by 50 both times: 33% when the true value is 150 (forecast too low), 100% when it is 50 (forecast too high)](assets/mape-problems.png)

- **Left:** the same error of 1 is 1% of a true value of 100, but 200% of a true value of 0.5. A series that passes near zero gets a few huge percentages that dominate the average.
- **Right:** a forecast of 100 is off by 50 in both cases, but the percentage divides by the true value: 50/150 = 33% when the forecast is too low, 50/50 = 100% when it is too high.

A "symmetric" version, the **sMAPE**, is still widely used, but it is unstable near zero and can be negative; FPP3 cites a recommendation that it not be used ([FPP3, 5.8][fpp-accuracy]).

### Scaled errors

Divide each error by the error of a simple baseline: the average error, on the training data, of the **naive forecast** that predicts each value as the previous one ([FPP3, 5.8][fpp-accuracy]). The **MASE** (mean absolute scaled error) is the average of these scaled errors:

- **below 1:** the model does better than the naive forecast;
- **above 1:** it does worse.

For seasonal data, the baseline repeats the value from one season before ([FPP3, 5.8][fpp-accuracy]).

![A rhythmic series: on the training part, the naive forecast, each value predicted as the previous one, has an average error of 0.86; on the new data, the model, which follows the rhythm, has an average error of 0.38; MASE = 0.38 / 0.86 = 0.44](assets/mase-example.png)

In the figure:

1. **The baseline:** on the training data, the naive forecast (dashed), each value predicted as the previous one, is off by 0.86 on average.
2. **The model:** on new data, it is off by 0.38 on average.
3. **MASE** $= 0.38 / 0.86 = 0.44$: the model's errors are less than half those of the naive forecast.

A MASE of 0.44 reads the same whatever the units of the series, which is what makes it comparable across series.

The MASE has none of the MAPE's problems with zeros, and answers a practical question: does the model beat the simplest possible forecast?

## Coefficient of determination

**R²**, the **coefficient of determination**, compares the model's errors with those of the simplest constant prediction, the average of the true values $\bar{y}$ ([scikit-learn, model evaluation][sk-r2]):

$$R^2 = 1 - \frac{\sum_i (y_i - \hat{y}_i)^2}{\sum_i (y_i - \bar{y})^2}$$

It is the share of the variation in the data that the model accounts for ([FPP3, 7.2][fpp-r2]):

- **1:** perfect predictions;
- **0:** no better than always predicting the average;
- **below 0:** worse than that, which can happen on new data ([scikit-learn, `r2_score`][sk-r2-fn]).

The numerator is the MSE times the number of items, the denominator the variance of the true values times the same number. So on a given set of data, R² is the MSE rescaled by the data's variance: a lower MSE always means a higher R².

**Why it's rarely used to judge predictions.** R² is used "frequently, though often incorrectly, in forecasting" ([FPP3, 7.2][fpp-r2]):

- measured on the training data, it "measures how well the model fits the historical data, but not how well the model will forecast future data" ([FPP3, 7.5][fpp-select]);
- on the training data it never goes down when an input is added, even an irrelevant one, which leads to overfitting ([FPP3, 7.2][fpp-r2]; [FPP3, 7.5][fpp-select]);
- there is no general rule for what a good value is: it depends on the data ([FPP3, 7.2][fpp-r2]).

"Validating a model's forecasting performance on the test data is much better than measuring the R² value on the training data" ([FPP3, 7.2][fpp-r2]).

## Which one to choose

| Goal | Measure |
|---|---|
| A typical error, in the data's units, easy to explain | MAE |
| Large errors much worse than small ones | RMSE or MSE |
| Compare series with different units or scales | MASE (or MAPE, if no true value is near zero and the zero is meaningful) |
| Know whether the model beats the simplest forecast | MASE |
| Say how much of the variation is explained | R², on test data only |

Whatever the measure, compute it on data the model has never seen.

## Key points

- **MAE** averages $\lvert e_t \rvert$, in the units of the data; **MSE** averages $e_t^2$, in squared units, and punishes large errors more; **RMSE** is its square root, back in the data's units.
- All three are **scale-dependent**: compare only results in the same units and the same scaling.
- **Scale-free errors** remove the units: **MAPE** divides by the true value (breaks near zero), **MASE** by the error of the naive forecast (below 1 means better than naive).
- **R²** is the share of variation explained: 1 is perfect, 0 is no better than the average. On training data it says little about predictions.
- Measure them on data the model has never seen.

## Sources

- Hyndman & Athanasopoulos, *Forecasting: Principles and Practice*, 3rd ed., [Section 5.8, Evaluating point forecast accuracy][fpp-accuracy]: forecast errors, MAE, RMSE, scale dependence, percentage errors (MAPE, sMAPE), scaled errors (MASE). Read on 2026-11-09 and 2026-11-18.
- Hyndman & Athanasopoulos, *Forecasting: Principles and Practice*, 3rd ed., [Section 7.2, Least squares estimation][fpp-r2]: R² as the share of variation explained, and its use in forecasting. Read on 2026-11-18.
- Hyndman & Athanasopoulos, *Forecasting: Principles and Practice*, 3rd ed., [Section 7.5, Selecting predictors][fpp-select]: R² is not a good measure of predictive ability. Read on 2026-11-18.
- scikit-learn 1.9 documentation, [model evaluation, R² score][sk-r2] and [`r2_score`][sk-r2-fn]: the R² formula, and negative values. Read on 2026-11-18.
- [Mean squared error (Wikipedia)][mse]: the units of MSE and RMSE. Read on 2026-11-09.

[fpp-accuracy]: https://otexts.com/fpp3/accuracy.html
[fpp-r2]: https://otexts.com/fpp3/least-squares.html
[fpp-select]: https://otexts.com/fpp3/selecting-predictors.html
[sk-r2]: https://scikit-learn.org/stable/modules/model_evaluation.html#r2-score
[sk-r2-fn]: https://scikit-learn.org/stable/modules/generated/sklearn.metrics.r2_score.html
[mse]: https://en.wikipedia.org/wiki/Mean_squared_error
