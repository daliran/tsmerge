# Segment sizes per dataset

**In one sentence:** how each dataset is divided into a base segment, data dumps and a test block, and how many rows each part gets; forecasting and anomaly detection are divided differently, because they use different layouts of the [segmented split](segmented-split.md#which-layout-is-used-where).

- **Status:** chosen for the protocol, as defaults; the size of a data dump is varied ([below](#the-size-of-a-data-dump)).
- **Builds on:** the [segmented split](segmented-split.md), the [rolling origin](rolling-origin.md), the [dataset docs](../datasets/README.md).

## Why these durations

- **The base segment** is long enough to cover the series' main cycle more than once, so the original model learns it: months for the hourly and 10-minute data, years for the daily exchange rates, days or weeks for the per-minute and per-second server and plant data.
- **One data dump** is the natural update period for the sampling: a month of hourly or 10-minute data, a year of daily data, a week of PSM's per-minute data, 2 days of SMD's shorter per-minute files, 12 hours of SWaT's per-second data.
- **At least 5 data dumps** in every configuration, so that there are always several task vectors to combine.
- **These are defaults,** chosen before any experiment; the size of a data dump is also varied ([below](#the-size-of-a-data-dump)).

Durations are turned into rows with the dataset's sampling; a month counts as 30 days, a year as 365 days.

## Before dividing

Some datasets need cleaning before they are divided, as their dataset docs recommend. Only SWaT loses data at its start; the counts below already include every step.

| Dataset | Step | Rows removed | In the counts |
|---|---|---|---|
| [SWaT](../datasets/swat.md#for-the-protocol) | drop the plant's start-up, the first 21.5 hours, then the 14 channels constant in the rest of the training file | 77,457 | yes: 417,543 training rows are left |
| [Weather](../datasets/weather.md#for-the-protocol) | replace the −9999 missing-value codes by interpolation; drop the one duplicate row; keep wind direction as is | 1 | yes: one row changes no count |
| [PSM](../datasets/psm.md#for-the-protocol) | fill the missing values by interpolation, instead of the library's zeros; drop the minute shared by both files from the test file | none from the training file | yes |
| [SMD](../datasets/smd.md#for-the-protocol) | use the original per-machine files, so the machines stay separate; drop the channels constant on a machine's training half | none | yes: the counts are per machine |
| [ETTh1, ETTh2](../datasets/ett.md#for-the-protocol) | none; the stuck channels of ETTh2 are kept, since they are the real fault shown in the [faulty data dump](../scenarios.md#a-faulty-data-dump) scenario | none | yes |
| Traffic | no calendar features, since the copy's dates are invented | none | yes |
| Exchange rate | none | none | yes |

**Filling gaps leaks nothing between segments:** at the default sizes, no missing stretch of Weather or PSM crosses the border between two segments, so a filled value never uses data from a later one. With other sizes a stretch may cross one; the filled values there are kept.

Separately, a forecasting window needs an input stretch before the steps it predicts, so the first steps of every part can only be used as input, never predicted. This removes no rows, but a part of $n$ rows yields $n - 119$ training windows ([windows](windows.md#which-windows-are-used-where)).

## Forecasting

Layout C: every segment ends with a validation tail and a test tail, and the data end with a test block.

### How the parts are computed

1. **Take the window:** 80% of the series, ending at the end of the series by default, or at an earlier cut ([rolling origin](rolling-origin.md)).
2. **Set aside the test block:** the last 20% of the window.
3. **Take the base segment** from the start of what is left.
4. **Cut the rest into data dumps,** as many whole ones as fit, the last one ending where the test block starts.
5. **Drop the leftover,** fewer rows than one data dump, at the start of the window.
6. **Inside every segment,** in time order: the training part (80%), the validation tail (10%), the test tail (10%). Tails are rounded down to whole rows.

### The default sizes

| Dataset | Rows, sampling | Window | Test block | Base segment | One data dump | Data dumps | Leftover dropped |
|---|---|---|---|---|---|---|---|
| [ETTh1, ETTh2](../datasets/ett.md) | 17,420, hourly | 13,936 | 2,787 | 4 months: 2,880 | 1 month: 720 | 11 | 349 |
| [Weather](../datasets/weather.md) | 52,696, every 10 minutes | 42,156 | 8,431 | 2 months: 8,640 | 1 month: 4,320 | 5 | 3,485 |
| [Exchange rate](../datasets/exchange-rate.md) | 7,588, daily | 6,070 | 1,214 | 3 years: 1,095 | 1 year: 365 | 10 | 111 |
| [Traffic](../datasets/traffic.md) | 17,544, hourly | 14,035 | 2,807 | 4 months: 2,880 | 1 month: 720 | 11 | 428 |

All sizes in rows.

### What the window leaves out

Every forecasting run uses 80% of the series, so 20% is left out of each run ([why](rolling-origin.md#why-the-windows-have-the-same-length)). Where it falls depends on the cut:

| Cut | Left out |
|---|---|
| 100%, the default | the first 20% of the series |
| 90% | the first 10% and the last 10% |
| 80% | the last 20% |

| Dataset | Rows outside the window | Also dropped inside the window: the leftover, too short for a data dump |
|---|---|---|
| ETTh1, ETTh2 | 3,484 of 17,420 | 349 |
| Weather | 10,540 of 52,696 | 3,485 |
| Exchange rate | 1,518 of 7,588 | 111 |
| Traffic | 3,509 of 17,544 | 428 |

### Inside one segment

| Dataset | Segment | Training part (80%) | Validation tail (10%) | Test tail (10%) |
|---|---|---|---|---|
| ETTh1, ETTh2, Traffic | base | 2,304 | 288 | 288 |
| | data dump | 576 | 72 | 72 |
| Weather | base | 6,912 | 864 | 864 |
| | data dump | 3,456 | 432 | 432 |
| Exchange rate | base | 877 | 109 | 109 |
| | data dump | 293 | 36 | 36 |

### A limit to check

The tails of a data dump are short: 72 rows for one month of ETTh1, ETTh2 or Traffic, 36 rows for one year of Exchange rate. A forecasting window needs an input stretch plus the steps to predict ([window size](../../knowledge/time-series/data-preparation/windows.md#window-size-w)), often longer than that. Either the windows that end in a tail take their input from the data just before it, or the tails, or the data dumps, must be longer. This is settled in [windows](windows.md#which-windows-are-used-where): an evaluation window counts if its predicted steps lie in the tail, and its input may come from just before.

## Anomaly detection

Layout B: every segment ends with a validation tail only. The dataset's test file is the test block, the only data with labels.

### How the parts are computed

1. **Take the training file,** after dropping what can't be used (SWaT's start-up).
2. **Take the base segment** from its start.
3. **Cut the rest into data dumps,** as many whole ones as fit, the last one ending at the end of the file.
4. **Drop the leftover** at the start of the file.
5. **Inside every segment,** the last 10% is the validation tail: training part 90%, validation tail 10%.

There is no window and no rolling origin: the test file is given.

### The default sizes

| Dataset | Training rows, sampling | Base segment | One data dump | Data dumps | Leftover dropped |
|---|---|---|---|---|---|
| [PSM](../datasets/psm.md) | 132,481, one a minute | 2 weeks: 20,160 | 1 week: 10,080 | 11 | 1,441 |
| [SMD](../datasets/smd.md) | 23,687 to 28,713 per machine, one a minute | 4 days: 5,760 | 2 days: 2,880 | 6 or 7 per machine | 647 to 2,793 |
| [SWaT](../datasets/swat.md) | 417,543 after the start-up, one a second | 2 days: 172,800 | 12 hours: 43,200 | 5 | 28,743 |

- **SMD:** one original model per machine, for the five machines whose normal behavior moves furthest from training (3-11, 3-4, 1-6, 3-9 and 3-1, from 94.92% to 66.33% of normal test rows outside the training range, [SMD](../datasets/smd.md#what-we-found)), each divided on its own, not along the copy's concatenation.
- **SWaT:** the start-up, the first 77,457 of its 495,000 training rows, is dropped first ([SWaT](../datasets/swat.md#for-the-protocol)).

### Inside one segment

| Dataset | Segment | Training part (90%) | Validation tail (10%) |
|---|---|---|---|
| PSM | base | 18,144 | 2,016 |
| | data dump | 9,072 | 1,008 |
| SMD | base | 5,184 | 576 |
| | data dump | 2,592 | 288 |
| SWaT | base | 155,520 | 17,280 |
| | data dump | 38,880 | 4,320 |

## Layout A: the library's reference run

The run that reproduces published numbers uses the Time-Series-Library's own split ([segmented split](segmented-split.md#which-layout-is-used-where)), from its code at commit `4e938a17` (`data_provider/data_loader.py`, lines 63–64 and 272–276; [the library's doc](../time-series-library.md#how-it-splits-and-scales-the-data)). It has one training part, one validation part and one test part, and no data dumps. It covers the datasets TimesNet is run on, so not Traffic ([why](../models.md#why-not-on-traffic)).

| Dataset | Training | Validation | Test | Not used |
|---|---|---|---|---|
| ETTh1, ETTh2 | 12 months: 8,640 | 4 months: 2,880 | 4 months: 2,880 | the last 3,020 rows |
| Weather | 70%: 36,887 | 10%: 5,270 | 20%: 10,539 | none |
| Exchange rate | 70%: 5,311 | 10%: 760 | 20%: 1,517 | none |
| PSM | the training file: 132,481 | its last 20%: 26,497, also trained on | the test file | none |
| SMD | the training file: 708,405, the 28 machines concatenated | its last 20%: 141,681, also trained on | the test file | none |
| SWaT | the training file: 495,000, start-up included | its last 20%: 99,000, also trained on | the test file | none |

- The 70% and 20% are rounded down to whole rows; validation takes what remains.
- In forecasting, the first validation and test inputs reach back into the part before them.

## The size of a data dump

How large a data dump should be is a question of its own (sub-question 5 of the [research questions](../research-questions.md#the-sub-questions)), so the size is also varied, always keeping at least 5 data dumps:

| Dataset | Sizes tried | Data dumps |
|---|---|---|
| ETTh1, ETTh2, Traffic | half a month, 1 month, 2 months | 22, 11, 5 |
| Weather | 1 week, half a month, 1 month | 21, 10, 5 |
| Exchange rate | 1 year, 2 years | 10, 5 |
| PSM | 3 days, 1 week, 2 weeks | 25, 11, 5 |

- **The base segment never moves:** it stays where the default size puts it, so every size starts from the same original model and scaler. The data dumps end where the test block, or the training file, does; the rows left over, fewer than one data dump, are dropped between the base segment and the first data dump.
- **The time covered stays about the same,** so the number of data dumps changes with the size.
- **A second variant keeps the number fixed:** the last 5 data dumps at every size, so that size and number aren't confused.
- **Exchange rate isn't tried at half a year:** its tails would be 18 rows, shorter than the 24 steps to predict.
