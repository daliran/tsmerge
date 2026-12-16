# Code copied from the Time-Series-Library

The TimesNet model, as its authors released it. Why it is copied, and kept apart from the experiment code: [ED-0039](../../docs/engineering/decisions/ED-0039-timesnet-code.md).

- **Source:** [thuml/Time-Series-Library](https://github.com/thuml/Time-Series-Library) at commit `4e938a17`, the one the research docs cite ([thuml2026time](../../docs/research/literature/thuml2026time.md)).
- **License:** MIT (Massachusetts Institute of Technology), in [LICENSE](LICENSE), kept as released.

| File | What it holds |
|---|---|
| [models/TimesNet.py](models/TimesNet.py) | the model |
| [layers/Embed.py](layers/Embed.py) | the input embedding |
| [layers/Conv_Blocks.py](layers/Conv_Blocks.py) | the two-dimensional convolution block |

## What differs from the source

Only the two import lines of `models/TimesNet.py`, which start with `..layers` instead of `layers`, so that Python finds the files in this folder.

## Rules

- **Don't edit these files.** Whatever this work needs to adapt goes in `tsmerge/`.
- **Our formatting and lint checks skip them,** so they stay comparable with the source.

```python
from third_party.time_series_library.models.TimesNet import Model
```
