# Assets of the time-series drift docs

The figures shown in the drift docs of this folder, all drawn by [make_figures.py](make_figures.py) (how to run it: [the knowledge README](../../../README.md#figures)). They are synthetic and illustrative, drawn from simple formulas with a fixed random seed; the forecasters in them are real, small models fitted on those series.

| Figure | What it shows | Shown in |
|---|---|---|
| what-changes.png | Four hourly series (stationary; trend and seasonality; a level shift; a new rhythm) and the error of a linear forecaster fitted on the first 15 days: low throughout for the first two, much higher after the change for the last two | [drift-in-time-series.md](../drift-in-time-series.md) |
| temporal-vs-concept.png | A driver x and a target y: under temporal shift the values move but y against x stays on one line; under concept drift the values stay but the line turns | [drift-in-time-series.md](../drift-in-time-series.md) |
| window-normalization.png | A nearest-neighbor forecaster with and without per-window normalization, on data like its training data, after a temporal shift and after a concept drift | [drift-in-time-series.md](../drift-in-time-series.md) |
