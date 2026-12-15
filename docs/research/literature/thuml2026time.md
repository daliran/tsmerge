# thuml2026time — Time-Series-Library (TSLib)

- **Status:** reference: a checklist, not a verified note
- **Reference:** THUML, *Time-Series-Library*, public code, MIT license, pinned at commit `4e938a17` (2026-04-18) ([references.bib](references.bib))
- **Code:** <https://github.com/thuml/Time-Series-Library>
- **Paper:** [wang2026deep](wang2026deep.md) presents the library and its benchmark.

## What it is

The benchmark code behind the time-series survey [wang2026deep](wang2026deep.md): many deep time-series models and datasets behind one interface, covering forecasting, imputation, classification and anomaly detection.

Benchmark numbers in the papers we read often come from it, so its defaults are the de-facto protocol.

## Why this file is a checklist

Our notes found protocol details the papers don't state.

The code is where they're settled, but reading all of it now would be work without a use.

So this file lists what to check, each with where the question came from; an item is checked when an experiment needs the answer.

- **Pinned:** every answer refers to the commit above, with `file:line`. If we move to a newer commit, the checked items are checked again.
- **Read-only:** a local clone, if needed, lives outside the repository or in a git-ignored folder; nothing from the library is copied in.
  - Copying code would be a separate decision, and its MIT license would then require keeping its copyright notice.

## Things to check

| # | Question | Raised in | Status |
|---|---|---|---|
| 1 | Train/validation/test split ratios, per dataset | [wang2026deep](wang2026deep.md) (no split ratios in the paper) | checked (2026-12-15): ETT fixed at 12/4/4 months of 30 days (`data_provider/data_loader.py:63-64`, `163-164`); the other forecasting datasets 70/10/20, rounded down (`data_provider/data_loader.py:272-276`); anomaly detection: the whole training file, its last 20% as validation (item 8) |
| 2 | Window stride for training and evaluation | [wang2026deep](wang2026deep.md) | checked (2026-12-15): forecasting windows start at every step, `len(data_x) - seq_len - pred_len + 1` of them (`data_provider/data_loader.py:115`, `217`); anomaly detection: item 7 |
| 3 | Which normalization the benchmark runs apply, and with which statistics | [wang2026deep](wang2026deep.md) | checked (2026-12-15): standardization fitted on the training part only (`data_provider/data_loader.py:76`, `176`, `288`, `435`, `626`, `682`); TimesNet also normalizes each input window inside the model (`models/TimesNet.py:104-107`, `159-164`) |
| 4 | The denormalization formula: the paper's printed version isn't the inverse of its normalization | [wang2026deep](wang2026deep.md) | to check |
| 5 | Anomaly detection: window length, how reconstruction error becomes a label (the threshold rule) | [wang2026deep](wang2026deep.md), [wu2023timesnet](wu2023timesnet.md) | checked (2026-12-14): the window is `seq_len` (100 in the PSM scripts, e.g. `scripts/anomaly_detection/PSM/TimesNet.sh`); a time step's score is its reconstruction error averaged over channels (`exp/exp_anomaly_detection.py:150,165`); the threshold is the `100 - anomaly_ratio` percentile of training and test scores together, so it sees the test scores and assumes the anomaly rate is known (`exp/exp_anomaly_detection.py:172-173`) |
| 6 | Anomaly detection: whether point adjustment is applied | [wang2026deep](wang2026deep.md), [wu2023timesnet](wu2023timesnet.md) | checked (2026-12-14): yes, always, before precision, recall and F1 are computed (`exp/exp_anomaly_detection.py:186`, `utils/tools.py:95`) |
| 7 | Anomaly detection: how window scores are mapped back to time steps | [wu2023timesnet](wu2023timesnet.md) | checked (2026-12-14): they aren't. The scores and labels of every window are concatenated (`exp/exp_anomaly_detection.py:170,178`). Windows overlap with stride 1 for PSM, MSL, SMAP and SWaT (`data_provider/data_loader.py:413,475,538,663`), so a time step is counted once for each window that contains it; SMD uses stride 100, equal to its window, so its windows don't overlap (`data_provider/data_loader.py:603`) |
| 8 | Anomaly detection: which data the validation set holds | checking item 5 | checked (2026-12-14): the last 20% of the training data, which the model is also trained on, in every anomaly-detection loader (`data_provider/data_loader.py:444,507,571,632,688`), so early stopping (`exp/exp_anomaly_detection.py:116`) checks data already seen |
| 9 | Anomaly detection: whether test data is used during training | checking item 5 | checked (2026-12-14): the test loss is computed and printed every epoch, not used for any choice (`exp/exp_anomaly_detection.py:113`) |

When an item is checked, its status becomes `checked (YYYY-MM-DD): <answer>, <file:line>`.
