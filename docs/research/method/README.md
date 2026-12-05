# Method

Everything specific to this work: what we ask, what we decided, how we test it, and what we found.

- The general concepts it relies on are in [knowledge/](../knowledge/README.md);
- what other people published is in [literature/](../literature/README.md).

**Status:** the datasets part is written; the others are planned. Each part is created when it's first needed, with its own README holding its template and index.

| Part | What it will hold |
|---|---|
| [Research questions](research-questions.md) | The setting this thesis studies, its main question, and the sub-questions that lead to the answer |
| Protocol | How every experiment is run and judged: data use per dataset, splits, the strategies compared, selection rules, when a difference is real |
| [Datasets](datasets/README.md) | One doc per candidate dataset: what it measures, its size, channels and sampling, its labels, its known issues, where to get it and how it is checked; the protocol says which ones it uses. A dataset's source paper gets a [literature](../literature/README.md) note first |
| Experiments | One doc per experiment, `e<NNNN>-<slug>` ([ED-0032](../../engineering/decisions/ED-0032-experiment-ids.md)): its question, setup, runs and results |
| Findings | What the experiments support, each claim linked to the runs behind it |
