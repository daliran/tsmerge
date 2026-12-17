# Protocol

How every experiment of this work is run and judged: how the data are split and scaled, the windows, how models are trained and settings chosen, the metrics, and when a difference is real. The methods compared are in [update methods](../update-methods.md).

- **Each doc describes one part of the protocol,** with its options and their trade-offs.
- **Each doc lays out its options and the reason for its choice;** a separate research decision ([decisions](../../decisions/README.md)) is written only when real alternatives need more room than the doc gives them.
- The general concepts are in [knowledge/](../../knowledge/README.md); the datasets in [datasets/](../datasets/README.md).

Each doc starts with the idea in one sentence, its status, and the docs it builds on; pictures and the script that draws them are in [assets/](assets/README.md).

## Index

| Doc | What it covers | Status |
|---|---|---|
| [segmented-split.md](segmented-split.md) | Cutting a series into a base segment, task segments with held-out tails, and a test block, so every method uses the same data | chosen |
| [segment-sizes.md](segment-sizes.md) | How each dataset is divided, for forecasting and for anomaly detection: the base segment, the data dumps, the rows of every part, and the sizes tried | chosen |
| [rolling-origin.md](rolling-origin.md) | Every forecasting run on a window of 80% of the series; the final comparisons repeated on three windows ending at different points | chosen |
| [scaling.md](scaling.md) | Which data the scaler is learned on: the base segment only, then kept fixed | chosen |
| [windows.md](windows.md) | The input and predicted lengths, and which windows train and which are scored | chosen |
| [training.md](training.md) | The original model's search, the shared fine-tuning budget, and how each method's settings are tuned | chosen |
| [seeds.md](seeds.md) | Which seeds are used, what each one controls, and whether a run repeats exactly | chosen |
| [metrics.md](metrics.md) | The common and the newer metrics, what each goal is measured on, and cost | chosen |
| [comparing.md](comparing.md) | When a difference between two methods is real: paired runs and the sign test | chosen |
