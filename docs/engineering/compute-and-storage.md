# Compute and storage

How much GPU (graphics processing unit) time and disk space the experiments should need. These are estimates made before the code exists; the first real runs replace them.

## Compute

In GPU-hours:

| | If no run stops early | With early stopping (assumed) |
|---|---|---|
| Masked autoencoder, every experiment | 227 | 146 |
| TimesNet, experiment 8 | 510 | 350 |
| **Total** | **about 740** | **about 500** |

**The budget:** 12,000 standard hours a year, at least 6 per GPU-hour ([accounts and budget](cluster.md#accounts-and-budget)), so about 2,000 GPU-hours a year.

### Where the time goes

By dataset, if no run stops early:

| Dataset | Masked autoencoder | TimesNet |
|---|---|---|
| ETTh1, ETTh2 | 17 each | 23 each |
| Weather | 36 | 45 |
| Exchange rate | 5 | 15 |
| Traffic | 17 | not run |
| PSM | 54 | 102 |
| SMD, five machines | 23 | 110 |
| SWaT | 58 | 194 |

By kind of work, for the masked autoencoder:

| Work | GPU-hours |
|---|---|
| Tuning | 5 |
| Original models and updates | 22 |
| Joint training | 34 |
| L2-SP (L2 penalty toward the starting point) and EWC (elastic weight consolidation) | 6 |
| Little history, every method again | 54 |
| Without per-window normalization, every method again | 51 |
| Data dump sizes | 49 |
| Scoring the anomaly-detection test files | 8 |

- **Anomaly detection takes most of it:** its series are longer and its models train for up to 300 epochs.
- **TimesNet costs about twice the masked autoencoder,** although it runs in one experiment only: it takes 13 to 30 times longer per training window.

### SWaT runs last

SWaT alone takes about a third of the total, so it is run after every other dataset ([why](../research/method/experiment-plan.md#the-order-of-the-datasets)):

| GPU-hours | If no run stops early | With early stopping (assumed) |
|---|---|---|
| Every other dataset | about 485 | about 305 |
| SWaT: experiment 1 only | about 16 | about 12 |
| SWaT: everything | 252 | 193 |

The second row is what it takes to know whether SWaT has room to improve. If it doesn't, the rest of its hours are never spent.

### How it was estimated

- **The time per training step** was measured on a local GPU of the Turing generation, with random data and a stand-in of the masked autoencoder of the planned size.
- **The number of steps** comes from the [segment sizes](../research/method/protocol/segment-sizes.md), the [windows](../research/method/protocol/windows.md) and the epochs in [training](../research/method/protocol/training.md).
- **Scoring** uses 5 passes per window ([models](../research/method/models.md#the-masked-autoencoder)).
- **Early stopping** is assumed to end forecasting after 30% of the epochs and anomaly detection after 75%; fine-tuning after 70% and 80%.

### What it leaves out

- the time to prepare batches, the validation at every epoch and the metrics: a slow training loop could multiply the masked autoencoder's hours ([speed](experiment-code.md#speed));
- tuning the variant without per-window normalization (at most 5 GPU-hours), L2-SP and EWC at the other two cuts (under 2), the five SMD machines used only for choices (about 1), the faulty data dump runs, starting over, TimesNet's scoring, the library's reference run, failed and repeated runs.

### If it costs too much

In this order:

1. TimesNet on SWaT, then on the other anomaly-detection datasets;
2. fewer cuts in the final forecasting comparisons ([rolling origin](../research/method/protocol/rolling-origin.md#cost)).

## Storage

| What | Size |
|---|---|
| The datasets | about 0.75 GB |
| One masked autoencoder | about 3 MB; 5.5 MB on Traffic |
| One TimesNet | 2 to 19 MB; 1.2 GB on Traffic, where it isn't run |
| All the masked autoencoders kept | about 12 GB |
| All the TimesNets kept | about 7 GB |

- **The raw data usually take less space than the task vectors** ([raw data against task vectors](../research/method/data-against-task-vectors.md)).
- **The total, about 20 GB, fits the 100 GB of `/work`** ([storage](cluster.md#storage)), because only the models another run needs are kept ([what a run saves](experiment-code.md#what-a-run-saves)). Keeping every model of every method would take about 120 GB.
- **A larger model chosen by tuning changes this:** width 256 instead of 128 means about four times the size.
