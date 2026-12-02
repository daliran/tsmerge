# Assets of the time-series evaluation docs

The figures shown in the time-series evaluation docs of this folder, all drawn by [make_figures.py](make_figures.py) (how to run it: [the knowledge README](../../../README.md#figures)). They are synthetic and illustrative; the numbers in them are computed by the script, not placed by hand.

| Figure | What it shows | Shown in |
|---|---|---|
| forecast-rolling-windows.png | A series split by time into training, validation and test parts, and the test windows (look-back, then horizon) sliding one step at a time through the test period | [forecast-evaluation.md](../forecast-evaluation.md) |
| forecast-error-horizon.png | A toy linear forecaster (96 steps in, 720 out) on a standardized synthetic series: its squared error per step ahead, the MSE (mean squared error) for horizons 96, 192, 336 and 720, and one test window | [forecast-evaluation.md](../forecast-evaluation.md) |
| pa-example.png | The worked example of point adjustment: 20 steps, two anomalous stretches, three flags, before and after adjustment, with F1 0.31 and 0.95 | [point-adjustment.md](../point-adjustment.md) |
| pa-random.png | F1 of random scores with and without point adjustment, as the threshold sweeps, for stretches of 10, 100 and 1,000 steps | [point-adjustment.md](../point-adjustment.md) |
| vus-buffer.png | The buffered label of the worked example (buffer length 4), and a toy series with two stretches, their buffers and two detectors, one on time and one 12 steps early | [vus.md](../vus.md) |
| vus-by-buffer.png | The area under the precision-recall curve and under the ROC (receiver operating characteristic) curve, computed with a buffer (range-AUC-PR and range-AUC-ROC), of the two detectors for buffer lengths 0 to 40, with their averages, VUS-PR and VUS-ROC (volume under the surface) | [vus.md](../vus.md) |
