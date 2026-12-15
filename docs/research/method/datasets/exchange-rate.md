# Exchange rate

**In one sentence:** daily exchange rates of 8 countries over 7,588 days from 1990, a small [forecasting](../../knowledge/time-series/tasks/forecasting.md#the-task) benchmark with [no cycle](../../knowledge/time-series/structure/patterns.md#seasonality-vs-cycles) at all, whose [level drifts](../../knowledge/time-series/drift/drift-in-time-series.md#patterns-non-stationarity-and-drift) so much that TSLib's (Time-Series-Library) [test part](../../knowledge/time-series/data-preparation/splitting.md#the-rule-not-to-break) lies largely beyond anything seen in training.

| | |
|---|---|
| Task | forecasting; the target is the column `OT`, one of the 8 rates (which country is not stated) |
| What | daily exchange rates of eight countries' currencies |
| Where and when | Australia, British, Canada, Switzerland, China, Japan, New Zealand and Singapore; "from 1990 to 2016" by the paper, exact dates not stated |
| Size | 7,588 rows × 8 [channels](../../knowledge/time-series/time-series.md#univariate-and-multivariate), one per day |
| Source | released by LSTNet (Long- and Short-term Time-series network) ([lai2018modeling](../../literature/lai2018modeling.md)) in the [multivariate-time-series-data](https://github.com/laiguokun/multivariate-time-series-data) repository; the paper names no original data provider |
| License | none stated, neither in the paper nor in the release repository |
| In the TSLib copy | `exchange_rate/exchange_rate.csv`, 7,588 rows × 8 channels; the same values with two columns swapped, plus invented dates ([details](#the-tslib-copy-compared-with-the-original)) |

## What it records

An exchange rate is the price of one currency in another. Each row is one day, each channel the rate of one country's currency on that day.

The release describes it as "the collection of the daily exchange rates of eight foreign countries including Australia, British, Canada, Switzerland, China, Japan, New Zealand and Singapore ranging from 1990 to 2016" (lai2018modeling, p. 5), with 7,588 time steps of 8 variables, daily (lai2018modeling, Table 1, p. 6).

Much is left unsaid. **Not stated anywhere:**

- the reference currency, i.e. what each rate is measured in;
- which column is which country;
- the exact start and end dates;
- which days are kept. 7,588 days is fewer than the calendar days of 1990–2016 (lai2018modeling, Our reading).

The authors note the lack of any cycle: "we hardly see any repetitive long-term patterns, expect some short-term local continuity" (lai2018modeling, p. 6; "expect" is the paper's typo for "except").

The channels, as named in the TSLib copy (full statistics in [Measurements](#channels)):

| Column | mean | standard deviation | min | max |
|---|---|---|---|---|
| 0 | 0.777 | 0.137 | 0.483 | 1.103 |
| 1 | 1.634 | 0.162 | 1.212 | 2.109 |
| 2 | 0.822 | 0.117 | 0.619 | 1.092 |
| 3 | 0.848 | 0.169 | 0.549 | 1.374 |
| 4 | 0.143 | 0.024 | 0.109 | 0.238 |
| 5 | 0.00934 | 0.00146 | 0.00625 | 0.0132 |
| 6 | 0.670 | 0.083 | 0.524 | 0.833 |
| OT | 0.654 | 0.115 | 0.393 | 0.882 |

- **Our reading, unconfirmed:** a column with a long flat run and many unchanged days (`4`) looks like a currency pegged for a while (a peg: a government holding its currency at a fixed rate), and a column near 0.009 (`5`) like the yen in U.S. dollars. Nothing in the sources maps columns to countries.

## What the data look like

How to read the figures: [how we measured](how-we-measured.md#the-figures). The x axis is the row number, because the copy's dates are invented ([details](#the-tslib-copy-compared-with-the-original)).

![The target rate over all 7,588 rows with its 30-day mean and TSLib's split: a slow wandering level, highest in the validation and test parts](assets/exchange-rate-target.png)

- **Target, `OT`:** a level that wanders slowly with no cycle, from about 0.4 to 0.88.
- TSLib's validation and test parts sit at the highest levels of the series.

![The 7 input columns by row number, with their 30-day means and TSLib's split: wandering levels, several at their highest in the validation and test parts, column 4 nearly flat from about row 1,000 to 3,800](assets/exchange-rate-features.png)

- **Features, the 7 input columns:** every column wanders with no cycle.
- Columns 0, 3, 5 and 6 reach their highest levels in or near TSLib's validation and test parts; column 1 falls through the test part.
- Column 4 drops sharply near row 950 and then barely moves until about row 3,800, before rising slowly.

## What we found

1. **The strongest level drift of the forecasting candidates.**
   - The series cut into 5 blocks of about 1,518 days: the typical channel's block mean sits 0.4 to 1.0 standard deviations away from its overall mean, and each block covers only about half of the overall spread ([drift table](#drift-across-time)).
   - The target trends: `OT` goes from a full standard deviation below its mean (block 2) to almost one above (block 5).
   - **Why it matters:** [cut into periods](../../knowledge/time-series/learning/continual-learning-in-time-series.md#three-ways-a-series-becomes-a-continual-problem), this series gives tasks that really differ in level, which is what [drift between tasks](../../knowledge/time-series/learning/continual-learning-in-time-series.md#drift-between-periods-and-regimes-that-come-back) needs. But each period is short (finding 5).
2. **TSLib's test part lies beyond the training range.**
   - The test set (the last 20%) is exactly block 5, the highest level of the series; training ends in block 4, already high (+0.70).
   - In TSLib's test part, column 3 averages 2.89 training standard deviations above its training mean, and 83% of its values lie above anything in training.
   - Column 6 is 2.44 above (60% beyond), the target 1.67 (36% beyond). Column 1 goes the other way (−0.86).
   - **Why it matters:** a forecaster tested there mostly [extrapolates](../../knowledge/drift/distribution-shift.md#the-idea). The [scaler is fitted on training only](../../knowledge/data-preparation/normalization.md#learn-the-scaling-on-the-training-data-only), so the scaled test values fall outside the range the model learned on, and the score measures extrapolation more than forecasting skill.
3. **No cycle, and the next day is nearly unpredictable from the change of the day before.**
   - The [autocorrelation](../../knowledge/time-series/structure/autocorrelation.md#what-the-acf-shows) of `OT` is 0.994 at 7 days, 0.977 at 30 and 0.680 at 365, decaying smoothly with no peak. That is the signature of a slowly wandering level, not of a cycle.
   - The standard deviation of the daily log change is 0.4–0.9% per column, and its correlation with the previous day's change is −0.05 for `OT`.
   - **Why it matters:** [repeating the last value](../../knowledge/time-series/models/forecasting-models.md#the-simple-baselines) is a strong baseline, hard to beat with a trivial forecast. Even in the source paper, LSTNet "is slightly worse than AR and LRidge", a univariate autoregressive model and a vector autoregression with L2 regularization (lai2018modeling, pp. 5–7). A model's score means little without that baseline next to it.
4. **The dates are invented.**
   - The release has no dates; the TSLib copy adds one per calendar day, weekends included, over a period that disagrees with the paper ([details](#the-tslib-copy-compared-with-the-original)).
   - **Why it matters:** TSLib turns the dates into [calendar features](../../knowledge/time-series/structure/patterns.md#seasonality), which here carry no meaning. Any day-of-week or month input is noise.
5. **Small.**
   - 7,588 rows ([structure](#structure-and-quality)).
   - **Why it matters:** long input [windows](../../knowledge/time-series/data-preparation/windows.md#windows-for-forecasting) and [horizons](../../knowledge/time-series/evaluation/forecast-evaluation.md#look-back-and-horizons) eat a large share of each split, and more so when the series is cut into several periods.
6. **What the columns are is unknown, and their scales differ by two orders of magnitude.**
   - The column-to-country mapping, the reference currency and the period are not stated ([What it records](#what-it-records)).
   - Column `5` is around 0.009, column `1` around 1.6.
   - **Why it matters:** [scaling per channel](../../knowledge/time-series/data-preparation/normalization.md#per-channel) is needed. Results can't be explained by country or currency.
7. **Column `4` stays flat for long stretches.**
   - It stays at one value for 190 days and doesn't change on 32.6% of days; every other column changes on 93–96% of days.
   - It is the column that barely moves from about row 950 to 3,800 in the [features figure](#what-the-data-look-like), and the one that looks like a pegged currency ([Our reading](#what-it-records)).
   - **Why it matters:** a period cut inside that stretch sees this input [nearly constant](../../knowledge/time-series/data-preparation/normalization.md#constant-channels). A flat run here is not necessarily a stuck sensor: in a market, a fixed rate can be real.

## How others use it

- **LSTNet:** chronological split 60/20/20; horizons 3, 6, 12, 24 days; RSE (root relative squared error) and CORR (empirical correlation coefficient) (lai2018modeling, pp. 5–6).
- **Autoformer:** chronological 7:1:2; input 96, horizons 96, 192, 336, 720; [MSE (mean squared error) and MAE (mean absolute error)](../../knowledge/evaluation/regression-errors.md#errors-and-their-averages); described as without obvious periodicity, with rapid fluctuations ([wu2021autoformer](../../literature/wu2021autoformer.md), pp. 7, 16).
- **TSLib** (commit `4e938a17`): 70/10/20, scaler fitted on train ([the library's doc](../time-series-library.md#how-it-splits-and-scales-the-data)):

| Part | Rows |
|---|---|
| Train | 5,311 |
| Validation | 760 |
| Test | 1,517 |

## For the protocol

**Chosen so far:** nothing specific to Exchange rate; it is divided like the other forecasting datasets ([segment sizes](../protocol/segment-sizes.md#forecasting)). The short tails are handled by letting an evaluation window take its input from before the tail: a 36-row tail gives 13 windows ([windows](../protocol/windows.md#which-windows-are-used-where)).

- **Periods from strong drift, with little data.** The clearest level shift among the forecasting datasets, but each period is short.
  - If the series is cut into several periods, check that every split still holds a full input window plus horizon.
- **A last-value baseline.** Always report it next to any model on this dataset (finding 3).
- **The dates.** Ignore them (finding 4).

## Reference

### The TSLib copy compared with the original

- **Same values, two columns swapped:** columns 0 to 5 equal the release's columns 0 to 5; the copy's column `6` is the release's 8th column, and the copy's `OT` (the target) is the release's 7th.
- **Added timestamps:** the release has no dates. The copy adds one per calendar day from 1990-01-01 to 2010-10-10, weekends included (1,084 rows for each day of the week).
  - **Our reading:** these dates are invented. Currencies aren't traded on weekends, and the period disagrees with the paper's "1990 to 2016".
  - TSLib turns them into calendar features (`data_loader.py`, lines 74–78 at commit `4e938a17`), which here carry no meaning.

### Measurements

How each measure is defined: [how we measured](how-we-measured.md#the-measurements).

#### Structure and quality

- **Rows:** 7,588, one per (invented) day, no gaps.
- **[Missing values](../../knowledge/time-series/time-series.md#real-series-are-messy):** none.
- **Rows identical to the previous row:** 182, with every rate unchanged.
- **Flat runs:** long only in column `4`: [finding 7](#what-we-found).

#### Channels

The per-channel mean, standard deviation, minimum and maximum are in the table under [What it records](#what-it-records).

- **Scales:** they differ by two orders of magnitude: [finding 6](#what-we-found).
- **Correlated channels:** `0`, `2`, `3`, `6` and `OT` correlate with each other at 0.66 to 0.91; `1` and `4` hardly correlate with the rest.
- **Day-to-day changes:** small and nearly unpredictable from the day before: [finding 3](#what-we-found).

#### Seasonality

- **None:** the autocorrelation of `OT` decays smoothly with no peak; the values are in [finding 3](#what-we-found).

#### Drift across time

5 blocks of about 1,518 days.

| Block | Median shift | Max shift | Median spread ratio | `OT` shift |
|---|---|---|---|---|
| 1 | 0.49 | 0.79 | 0.59 | −0.56 |
| 2 | 0.97 | 1.19 | 0.52 | −1.02 |
| 3 | 0.40 | 0.99 | 0.50 | −0.06 |
| 4 | 0.89 | 1.38 | 0.63 | +0.70 |
| 5 | 0.66 | 1.24 | 0.65 | +0.95 |

What the table shows, and how far TSLib's test part lies beyond the training range: [findings 1 and 2](#what-we-found).

## Sources

- [lai2018modeling](../../literature/lai2018modeling.md): origin, description, size, split, the missing periodicity.
- [wu2021autoformer](../../literature/wu2021autoformer.md): the long-horizon protocol.
- [thuml2026time](../../literature/thuml2026time.md): the TSLib code, for its split, scaling and calendar features.
- [multivariate-time-series-data](https://github.com/laiguokun/multivariate-time-series-data) repository: its README and `exchange_rate/exchange_rate.txt.gz`, compared above (read 2026-12-04).
- TSLib copy on [Hugging Face](https://huggingface.co/datasets/thuml/Time-Series-Library/tree/2b66e59ee19dac8f6f19fb5d4997f289fdfea357), revision `2b66e59e`.
