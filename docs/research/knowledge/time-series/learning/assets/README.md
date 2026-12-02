# Assets of the time-series learning docs

The figures shown in the learning docs of this folder, all drawn by [make_figures.py](make_figures.py) (how to run it: [the knowledge README](../../../README.md#figures)). They are synthetic and illustrative, drawn from simple formulas with a fixed random seed; the forecasters in them are real, small linear models fitted on those series.

| Figure | What it shows | Shown in |
|---|---|---|
| settings.png | Three ways a series becomes a continual-learning problem: one series cut into consecutive periods, several series one after another, a stream learned step by step | [continual-learning-in-time-series.md](../continual-learning-in-time-series.md) |
| regimes-transfer.png | A series in regimes A, B, A, C learned one period at a time by sequential fine-tuning, replay and joint training, with the transfer matrix of mean squared error for each | [continual-learning-in-time-series.md](../continual-learning-in-time-series.md) |
| three-questions.png | The same three runs scored on a final test block, prequentially, and on every period (the transfer matrix's last row): the ranking changes | [continual-learning-in-time-series.md](../continual-learning-in-time-series.md) |
| chunk-normalization.png | Chunks scaled with the first chunk's statistics drifting out of the range seen in training; windows that cross a chunk boundary | [continual-learning-in-time-series.md](../continual-learning-in-time-series.md) |
