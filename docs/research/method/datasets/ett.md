# ETT (Electricity Transformer Temperature)

**In one sentence:** two years of power load and oil temperature from two electricity transformers in China, used to [forecast](../../knowledge/time-series/tasks/forecasting.md#the-task) the oil temperature; the hourly and 15-minute files hold the same measurements at two rates, and the benchmark's test months, autumn and winter, are where transformer 2's inputs move far from training.

| | |
|---|---|
| Task | forecasting; the target is `OT`, the oil temperature |
| What | six power loads and the oil temperature of two electricity transformers |
| Where and when | two separated counties in China; 2016-07-01 00:00 to 2018-06-26 (19:00 in the hourly files, 19:45 in the 15-minute ones) |
| Size | 17,420 rows × 7 [channels](../../knowledge/time-series/time-series.md#univariate-and-multivariate), hourly (ETTh1, ETTh2); 69,680 rows × 7 channels, every 15 minutes (ETTm1, ETTm2) |
| Source | introduced in the Informer paper ([zhou2021informer](../../literature/zhou2021informer.md)); released in the [ETDataset](https://github.com/zhouhaoyi/ETDataset) repository |
| License | CC BY-ND 4.0 (Creative Commons Attribution-NoDerivatives 4.0), from the repository's `LICENSE` file; the TSLib (Time-Series-Library) copy labels it CC-BY-4.0, without the no-derivatives clause |
| In the TSLib copy | `ETT-small/ETTh1.csv`, `ETTh2.csv`, `ETTm1.csv`, `ETTm2.csv`: byte for byte the original files ([comparison](#the-tslib-copy-compared-with-the-original)) |

## What it records

An electricity transformer steps the voltage of the grid up or down. It is cooled by oil, and the oil temperature "can reflect the condition of electricity Transformer" (repository README). Forecasting it helps keep a transformer safe without over-provisioning it (repository README).

**Who and where:**

- The Informer authors collected the data with a Chinese power company. The repository's README says the authors' team "and Beijing Guowang Fuda Science & Technology Development Company built a real-world platform and collected 2-year data".
- The paper calls it "2-year data from two separated counties in China" (zhou2021informer, p. 5).
- The 1 and 2 in the file names are the two transformers; the paper doesn't say which county is which.

**Two [sampling](../../knowledge/signals/sampling.md#continuous-vs-discrete) rates:**

- ETTh1 and ETTh2 are hourly, ETTm1 every 15 minutes (zhou2021informer, p. 5).
- ETTm2 is in the release but not in the paper, which never mentions it (zhou2021informer, Datasets).

**The task:** forecast `OT`, the oil temperature, from the past. `OT` is the target; the six loads are [inputs](../../knowledge/time-series/drift/drift-in-time-series.md#words-used-here) that may help predict it (in some settings they are predicted too: [How others use it](#how-others-use-it)).

**The channels** (repository README, Table 1). The loads come in three levels (high, middle, low), each split into a "useful" and a "useless" part:

| Column | Meaning |
|---|---|
| `date` | the timestamp |
| `HUFL`, `HULL` | high useful load, high useless load |
| `MUFL`, `MULL` | middle useful load, middle useless load |
| `LUFL`, `LULL` | low useful load, low useless load |
| `OT` | oil temperature: **the target** |

## What the data look like

How to read the figures: [how we measured](how-we-measured.md#the-figures). Both use the hourly files; the 15-minute ones show the same.

![The oil temperature of both transformers over two years, hourly with its daily mean, TSLib's train, validation and test parts shaded, the last four months unused, and the 5 blocks marked](assets/ett-target.png)

**What to see in the target, the oil temperature:**

- It rises every summer and falls every winter, in both transformers.
- Transformer 2 runs hotter and swings more.
- TSLib's [test part](../../knowledge/time-series/data-preparation/splitting.md#the-rule-not-to-break) runs from late October 2017 to February 2018, autumn and winter, colder than most of its training part.

![The six loads of both transformers over two years, hourly with their daily means and TSLib's split: transformer 1 noisy around a level, transformer 2 with long stuck stretches in spring 2017 and its loads lower after training ends](assets/ett-features.png)

**What to see in the features, the six loads:**

- Transformer 1's loads stay around their levels, noisy, with a summer bump in 2017.
- Transformer 2 shows its stuck channels as straight lines in spring 2017 (MUFL and LULL: [finding 4](#what-we-found)).
- After TSLib's training part ends, transformer 2's HULL, MULL and LUFL settle at lower levels than in training ([finding 2](#what-we-found)).

## What we found

How each measure is defined: [how we measured](how-we-measured.md#the-measurements). The full tables are under [Measurements](#measurements).

1. **The hourly files are the 15-minute files, sampled at the start of each hour.**
   - Each hourly row equals the 15-minute row at the start of the hour, in every channel (ETTh1 against ETTm1, ETTh2 against ETTm2). ETTm1 and ETTm2 also have almost the same statistics as ETTh1 and ETTh2.
   - **Why it matters:** ETTh and ETTm are the same measurements at two rates, not two datasets. Using both as separate tasks, or one for training and the other for testing, [repeats the same data](../../knowledge/time-series/data-preparation/splitting.md#the-rule-not-to-break).

2. **TSLib's test set shifts transformer 2's inputs far from training.**
   - Over TSLib's test period, transformer 2's MULL averages 2.88 training standard deviations below the training mean, HULL 2.55 and LUFL 1.68.
   - Transformer 1's loads stay within 0.5 in test.
   - The oil temperature is lower in both test periods (−1.34 and −1.08: the test months are winter).
   - **Why it matters:** on the standard split, a forecaster for transformer 2 is tested on inputs whose levels sit far from the training levels, so its test error measures robustness to [shifted inputs](../../knowledge/drift/distribution-shift.md#the-idea) as much as forecasting skill. Results on the two transformers are not like for like.

3. **The oil temperature follows the [seasons](../../knowledge/time-series/structure/patterns.md#seasonality).**
   - It is high in blocks 1 and 3, which hold the summers of 2016 and 2017 (block 1 runs from July to November 2016, block 3 from April to September 2017), low in the others.
   - The signed `OT` shift per block is +1.31, −0.45, +0.52, −0.74, −0.65 for transformer 1 and +0.62, −0.84, +0.87, −0.60, −0.05 for transformer 2 (standard deviations of the whole series; [drift table](#drift-across-time-5-blocks-of-about-48-months)).
   - **Why it matters:** a model trained on one season and tested on another sees a [shifted level](../../knowledge/time-series/drift/drift-in-time-series.md#patterns-non-stationarity-and-drift). [Cut into consecutive periods](../../knowledge/time-series/learning/continual-learning-in-time-series.md#three-ways-a-series-becomes-a-continual-problem), the series gives a natural [drift between tasks](../../knowledge/time-series/learning/continual-learning-in-time-series.md#drift-between-periods-and-regimes-that-come-back), and a [recurring](../../knowledge/drift/kinds-of-drift.md#four-shapes) one, since the summer comes back.

4. **Transformer 2 has channels stuck at one value for weeks.**
   - In ETTh2, MUFL stays at 88.30 from 2017-04-19 to 2017-06-01 (1,025 hours, about 43 days), LULL at −28.16 from 2017-04-24 to 2017-05-15 (503 hours), LUFL for 378 h, HULL for 226 h.
   - The same stretches appear in ETTm2 (MUFL: 4,100 steps = 1,025 h).
   - Transformer 1's longest flat run is 141 h (LUFL, LULL); the longest flat run of `OT` is 24 h and 26 h in the hourly files.
   - **Our reading:** a sensor or logging fault rather than a real constant load; a model sees them as flat lines in the input.
   - **Why it matters:** a stuck sensor keeps reporting its last value while the real load goes on changing. Training on those weeks teaches the model an input that carries no information, and an [anomaly detector](../../knowledge/time-series/tasks/anomaly-detection.md#the-task) run on these channels would rightly flag them.

5. **The two transformers differ a lot, and transformer 2 drifts more.**
   - Transformer 2's mean load is 5 times transformer 1's on HUFL and 10 times on MUFL, the low-load channels have opposite signs, and its mean oil temperature is twice as high (26.61 against 13.32).
   - Its median shift across the 5 blocks is larger in every block, and its blocks are narrower than the whole series (block spread 0.50–0.80 of the whole, against 0.78–1.07 for transformer 1).
   - **Our reading:** units aren't stated anywhere; loads can be negative, so they are not plain power draws.
   - **Why it matters:** the two transformers are two related systems with the same channels but very different levels, so each needs [its own scaling](../../knowledge/time-series/data-preparation/normalization.md#per-channel), and transformer 2 is the harder, less [stationary](../../knowledge/time-series/structure/stationarity.md#the-idea) task.

6. **A strong daily cycle, a weaker weekly one.**
   - The [autocorrelation](../../knowledge/time-series/structure/autocorrelation.md#what-the-acf-shows) of `OT` at 1 day is 0.940 (ETTh1) and 0.933 (ETTh2); at 1 week 0.856 and 0.823. The highest peaks are near multiples of a day (lags 22, 47, 72 h and 24, 48, 72 h).
   - The repository README says the same: the loads show a daily and a weekly pattern, while the oil temperature "maintains some short-term local continuity".
   - **Why it matters:** an input [window](../../knowledge/time-series/data-preparation/windows.md#window-size-w) shorter than a day misses the main cycle of the target.

7. **Some things are not documented, and the benchmark is heavily tuned.**
   - Undocumented: the units, the meaning of "useless load", and which county each transformer is in.
   - TSLib's fixed 20-month split leaves 3,020 hourly rows (12,080 at 15 minutes) unused, the last four months.
   - ETT is a widely used, [heavily tuned](../../knowledge/evaluation/model-selection.md#why-choosing-on-test-is-optimistic) benchmark: results on it are numerous but sensitive to the split and scaling details ([How others use it](#how-others-use-it)).
   - **Why it matters:** comparisons with published numbers hold only with the same split and scaling, and the loads cannot be read in physical units.

## How others use it

**Informer** (zhou2021informer, pp. 5–6):

- train, validation and test of 12, 4 and 4 months;
- inputs "zero-mean normalized";
- [MSE (mean squared error) and MAE (mean absolute error)](../../knowledge/evaluation/regression-errors.md#errors-and-their-averages);
- [horizons](../../knowledge/time-series/evaluation/forecast-evaluation.md#look-back-and-horizons) 24, 48, 168, 336, 720 hourly and 24, 48, 96, 288, 672 at 15 minutes.
- The paper also describes a 10% validation with 5 shifted selections, which conflicts with the fixed months (zhou2021informer, p. 12).

**What is predicted:** `OT` is the target, the value forecast from the past. TSLib has three settings (`features`, with `target='OT'`, in `data_loader.py`):

- `S` predicts `OT` from its own past;
- `MS` predicts `OT` from the past of all 7 channels;
- `M` predicts all 7 channels from all 7.
- Informer reports `S` (univariate) and `M` (multivariate) (zhou2021informer, Tables 1–2).

**Autoformer:** a 6:2:2 split for ETT (wu2021autoformer, p. 7).

**TSLib** (commit `4e938a17`): fixed borders of 12, 4 and 4 months of 30 days, [scaler fitted on train](../../knowledge/data-preparation/normalization.md#learn-the-scaling-on-the-training-data-only) ([the library's doc](../time-series-library.md#how-it-splits-and-scales-the-data)). Rows per part:

| | Train | Validation | Test | Unused |
|---|---|---|---|---|
| ETTh1, ETTh2 | 8,640 | 2,880 | 2,880 | 3,020 |
| ETTm1, ETTm2 | 34,560 | 11,520 | 11,520 | 12,080 |

## For the protocol

**Chosen so far:** this work's own split, not the library's 12/4/4 months ([segment sizes](../protocol/segment-sizes.md#forecasting)); the stuck channels are kept ([before dividing](../protocol/segment-sizes.md#before-dividing)); only the hourly files, ETTh1 and ETTh2, are used, since the 15-minute files hold the same data at a finer rate ([finding 1](#what-we-found)).

- **Which split:**
  - TSLib's 12/4/4 months (used only for the library's reference run): comparable with the literature, but it drops the last four months and puts a winter in test ([finding 2](#what-we-found));
  - or a split of our own over the whole series.
- **Related tasks:** transformer 1 and transformer 2 are two related systems with the same channels; the 1-hour and 15-minute versions are the same data at two rates, so they are not independent tasks ([finding 1](#what-we-found)).
- **The real fault as a test case** (chosen: an illustration only): `LULL` is already stuck in the base segment, so removing data dumps can't undo all of it ([a faulty data dump](../scenarios.md#a-faulty-data-dump)).
- **Stuck channels** (chosen: kept): keep them (they are part of the benchmark) or mask them; either way, say so ([finding 4](#what-we-found)).
- **Seasons as tasks:** the seasonal level shift of `OT` gives a natural drift if the series is cut into consecutive periods ([finding 3](#what-we-found)).

## Reference

### The TSLib copy compared with the original

- **Identical:** all four files are byte for byte the files of the ETDataset repository (its only commit to them is from 2020-12-09).
- **Hourly is sampled, not averaged:** each hourly row equals the 15-minute row at the start of the hour ([finding 1](#what-we-found)).
- **The README's own numbers are off:** it says the minute files are "recorded every minute" and hold 70,080 points; the files are every 15 minutes and hold 69,680 rows (2016-07-01 00:00 to 2018-06-26 19:45).

### Measurements

How each measure is defined: [how we measured](how-we-measured.md#the-measurements).

#### Structure and quality

| | ETTh1 | ETTh2 | ETTm1 | ETTm2 |
|---|---|---|---|---|
| Rows | 17,420 | 17,420 | 69,680 | 69,680 |
| Span | 2016-07-01 00:00 to 2018-06-26 19:00 | same | 2016-07-01 00:00 to 2018-06-26 19:45 | same |
| Step | 1 h, no gaps | 1 h, no gaps | 15 min, no gaps | 15 min, no gaps |
| Missing values | 0 | 0 | 0 | 0 |
| Rows identical to the previous row | 330 | 372 | 1,427 | 1,674 |
| Longest flat run (channel) | 141 h (LUFL, LULL) | **1,025 h (MUFL)** | 562 steps (LUFL) | **4,100 steps = 1,025 h (MUFL)** |
| Longest flat run of `OT` | 24 h | 26 h | 98 steps | 104 steps |

#### Channels

| Channel | ETTh1 mean | std | min | max | ETTh2 mean | std | min | max |
|---|---|---|---|---|---|---|---|---|
| HUFL | 7.38 | 7.07 | −22.71 | 23.64 | 37.19 | 10.22 | 0 | 107.9 |
| HULL | 2.24 | 2.04 | −4.76 | 10.11 | 8.54 | 6.02 | −18.68 | 36.44 |
| MUFL | 4.30 | 6.83 | −25.09 | 17.34 | 43.83 | 13.06 | 11.2 | 93.23 |
| MULL | 0.88 | 1.81 | −5.93 | 7.75 | 8.32 | 4.37 | −6.59 | 28.74 |
| LUFL | 3.07 | 1.17 | −1.19 | 8.50 | −3.42 | 6.14 | −14.35 | 17.22 |
| LULL | 0.86 | 0.60 | −1.37 | 3.05 | −2.09 | 6.01 | −31.46 | 2.93 |
| OT | 13.32 | 8.57 | −4.08 | 46.01 | 26.61 | 11.89 | −2.65 | 58.88 |

ETTm1 and ETTm2 have almost the same statistics (same measurements, more of them).

#### Seasonality

| | `OT` autocorrelation at 1 day | at 1 week | Highest peaks |
|---|---|---|---|
| ETTh1 | 0.940 | 0.856 | lags 22, 47, 72 h |
| ETTh2 | 0.933 | 0.823 | lags 24, 48, 72 h |

#### Drift across time (5 blocks of about 4.8 months)

| Block | ETTh1 median shift | max shift | `OT` shift | ETTh2 median shift | max shift | `OT` shift |
|---|---|---|---|---|---|---|
| 1 | 0.45 | 1.31 | +1.31 | 0.61 | 1.02 | +0.62 |
| 2 | 0.31 | 0.93 | −0.45 | 0.73 | 1.06 | −0.84 |
| 3 | 0.29 | 0.52 | +0.52 | 0.52 | 0.95 | +0.87 |
| 4 | 0.10 | 0.74 | −0.74 | 0.54 | 1.41 | −0.60 |
| 5 | 0.26 | 0.65 | −0.65 | 0.37 | 1.13 | −0.05 |

Shifts are block mean minus series mean, in standard deviations of the whole series; `OT` is signed.

## Sources

- [zhou2021informer](../../literature/zhou2021informer.md): origin, two counties, sampling, variables, split.
- [wu2021autoformer](../../literature/wu2021autoformer.md): the 6:2:2 split used in the long-horizon benchmark.
- [thuml2026time](../../literature/thuml2026time.md): the TSLib code, for its split and scaling.
- [ETDataset](https://github.com/zhouhaoyi/ETDataset) repository: README (column meanings, the company, the period), `LICENSE`, and the files compared above (read 2026-12-04).
- TSLib copy on [Hugging Face](https://huggingface.co/datasets/thuml/Time-Series-Library/tree/2b66e59ee19dac8f6f19fb5d4997f289fdfea357), revision `2b66e59e`.
