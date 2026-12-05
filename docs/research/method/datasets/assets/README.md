# Assets of the dataset docs

The figures of the dataset docs in the folder above, all drawn from the data by [make_figures.py](make_figures.py). The same script prints the measurements the docs report (`--numbers`). How to read the figures: [datasets README](../README.md#how-to-read-the-figures).

How to run it, from the repository root (matplotlib is in the project's dev dependencies):

```bash
uv run python docs/research/method/datasets/assets/make_figures.py                 # every figure
uv run python docs/research/method/datasets/assets/make_figures.py weather         # one dataset
uv run python docs/research/method/datasets/assets/make_figures.py weather --numbers
```

- **Data:** the Time-Series-Library's copy on Hugging Face at the revision pinned in the script. A missing file is downloaded into the git-ignored `outputs/datasets/raw/`, so the first run needs internet and about 1 GB of disk.
- **Names:** `<dataset>-<figure>.png`, the same two figures for every forecasting dataset: `target` and `features`.
- **SMD (Server Machine Dataset)** figures read its original per-machine files (OmniAnomaly repository, commit pinned in the script), since the copy concatenates the machines.
- **Anomaly detection datasets** (SWaT (Secure Water Treatment), PSM (Pooled Server Metrics), SMD) have no forecasting target, so their `features` figure covers the training and then the test file, with the labeled anomalies in red.

| Figure | What it shows | Shown in |
|---|---|---|
| ett-target.png | The oil temperature (the target) of both ETT (Electricity Transformer Temperature) transformers, hourly, per day its 5th to 95th percentile and mean; the Time-Series-Library's standard split shaded (the Informer paper's, not one chosen here) and the last four months, which it leaves unused, white; the 5th to 95th percentile and mean of each day | [ett.md](../ett.md) |
| ett-features.png | The six loads of both transformers, hourly, per day their 5th to 95th percentile and mean and the standard split | [ett.md](../ett.md) |
| weather-target.png | CO2 (carbon dioxide) concentration, the target, every 10 minutes, per day its 5th to 95th percentile and mean, and the standard split | [weather.md](../weather.md) |
| weather-features.png | The 20 input channels, every 10 minutes, per day their 5th to 95th percentile and mean and the standard split | [weather.md](../weather.md) |
| traffic-target.png | The target sensor's occupancy, hourly, per day its 5th to 95th percentile and mean, and the standard split | [traffic.md](../traffic.md) |
| traffic-features.png | All 861 input sensors summarized (per day, median and 10th to 90th percentile across sensors), then 8 of them (0, 120 … 840), with the standard split | [traffic.md](../traffic.md) |
| exchange-rate-target.png | The target rate by row number (the copy's dates are invented), per 30 rows its 5th to 95th percentile and mean and the standard split | [exchange-rate.md](../exchange-rate.md) |
| exchange-rate-features.png | The 7 input columns by row number, per 30 rows their 5th to 95th percentile and mean and the standard split | [exchange-rate.md](../exchange-rate.md) |
| swat-features.png | All 51 SWaT channels by row number, the training file then the test file (shaded orange), TSLib's validation part and the labeled anomalies shaded | [swat.md](../swat.md) |
| psm-features.png | All 25 PSM channels by minute, the training file then the test file (shaded orange), TSLib's validation part and the labeled anomalies shaded | [psm.md](../psm.md) |
| smd-features.png | SMD machine 1-1, all 38 channels by row, the training half then the test half, the labeled anomalies shaded | [smd.md](../smd.md) |
| smd-machines.png | Per SMD machine: the anomalous share of the test half, and the share of normal test rows outside the training range | [smd.md](../smd.md) |
