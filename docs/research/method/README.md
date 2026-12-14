# Method

Everything specific to this work: what we ask, what we decided, how we test it, and what we found.

- The general concepts it relies on are in [knowledge/](../knowledge/README.md);
- what other people published is in [literature/](../literature/README.md).

**Status:** the research questions, scenarios, update methods, datasets, the Time-Series-Library notes and the protocol's data handling are written; the rest of the protocol (metrics, window size), the experiments and the findings are planned. Each part is created when it's first needed.

| Part | What it holds |
|---|---|
| [Research questions](research-questions.md) | The setting this thesis studies, its main question, and the sub-questions that lead to the answer |
| [Scenarios](scenarios.md) | The deployments the results are judged in: what each plant can do, what it is judged on, the methods it allows and its datasets |
| [Update methods](update-methods.md) | The ways of updating the model that are compared, their forms, and what each needs |
| [Time-Series-Library](time-series-library.md) | What we take from the Time-Series-Library, the problems found in its evaluation and dataset handling, and how we work around them |
| [Protocol](protocol/README.md) | How every experiment is run and judged: the split, the segment sizes, scaling, the rolling origin; later the metrics and when a difference is real |
| [Datasets](datasets/README.md) | One doc per candidate dataset: what it measures, its size, channels and sampling, its labels, its known issues, where to get it and how it is checked; the protocol says which ones it uses. A dataset's source paper gets a [literature](../literature/README.md) note first |
| Experiments | One doc per experiment, `e<NNNN>-<slug>` ([ED-0032](../../engineering/decisions/ED-0032-experiment-ids.md)): its question, setup, runs and results |
| Findings | What the experiments support, each claim linked to the runs behind it |
