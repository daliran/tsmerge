# SWaT (Secure Water Treatment)

**In one sentence:** 11 days of a six-stage water treatment testbed, 51 sensors and actuators read once a second, normal operation for training and attacks for testing; an [anomaly detection](../../knowledge/time-series/tasks/anomaly-detection.md#the-task) benchmark whose training file still starts with most of a day of plant start-up, and whose labels are dominated by one long attack.

| | |
|---|---|
| Task | anomaly detection; the labels mark the attacks launched on the plant |
| What | a small-scale, six-stage water treatment plant: tank levels, flows, pressures, water-quality analyzers, pumps and valves |
| Where and when | the iTrust testbed, Singapore University of Technology and Design (SUTD); 2015-12-22 16:30:00 to 2016-01-02 14:59:59 in the files ([timestamps](#the-tslib-copy-compared-with-the-original)) |
| Size | 495,000 training rows and 449,919 test rows × 51 [channels](../../knowledge/time-series/time-series.md#univariate-and-multivariate), 1 s |
| Source | iTrust, Centre for Research in Cyber Security, SUTD. The testbed: [mathur2016swat](../../literature/mathur2016swat.md); the release `SWaT.A1_Dec 2015`: iTrust's [dataset page](https://www.sutd.edu.sg/itrust/itrust-labs/datasets/dataset-characteristics/swat/) |
| License | restricted: on request, and not to be shared ([terms of usage](https://www.sutd.edu.sg/itrust/itrust-labs/datasets/terms-of-usage/)) |
| In the TSLib copy | `SWaT/swat_train2.csv` and `SWaT/swat2.csv`, 51 channels and a label column each: iTrust's spreadsheets value for value, without the timestamps; also the original spreadsheets and intermediate files |

TSLib is the Time-Series-Library, whose copy of the data this work uses ([README](README.md#where-the-data-comes-from)).

## What it records

### The plant

The testbed is a small-scale water treatment plant built for security research (mathur2016swat, pp. 1–2):

- water goes through six stages, one after the other;
- each stage is controlled by its own PLCs (programmable logic controllers), which read the sensors and drive the actuators;
- a SCADA (supervisory control and data acquisition) system supervises the whole plant;
- a historian records the sensor data.

The testbed paper describes no released dataset (mathur2016swat, Data collection): the dataset comes from iTrust's page.

### The dataset

iTrust recorded the plant first in normal operation, then while attacking it (iTrust's page, `SWaT.A1_Dec 2015`):

- "11 days of continuous operation: 7 under normal operation and 4 days with attack scenarios";
- "all the values obtained from all the 51 sensors and actuators", plus network traffic;
- "Data labelled according to normal and abnormal behaviours";
- "41 attacks were launched during the 4 days".

So [the normal days are the training data](../../knowledge/anomaly-detection/anomaly-detection.md#learning-settings-labels-are-usually-missing), and a detector must find the attacks in the test days.

**Two versions of the normal data** (iTrust's page):

- in version 0 the recording started while the plant was emptying a storage tank for 30 minutes, so the first 30 minutes of LIT101 change "even though there was no water in/outflow";
- "Version 1 is derived from version 0 by removing the first 30 minutes of data".

**The training file in the TSLib copy is version 1** ([checked](#the-tslib-copy-compared-with-the-original)): those 30 minutes are already gone, but a longer start-up remains ([finding 1](#what-we-found)).

**One reading per second:** the spreadsheets' timestamps step by exactly 1 second ([timestamps](#the-tslib-copy-compared-with-the-original)); iTrust's page doesn't state it.

### The channels

Each channel is a tag: the device type, then the stage, then the device number. `MV101` is "motorized valve 1 in process 1" (mathur2016swat, pp. 2–3).

| Tag | Meaning | Values in the files |
|---|---|---|
| `LIT` | level indicator and transmitter: the water level of a tank | continuous |
| `AIT` | property indicator and transmitter: an analyzer of a water property | continuous |
| `DPIT` | differential pressure indicator and transmitter | continuous |
| `FIT` | **our reading:** flow transmitter | continuous |
| `PIT` | **our reading:** pressure transmitter | continuous |
| `P` | pump | 1 and 2 |
| `MV` | motorized valve | 0, 1 and 2 |
| `UV` | **our reading:** the ultraviolet dechlorinator of stage 4 | 1 and 2 |

`LIT`, `AIT`, `DPIT`, `P` and `MV` are expanded in mathur2016swat (pp. 2–3); `FIT`, `PIT` and `UV` aren't.

Sensors (the first five rows) give continuous values; actuators (pumps, valves, the ultraviolet unit) take [a few discrete states](../../knowledge/time-series/data-preparation/normalization.md#binary-channels). The channels are mostly unrelated to each other: the median correlation between pairs of the first 50 channels is 0.03.

## What the data look like

How to read the figure: [how we measured](how-we-measured.md#the-figures).

SWaT has no forecasting target, so it has one figure: every channel, the training file (left of the black line) and then the test file (right, shaded orange) on one axis by row number (the copy has no timestamps), with the labeled anomalies in red.

![All 51 SWaT channels by row number, the training file then the test file: a start-up at the beginning of training, one long attack in red that shuts down most of stages 3 to 5, AIT201 drifting down through the test file, P201 switching only in test](assets/swat-features.png)

What to see:

- **The start-up:** the first tens of thousands of rows of the training file differ from the rest: tank levels (LIT101, LIT301, LIT401) fill from empty, AIT203 starts high, AIT401 reads 0 ([finding 1](#what-we-found)).
- **The long attack:** the widest red band is visible in most channels of stages 3 to 5: flows (FIT401, FIT501–FIT504), pressures (PIT501–PIT503) and pumps (P402, P501) drop to zero together ([finding 2](#what-we-found)).
- **Short attacks** are thin red lines; many leave no visible trace at this scale.
- **Normal behavior moves in test:** AIT201 drifts down through the test file ([finding 4](#what-we-found)), and P201, constant in training, starts switching in the test file ([finding 3](#what-we-found)).
- **On/off channels** (pumps, valves) switch every few rows, so their stretches spread over the whole range (wide gray band); the blue mean then reads as the share of time spent on.

## What we found

How each measure is defined: [how we measured](how-we-measured.md#the-measurements). The full tables are in [Measurements](#measurements).

1. **The training file starts with most of a day of plant start-up.**
   - Over the first 3,600 rows (the first hour), channels such as AIT501, P301, FIT501 and FIT401 sit about 8 standard deviations from their mean over the whole file; over the first 18,000 rows (5 hours), still up to 2.8.
   - Two analyzers take longer still: AIT401 reads exactly 0 for the first 77,457 rows (21.5 hours, until 2015-12-23 14:00:57), then about 149; AIT203 stays above 400 until row 69,261 (19.2 hours), then settles around 330. So the start-up lasts most of the first day, not a few minutes.
   - Version 1 already removed the first 30 minutes ([the dataset](#the-dataset)); the rest of the start-up is still there.
   - After it, normal operation is stable: the start-up shows only in the first of 5 blocks of the training file ([drift table](#drift-across-the-training-file)).
   - **Why it matters:** **our reading:** including it in training teaches the model a state that never returns, and it also [bends the mean and standard deviation the scaler is fitted on](../../knowledge/data-preparation/normalization.md#what-they-do-to-the-data). Rows to drop: [For the protocol](#for-the-protocol).
2. **One attack dominates the labels.**
   - The test file has 54,621 anomalous points (12.14%) in 35 stretches, from 101 to 35,900 points long, median 444.
   - The longest stretch, 35,900 points, holds 65.7% of all anomalous points. It is the long attack of the figure, which shuts down flows, pressures and pumps of stages 3 to 5.
   - **Why it matters:** [point-wise metrics](../../knowledge/evaluation/precision-recall-f1.md#counting-hits-and-misses) mostly measure that one attack ([point adjustment](../../knowledge/time-series/evaluation/point-adjustment.md)); a detector that finds it and misses most of the other 34 can still score well.
3. **[Pumps constant in training move in test](../../knowledge/time-series/data-preparation/normalization.md#in-anomaly-detection-when-a-constant-channel-moves).**
   - 11 pumps never change in train (`P102`, `P201`, `P202`, `P204`, `P206`, `P401`, `P403`, `P404`, `P502`, `P601`, `P603`): a model learns nothing from them.
   - Five of them switch state in test: `P102`, `P201`, `P204`, `P206` and `P403`. For example `P201` is on for 54,471 test points, starting 119,814 rows into the test file.
   - Most of those changes are not labeled as attacks: `P201` is on during only 739 anomalous points.
   - **Why it matters:** any detector that scaled them on train sees a change no training point ever had, so these channels raise anomaly scores on normal test points (false alarms).
4. **Some analyzers shift between the normal and the attack capture.**
   - Normal test points against train: the median channel moves 0.05 standard deviations, but 5 channels move by more than 1: `AIT201` by 10.9, `AIT402` 1.7, `AIT501` 1.6, `AIT202` 1.5, `AIT502` 1.3.
   - `AIT201` stays between 252 and 273 in train, but its normal test values go down to 168.
   - **Our reading:** analyzers [drift](../../knowledge/time-series/drift/drift-in-time-series.md#in-anomaly-detection) (or are recalibrated) between the normal and the attack capture.
   - **Why it matters:** part of what a detector flags in test is a shift of normal operation, not an attack, so the test set mixes attacks with a [distribution shift](../../knowledge/drift/distribution-shift.md) of the normal data.
5. **The license forbids redistribution, but the TSLib copy redistributes it.**
   - iTrust gives the data on request, and whoever receives it agrees "not [to] share the dataset with others, whether in a private or public setting" ([terms of usage](https://www.sutd.edu.sg/itrust/itrust-labs/datasets/terms-of-usage/)).
   - **The TSLib copy redistributes it under a CC-BY-4.0 (Creative Commons Attribution 4.0) label**, which these terms don't allow.
   - **Why it matters:** where this work's data comes from is a choice made knowing these terms ([For the protocol](#for-the-protocol)).
6. **The CSVs have no timestamps, and the test file has one gap.**
   - The spreadsheets have timestamps; the conversion dropped them ([the copy](#the-tslib-copy-compared-with-the-original)).
   - In the test file, 81 seconds are missing (2015-12-31 21:00:36 to 21:01:58); every other step is 1 second.
   - **Why it matters:** the CSVs don't show the gap, so a [window](../../knowledge/time-series/data-preparation/windows.md#windows-for-anomaly-detection) that crosses it joins two readings 81 seconds apart as if they were consecutive.

## How others use it

- **The source paper:** the testbed paper describes no released dataset (mathur2016swat, Data collection), so it gives no protocol.
- **TSLib** (commit `4e938a17`, [the library's doc](../time-series-library.md#how-it-splits-and-scales-the-data)):
  - **Train:** the whole training file, start-up included.
  - **[Validation](../../knowledge/evaluation/model-selection.md#three-roles-of-data):** the last 20% of the training file (99,000 rows), also trained on.
  - **Test:** the whole test file.
  - **Scaling:** [standardization](../../knowledge/data-preparation/normalization.md#the-main-methods) [fitted on the training file](../../knowledge/data-preparation/normalization.md#learn-the-scaling-on-the-training-data-only).

## For the protocol

**Chosen so far:** the start-up, the first 77,457 rows, is dropped ([before dividing](../protocol/segment-sizes.md#before-dividing)). Then the 14 channels constant in the rest of the training file are dropped: the 11 pumps of [finding 3](#what-we-found), and P402, P501 and UV401, which move only during the start-up.

- **Where this work's data comes from:** the TSLib copy, not iTrust's files: the author's choice, made knowing the terms ([finding 5](#what-we-found)). Any published result still credits iTrust, as the terms ask of every user.
- **Drop the start-up before training.** Version 1 removes only the first 30 minutes; the plant settles much later ([finding 1](#what-we-found)). Options, from the measurements:
  - 3,600 rows (1 hour): the worst outliers;
  - 18,000 rows (5 hours): tanks full;
  - 77,457 rows (21.5 hours): until AIT401 starts reading, 15.6% of the training file.
  - **Recommended: 77,457**, the first point where every channel behaves as it does for the rest of the file.
- **Channels constant in train** ([finding 3](#what-we-found)), chosen: dropped. Kept, they would fire in test.
- **The gap of 81 seconds** in the test file ([finding 6](#what-we-found)): chosen, windows may cross it. It touches about 100 of the 449,820 scoring windows, and joining the two sides changes less than splitting the file would.
- **Report how much of a score comes from the longest attack** ([finding 2](#what-we-found)).

## Reference

### The TSLib copy compared with the original

- **Which files:** the copy's `SWaT` configuration reads `swat_train2.csv` (495,000 rows) as train and `swat2.csv` (449,919 rows) as test.
- **How they were made:** the copy's `SWaT/data.py` converts `SWaT_Dataset_Normal_v1.xlsx` (version 1) to CSV, keeps the 51 values and turns the `Normal/Attack` text into 0 and 1, writing `swat_train2.csv`.
- **Checked against the spreadsheets** the copy also holds (iTrust's own files): `swat_train2.csv` is `SWaT_Dataset_Normal_v1.xlsx` and `swat2.csv` is `SWaT_Dataset_Attack_v0.xlsx`, row for row and value for value. Only the timestamp column is dropped.
- **The timestamps, from the spreadsheets:**

| File | First | Last | Rows | Seconds spanned |
|---|---|---|---|---|
| training (`Normal_v1`) | 2015-12-22 16:30:00 | 2015-12-28 09:59:59 | 495,000 | 495,000 (5.7 days) |
| test (`Attack_v0`) | 2015-12-28 10:00:00 | 2016-01-02 14:59:59 | 449,919 | 450,000 (5.2 days) |

- **One continuous recording:** the test file starts one second after the training file ends, so the two can be read as one series.
- **One gap in the test file:** 81 seconds ([finding 6](#what-we-found)).
- **Not 7 and 4 days:** iTrust's page speaks of 7 days of normal operation and 4 with attacks; the files hold 5.7 and 5.2 days. **Our reading:** the normal file starts later than the recording (version 1, and possibly more removed before release), and the attack file includes normal operation around the attacks.
- **A typo in the labels:** the attack spreadsheet uses three label texts, `Normal`, `Attack` and `A ttack`; the conversion turns everything that isn't `Normal` into 1, so the labels in the CSV are right.
- **Leading spaces** in 7 column names (`' MV101'`, `' AIT201'`, `' MV201'`, `' P201'`, `' P202'`, `' P204'`, `' MV303'`), inherited from the conversion script's header.

### Measurements

How each measure is defined: [how we measured](how-we-measured.md#the-measurements).

#### Structure and quality

| | Train | Test |
|---|---|---|
| Rows | 495,000 | 449,919 |
| Channels | 51 | 51 |
| Missing values | 0 | 0 |
| Rows identical to the previous row | 9,649 | 8,121 |
| Constant channels | 11 | 7 |
| Anomalous points | 0 | 54,621 (12.14%) |

- **Constant channels in train:** the 11 pumps of [finding 3](#what-we-found).
- **Channel types and correlation:** in [The channels](#the-channels).
- **The start of the training file** and **normal behavior between the two captures:** [finding 1](#what-we-found) and [finding 4](#what-we-found).

#### Labels

- **35 anomalous stretches** in test, against the 41 attacks iTrust reports. **Our reading:** some attacks may be adjacent, overlap, or leave no labeled trace; the sources read don't say.
- **Stretch length** and the share of the longest stretch: [finding 2](#what-we-found).
- **Uneven in time:** the anomalous share is 6.3%, 26.4% and 3.8% in the three thirds of the test file.

#### Periodicity

- **LIT101 (tank level, stage 1):** [autocorrelation](../../knowledge/time-series/structure/autocorrelation.md#what-the-acf-shows) peaks at 4,202, 8,436 and 12,644 steps, about 70, 141 and 211 minutes (0.83, 0.67, 0.55): a regular [fill-and-drain cycle](../../knowledge/time-series/structure/patterns.md#seasonality) of about 70 minutes.
- **No daily cycle** is visible: autocorrelation 0.08 at one day, 86,400 steps.

#### Drift across the training file

5 blocks of 99,000 rows:

| Block | Median shift | Max shift | Median spread ratio |
|---|---|---|---|
| 1 | 0.15 | 1.76 | 1.13 |
| 2 | 0.06 | 0.90 | 0.85 |
| 3 | 0.05 | 0.73 | 0.37 |
| 4 | 0.05 | 0.79 | 0.65 |
| 5 | 0.06 | 1.06 | 0.64 |

- Apart from the start-up in block 1, normal operation is stable: the typical channel stays within 0.06 standard deviations of its mean.

## Sources

- [mathur2016swat](../../literature/mathur2016swat.md): the testbed, the channel naming.
- iTrust's [SWaT dataset page](https://www.sutd.edu.sg/itrust/itrust-labs/datasets/dataset-characteristics/swat/) (11 days, 51 sensors and actuators, 41 attacks, versions 0 and 1) and [terms of usage](https://www.sutd.edu.sg/itrust/itrust-labs/datasets/terms-of-usage/) (read 2026-12-04).
- [thuml2026time](../../literature/thuml2026time.md): the TSLib code, for its split and scaling.
- TSLib copy on [Hugging Face](https://huggingface.co/datasets/thuml/Time-Series-Library/tree/2b66e59ee19dac8f6f19fb5d4997f289fdfea357), revision `2b66e59e`: `SWaT/data.py` and the two CSVs.
