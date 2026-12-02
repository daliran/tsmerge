# Assets of the time-series model docs

The figures shown in the model docs of this folder, all drawn by [make_figures.py](make_figures.py) (how to run it: [the knowledge README](../../../README.md#figures)).

- Five are synthetic and illustrative, drawn from simple formulas with a fixed random seed; dlinear-toy.png runs a real, small least-squares fit on such a series.
- benchmark-bars.png plots numbers printed in a paper: the bars of Figure 9 of the TSLib (Time-Series-Library) survey, [wang2026deep](../../../../literature/wang2026deep.md) (p. 12).
- model-lineage.png places each model at the year of its paper as cited in the iTransformer and DLinear papers; DLinear at its 2022 preprint.

| Figure | What it shows | Shown in |
|---|---|---|
| token-kinds.png | The same 3-channel, 64-step series cut into tokens three ways: 64 point-wise tokens, 3 × 8 patches of 16 steps with stride 8, 3 series-wise tokens | [tokens-and-patching.md](../tokens-and-patching.md) |
| patching-512.png | One channel of 512 steps cut into 64 patches of 16 steps with stride 8, the last one reaching into the padding; a zoom on the first four patches | [tokens-and-patching.md](../tokens-and-patching.md) |
| token-cost.png | The number of tokens and of attention pairs against the look-back length, for point-wise tokens, patches and one token per channel (7 or 862 channels) | [tokens-and-patching.md](../tokens-and-patching.md) |
| model-lineage.png | A timeline of representative deep forecasting models, 2018 to 2024, one row per family | [forecasting-models.md](../forecasting-models.md) |
| dlinear-toy.png | A DLinear-style forecaster fitted on a synthetic hourly series: the window split into trend and remainder, and its 48-step forecast next to repeating the last value | [forecasting-models.md](../forecasting-models.md) |
| benchmark-bars.png | The average long-term forecasting error of 13 models in the TSLib benchmark, with the look-back fixed at 96 and searched, colored by family | [forecasting-models.md](../forecasting-models.md) |
