# SMD (Server Machine Dataset)

**In one sentence:** 38 anonymous metrics from each of 28 server machines, each machine split into a training half and a labeled test half; an [anomaly detection](../../knowledge/time-series/tasks/anomaly-detection.md#the-task) benchmark that is really 28 separate datasets, which the TSLib copy glues together in an order that hides where one machine ends and the next begins.

| | |
|---|---|
| Task | anomaly detection; the labels mark anomalous rows of each machine's test half |
| What | 38 anonymized metrics per server machine, 28 machines in three groups (1-1 to 1-8, 2-1 to 2-9, 3-1 to 3-11) |
| Where and when | "collected ... from a large Internet company", unnamed, over 5 weeks, one row a minute ([su2019robust](../../literature/su2019robust.md), p. 10); the files carry no timestamps |
| Size | per machine 23,687 to 28,743 training rows and the same number of test rows × 38 [channels](../../knowledge/time-series/time-series.md#univariate-and-multivariate); 708,405 training and 708,420 test rows in all |
| Source | released with the OmniAnomaly paper (Su et al., KDD (Knowledge Discovery and Data Mining) 2019) in the [OmniAnomaly repository](https://github.com/NetManAIOps/OmniAnomaly), folder `ServerMachineDataset` ([su2019robust](../../literature/su2019robust.md)) |
| License | MIT, from `ServerMachineDataset/LICENSE` ("Copyright (c) 2021 NetManAIOps-SMD") |
| In the TSLib copy | `SMD/SMD_train.npy`, `SMD_test.npy`, `SMD_test_label.npy`: the 28 machines concatenated, values unchanged, in an order that is neither alphabetical nor numeric |

## What it records

SMD is a collection of 28 server machines, each with the same 38 metrics recorded over time. Each machine is a small dataset of its own: a training half [without labels](../../knowledge/time-series/tasks/anomaly-detection.md#labels-usually-there-are-none) and a test half where anomalous rows are marked.

- **The release says little in its files.** The repository's README calls the folder "SMD (Server Machine Dataset)"; the metrics have no names (here: channel 0 to channel 37). The paper calls the machines "entities", recorded for 5 weeks at one row a minute, and names only some of the metrics: CPU load, network usage, memory usage, and eight more in one figure; the full list of 38 isn't given ([su2019robust](../../literature/su2019robust.md), pp. 1–2, 10).
- **Per machine, four files:** `train/`, `test/`, `test_label/` (a 0 or 1 per test row) and `interpretation_label/`.
- **Interpretation labels** say, for each anomaly, which channels are involved, e.g. `15849-16368:1,9,10,12,13,14,15` (rows 15,849 to 16,368, channels 1, 9, 10, 12, 13, 14, 15). They number channels from 1 to 38, so channel 1 there is channel 0 here (read that way, the listed channels move more during their anomalies than read from 0).
- **The values are already [scaled](../../knowledge/data-preparation/normalization.md#the-main-methods)** between 0 and 1 (finding 5).

## What the data look like

How to read them: [how we measured](how-we-measured.md#the-figures). The figures use SMD's original per-machine files, since the copy can't be split back into machines (finding 2).

![SMD machine 1-1, all 38 channels, the training half then the test half: several channels constant, a group of channels with the same shape, anomalies as short red bursts late in the test half](assets/smd-features.png)

- **Machine 1-1** (the first machine; one machine shown, by a fixed rule): several channels are [constant](../../knowledge/time-series/data-preparation/normalization.md#constant-channels), eleven channels trace almost the same curve, and the anomalies are five bursts of 409 to 721 rows plus three of 2 or 3 rows, in the second half of the test file.

![Per machine: the anomalous share of the test half, from under 1% to 16%, and the share of normal test rows outside the training range, from almost none to 95%](assets/smd-machines.png)

- **The 28 machines differ a lot:** in how many anomalies they hold (top) and in how far their [normal behavior moves away from training](../../knowledge/drift/distribution-shift.md#in-anomaly-detection) in the test half (bottom).

## What we found

1. **SMD is 28 different datasets, and they differ a lot.**
   - The anomalous share of the test half goes from 0.42% (machine 1-5) to 15.65% (1-6); the number of anomalous stretches from 1 (2-8) to 30 (1-6).
   - The share of normal test rows with a channel outside its training range goes from 0.17% (1-2) to 94.92% (3-11); 9 of the 28 machines are above 40%.
   - **Why it matters:** a single score over all of SMD mixes easy and hard machines; per-machine results (or at least their spread) are more honest. Machines are also natural tasks for [continual learning](../../knowledge/time-series/learning/continual-learning-in-time-series.md#three-ways-a-series-becomes-a-continual-problem): related, but not alike.
2. **The TSLib copy hides the machine boundaries.**
   - The copy concatenates the 28 training halves into one array (708,405 rows), and the test halves the same way, in the order 1-5, 2-7, 2-6, 3-2, 3-11, 2-5, 1-8, 1-3, 3-4, 2-2, 1-4, 3-10, 2-9, 1-7, 3-7, 1-6, 2-3, 3-8, 3-5, 3-3, 1-1, 1-2, 2-1, 2-8, 2-4, 3-9, 3-6, 3-1. Nothing in the copy marks where a machine ends: no row has 60% or more of its channels jump by more than 0.5 at once.
   - **Why it matters:** cutting the copy "in time order" cuts across machines; [windows cross from one machine to the next](../../knowledge/time-series/learning/continual-learning-in-time-series.md#windows-must-not-cross-period-boundaries); any [drift](../../knowledge/time-series/drift/drift-in-time-series.md#the-idea) seen along it is machine identity, not change over time.
3. **TSLib's validation part is five whole machines and a third of another.**
   - TSLib [validates](../../knowledge/evaluation/model-selection.md#three-roles-of-data) on the last 20% of the concatenated training array, 141,681 rows: machines 2-8, 2-4, 3-9, 3-6 and 3-1 entirely, and the last 34% of 2-1. It also trains on them.
   - **Why it matters:** it is neither held out nor a later period: it is a few particular machines.
4. **In many machines, normal behavior in the test half leaves the training range** (finding 1, bottom chart).
   - On machine 3-11, 94.92% of the normal test rows have a channel outside its training range; on 3-4, 87.97%; on 1-6, 83.69%.
   - **Why it matters:** on those machines a detector trained on the training half will raise many [false alarms](../../knowledge/time-series/drift/drift-in-time-series.md#in-anomaly-detection) on normal rows; drift is part of the task.
5. **The values were scaled per machine with the test half included.**
   - On every machine, every channel's minimum over the training and test halves together is exactly 0, and 29 to 36 of the 38 channels reach exactly 1.
   - **Our reading:** each machine was min-max scaled over both halves before release; the scale [carries information from the test half](../../knowledge/time-series/data-preparation/splitting.md#the-rule-not-to-break).
6. **Several channels carry nothing, and some are near-copies.**
   - Channel 7 is constant on every machine; each machine has 2 to 10 constant channels.
   - On machine 1-1, eleven channels (3, 18, 19, 20, 21, 24, 27, 30, 31, 34, 35) each correlate above 0.95 with at least four others.
   - **Why it matters:** the 38 channels hold fewer independent signals than they seem; constant channels scaled by TSLib (standard deviation 0) need care.
7. **Anomalies are short and few, and each involves a handful of channels.**
   - Over the 28 machines: 29,444 anomalous test rows (4.16%), in 327 stretches; lengths from 2 to 3,161 rows, median 11, quartiles 4 and 72.5. The longest holds 10.7% of the anomalous rows.
   - The interpretation labels list 327 anomalies, with 1 to 34 channels each (median 4); the channels most often involved are 13, 9, 1, 12 and 14 in their numbering (12, 8, 0, 11 and 13 here).
   - **Why it matters:** unlike PSM and SWaT, no single event dominates; and the interpretation labels allow checking whether a detector points at the right channels, not only the right rows.
8. **TSLib trains SMD on [windows taken every 100 rows](../../knowledge/time-series/data-preparation/windows.md#the-two-parameters-window-size-and-stride).**
   - The SMD loader's default step is 100, while the other datasets use every row (`data_loader.py`, line 603 at commit `4e938a17`).
   - **Why it matters:** TSLib's SMD models see about 1% of the possible training windows; results aren't comparable with a protocol that uses every window.

## How others use it

- **The source paper** ([su2019robust](../../literature/su2019robust.md)): training on the first half of each machine and testing on the second, 30% of the training half held out for validation, windows of 100 steps, a threshold from POT (Peaks-Over-Threshold) on the training scores, and **point adjustment for every metric** (pp. 3, 5–6, 10). The labels, and which metrics each anomaly involves, were made "by domain experts based on incident reports" (p. 10).
- **TSLib** (commit `4e938a17`, [the library's doc](../time-series-library.md#how-it-splits-and-scales-the-data)):
  - train: the whole concatenated training array, 708,405 rows; validation: its last 20%, 141,681 rows (finding 3), also trained on; test: the concatenated test array;
  - [standardization fitted on the training array](../../knowledge/data-preparation/normalization.md#learn-the-scaling-on-the-training-data-only);
  - training windows every 100 rows (finding 8).

## For the protocol

**Chosen so far:** the five machines whose normal behavior moves furthest from training, 3-11, 3-4, 1-6, 3-9 and 3-1 ([finding 4](#what-we-found)), from the original per-machine files, each machine divided on its own, with a validation tail at the end of each part ([segment sizes](../protocol/segment-sizes.md#anomaly-detection)). Channels constant on a machine's training half are dropped. Five more machines, 3-5, 2-9, 3-8, 2-3 and 1-1, serve only to make two early choices ([e0001](../experiments/e0001-references-and-headroom.md#the-machines-used-only-for-choices)).

- **Use the original per-machine files,** not the copy, so machines stay separate. **Recommended.**
- **Per-machine or pooled** (chosen: one model per machine): train one model per machine, [one model over all](../../knowledge/learning/joint-training.md#the-idea), or a sequence of machines as continual tasks; report per-machine results and their spread either way.
- **Validation:** [hold out the end of each machine's training half](../../knowledge/time-series/evaluation/model-selection-in-time-series.md#two-ways-to-hold-out-validation-data), not whole machines.
- **Constant channels:** drop the ones constant on a machine (channel 7 everywhere), or keep them knowing they carry nothing.
- **Window step** (chosen: every 10 rows in training and every row in scoring, [windows](../protocol/windows.md#why-stride-10-in-anomaly-detection)); TSLib uses 100.

## Reference

### The TSLib copy compared with the original

- **Same values:** the copy's three arrays are the 28 per-machine files of `ServerMachineDataset` laid end to end, every machine found in full and contiguous, train and test in the same order, labels matching machine by machine.
- **The order** is the one listed in finding 2; it matches neither alphabetical nor numeric sorting.
- **The original release** is pinned here at commit `7fb0e0ac` (2021-02-12) of the OmniAnomaly repository; the figures read it from there.

### Measurements

How each measure is defined: [how we measured](how-we-measured.md#the-measurements).

**The copy** (28 machines concatenated): training array 708,405 × 38, test array 708,420 × 38, `float32`, values 0 to 1, no missing values, no rows identical to the previous row; channel 7 constant in both. The median longest flat run over channels is 164 rows in train, 204 in test.

**Per machine** (original files):

| Machine | Train rows | Test rows | Anomalous % | Stretches | Constant channels | Normal test rows outside the training range % |
|---|---|---|---|---|---|---|
| 1-1 | 28,479 | 28,479 | 9.46 | 8 | 8 | 30.1 |
| 1-2 | 23,694 | 23,694 | 2.29 | 10 | 5 | 0.17 |
| 1-3 | 23,702 | 23,703 | 3.45 | 12 | 4 | 7.99 |
| 1-4 | 23,706 | 23,707 | 3.04 | 12 | 4 | 4.08 |
| 1-5 | 23,705 | 23,706 | 0.42 | 7 | 8 | 9.37 |
| 1-6 | 23,688 | 23,689 | 15.65 | 30 | 5 | 83.69 |
| 1-7 | 23,697 | 23,697 | 10.12 | 13 | 4 | 1.47 |
| 1-8 | 23,698 | 23,699 | 3.22 | 20 | 8 | 11.31 |
| 2-1 | 23,693 | 23,694 | 4.94 | 13 | 5 | 1.61 |
| 2-2 | 23,699 | 23,700 | 11.95 | 11 | 7 | 4.94 |
| 2-3 | 23,688 | 23,689 | 1.14 | 10 | 7 | 35.67 |
| 2-4 | 23,689 | 23,689 | 7.15 | 20 | 8 | 11.24 |
| 2-5 | 23,688 | 23,689 | 4.14 | 21 | 7 | 9.63 |
| 2-6 | 28,743 | 28,743 | 1.48 | 8 | 8 | 25.48 |
| 2-7 | 23,696 | 23,696 | 1.76 | 20 | 8 | 26.72 |
| 2-8 | 23,702 | 23,703 | 0.68 | 1 | 7 | 63.65 |
| 2-9 | 28,722 | 28,722 | 6.11 | 10 | 8 | 45.95 |
| 3-1 | 28,700 | 28,700 | 1.07 | 4 | 8 | 66.33 |
| 3-2 | 23,702 | 23,703 | 4.68 | 10 | 6 | 3.63 |
| 3-3 | 23,703 | 23,703 | 2.67 | 26 | 2 | 0.33 |
| 3-4 | 23,687 | 23,687 | 4.12 | 8 | 8 | 87.97 |
| 3-5 | 23,690 | 23,691 | 1.80 | 11 | 10 | 55.38 |
| 3-6 | 28,726 | 28,726 | 4.16 | 11 | 8 | 6.96 |
| 3-7 | 28,705 | 28,705 | 1.51 | 5 | 5 | 30.08 |
| 3-8 | 28,703 | 28,704 | 4.78 | 6 | 8 | 44.09 |
| 3-9 | 28,713 | 28,713 | 1.06 | 4 | 8 | 69.33 |
| 3-10 | 23,692 | 23,693 | 4.42 | 13 | 9 | 22.38 |
| 3-11 | 28,695 | 28,696 | 0.69 | 3 | 9 | 94.92 |

- **Interpretation labels per machine** match the number of stretches except on 3-2 (9 against 10) and 3-3 (28 against 26).
- **Machine 1-1's anomalies:** stretches starting at test rows 15,849, 16,963, 18,071, 19,367, 20,786, 24,679, 26,114 and 27,554, of 546, 554, 457, 721, 409, 3, 2 and 2 rows.

## Sources

- [OmniAnomaly repository](https://github.com/NetManAIOps/OmniAnomaly), commit `7fb0e0ac`: the README (the dataset's name), `ServerMachineDataset/LICENSE`, and the per-machine `train`, `test`, `test_label` and `interpretation_label` files, compared and measured above (read 2026-12-04 and 2026-12-05).
- Su et al., "Robust Anomaly Detection for Multivariate Time Series through Stochastic Recurrent Neural Network", KDD 2019, DOI 10.1145/3292500.3330672: the source paper ([su2019robust](../../literature/su2019robust.md)).
- [thuml2026time](../../literature/thuml2026time.md): the TSLib code, for its split, scaling and window step.
- TSLib copy on [Hugging Face](https://huggingface.co/datasets/thuml/Time-Series-Library/tree/2b66e59ee19dac8f6f19fb5d4997f289fdfea357), revision `2b66e59e`.
