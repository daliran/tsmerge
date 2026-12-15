# Assets of the protocol docs

The figures of the protocol docs in the folder above, all drawn by [make_figures.py](make_figures.py). They are schematic: the proportions are illustrative, not those of a dataset.

How to redraw them, from the repository root (matplotlib is in the project's dev dependencies):

```bash
uv run python docs/research/method/protocol/assets/make_figures.py
```

| Figure | What it shows | Shown in |
|---|---|---|
| segmented-split.png | Three ways to split one series in time order: the benchmark's single split; the segmented split (a base segment, three task segments each ending in a held-out validation tail, a test block); the same with a test tail per segment | [segmented-split.md](../segmented-split.md) |
| scaling.png | One channel whose level rises at every data dump, scaled three ways: on all segments, on the base segment only, on each segment | [scaling.md](../scaling.md) |
| rolling-origin.png | Three runs of the segmented split, each on a window of the same length ending at 100%, 90% and 80% of the series | [rolling-origin.md](../rolling-origin.md) |
| comparing.png | Two comparisons of methods A and B on five paired seeds: A wins 5 of 5 pairs, and A wins 3 of 5 although its mean is lower | [comparing.md](../comparing.md) |
| windows.png | One data dump with a training window inside the training part, and an evaluation window whose predicted steps lie in the test tail while its input reaches back before it | [windows.md](../windows.md) |
