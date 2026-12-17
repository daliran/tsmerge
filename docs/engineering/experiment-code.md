# Experiment code

How the code of the experiments is organized: the shared functions, one program per kind of run, and one file per experiment.

- **Status:** the agreed design. The code is still to be written, except what [tsmerge/](../../tsmerge/README.md) lists.
- **What the runs do, and why these five kinds,** is in [how experiments run](../research/method/how-experiments-run.md).
- **Why the code is organized this way:** [ED-0040](decisions/ED-0040-experiment-structure.md).

## The three layers

```
tsmerge/
├─ datasets.py  split.py  models/  training.py        shared functions
│  methods.py  merging.py  evaluation.py
│  geometry.py  results.py  run.py
├─ tune.py  base.py  update.py  merge.py  analyze.py  programs, one per kind of run
└─ experiments/
   └─ e0001_references.py  …                          one file per experiment
```

| Layer | What it is | Rule |
|---|---|---|
| Shared functions | plain functions, imported by the programs | tested: a mistake here reaches every result |
| Programs | Python files started from the terminal, `python -m tsmerge.<program>`: what a run executes; each reads from top to bottom | no logic that a second program would need |
| Experiment files | the list of runs of one experiment, and the code of its tables | never train or score anything |

### The shared functions

| Module | What it does |
|---|---|
| `datasets.py` | downloads the files and checks their checksums (exists); reads and cleans them |
| `split.py` | cuts a series into segments, learns the scaler, makes windows ([protocol](../research/method/protocol/README.md)) |
| `models/` | the masked autoencoder, and a wrapper around the [copied TimesNet](../../third_party/time_series_library/README.md) |
| `training.py` | one training loop, with early stopping, for every method |
| `methods.py` | for each update method: which data and which starting model each update uses |
| `merging.py` | every form of task arithmetic, on saved weights |
| `evaluation.py` | the metrics, and the scores of one model on every held-out part |
| `geometry.py` | the measures on task vectors |
| `results.py` | joins the records of many runs into one table ([ED-0026](decisions/ED-0026-results-format.md)) |
| `run.py` | folders, seeds and records (exists); one random generator per draw ([seeds](../research/method/protocol/seeds.md#what-each-seed-controls)) |
| `protocol_numbers.py` | recomputes the numbers that decided the protocol: the MASE divisors ([metrics](../research/method/protocol/metrics.md#how-mase-is-divided)), the compression ([scaling](../research/method/protocol/scaling.md)), raw data against task vectors, the exact rows of every split, the channels that get faults. If a segment size changes, it shows which docs are out of date |

### When something doesn't fit

An experiment that needs something unusual gets **its own program, which calls the shared functions.** An option joins a shared program only when a second experiment needs it. This keeps the programs short.

## Describing a run

Every setting is an option of the program, with a default, and all of them end up in [`config.json`](runs.md#configjson-what-the-run-computed-with):

```bash
python -m tsmerge.base   --dataset etth1 --cut 100 --seed 0
python -m tsmerge.update --dataset etth1 --cut 100 --seed 0 --method separate
python -m tsmerge.update --dataset etth1 --cut 100 --seed 0 --method sequential --form ewc
python -m tsmerge.merge  --dataset etth1 --cut 100 --seed 0 --forms standard ties dare
```

- **Tuned settings** are kept in one small file per dataset, committed, and read by every later run ([conventions](conventions.md#settings)).
- **Runs that read other runs** name them with `INPUTS` ([ED-0021](decisions/ED-0021-runs-and-their-inputs.md)). The program stops if an input has another dataset, cut, seed, model or split.
- **A run belongs to the experiment that first needs it.** Later experiments read it as an input and don't run it again.

## What a run saves

| Kind of run | Models kept in `checkpoints/` |
|---|---|
| Tune | none |
| Base | the original model |
| Update, separate fine-tuning | every fine-tuned model: these are the task vectors |
| Update, joint training with little history | the two models used to start over |
| Any other Update; Merge | none, only scores |
| Analyze | none, only measures |

In anomaly detection, the final comparisons also save the score of every step of the test file, in `results/`: they are needed to leave out one anomaly at a time ([comparing](../research/method/protocol/comparing.md#in-anomaly-detection-does-the-win-rest-on-one-anomaly)).

### Keeping the models safe

Several experiments read the same original models and task vectors. On the cluster they are in `/work`, which has no backup. If they were lost, models trained again might not be identical, and new merges would no longer match the scores already recorded.

1. **When an experiment ends,** its Base runs and its separate fine-tuning runs are pulled with their models, `scripts/cluster/pull.sh --checkpoints <experiment>`, and copied to the second place used for backups ([running](running.md#safety-net)). About 20 GB in all.
2. **Every saved model has a checksum** (SHA-256), written next to it when it is saved. A program that reads a model checks it first, and stops if it differs.

### The results table

Each score is one record of [`metrics.json`](runs.md#resultsmetricsjson-what-the-run-measured), which gains these fields, all optional. `run.write_metrics()` and [runs.md](runs.md) are extended when the first program is written:

| Field | Meaning | Example |
|---|---|---|
| `update` | how many data dumps the model has seen | `3` |
| `part` | the held-out part it is scored on | `dump_01`, `test_block` |
| `form` | the form of merging, in a Merge run | `ties` |
| `chosen_by` | the rule that chose the settings | `recent_3` |
| `settings` | the values this score was obtained with, when a run tries several | `{"strength": 0.5, "recency": 0.9}` |

## Speed

These models are small: one training step takes 10 to 25 milliseconds on a GPU (graphics processing unit). Preparing the batches can easily take longer than that, and then the GPU waits.

- **The whole scaled series stays on the GPU,** and a batch is cut from it by indexing, with no data-loader workers. The largest dataset, SWaT (Secure Water Treatment), takes under 200 MB.
- **The time per step is recorded,** so a slow loop is noticed on the first run.

The estimates are in [compute and storage](compute-and-storage.md).

## Tests

| What | Checked by |
|---|---|
| The split | the row counts of every dataset equal those in [segment sizes](../research/method/protocol/segment-sizes.md) |
| No leakage | no training window touches a held-out tail or the test block; the scaler sees only the base segment; changing the 24 steps to predict doesn't change the forecast |
| Merging | hand-computed cases; all weights at zero gives back the original model; one task vector with weight 1 gives back its fine-tuned model |
| Metrics | hand-computed cases; repeating the last value gets the same MASE (mean absolute scaled error) with two different scalers |
| Random draws | two methods with the same seed get the same faults and the same scoring masks |
| Each program | a complete run on a small synthetic series, on the CPU (central processing unit) |

The PyTorch pitfalls to avoid are in [pytorch.md](pytorch.md).

## The order of writing

1. The cleaning in `datasets.py`, `split.py` and `protocol_numbers.py`, with their tests.
2. The masked autoencoder, `training.py`, `evaluation.py`, the new fields of the results table, `base.py`: one real run, to measure time and size.
3. `tune.py`, `methods.py`, `update.py`, then experiment 1.
4. `merging.py`, `merge.py`, `geometry.py`, `analyze.py`, then experiments 2 and 3.
5. The TimesNet wrapper.

SWaT runs last, when everything else is done ([the order of the datasets](../research/method/experiment-plan.md#the-order-of-the-datasets)).
