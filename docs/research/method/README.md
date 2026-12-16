# Method

Everything specific to this work: what we ask, what we decided, how we test it, and what we found.

- The general concepts it relies on are in [knowledge/](../knowledge/README.md);
- what other people published is in [literature/](../literature/README.md).

**Status:** the research questions, scenarios, models, update methods, experiment plan, the flow of the experiments, datasets, the Time-Series-Library notes and the protocol are written; the first experiment's doc is ready; the other experiments and the findings are planned. Each part is created when it's first needed.

| Part | What it holds |
|---|---|
| [Research questions](research-questions.md) | The setting this thesis studies, its main question, and the sub-questions that lead to the answer |
| [Scenarios](scenarios.md) | The deployments the results are judged in: what each plant can do, what it is judged on, the methods it allows and its datasets |
| [Models](models.md) | The two architectures, the masked autoencoder and TimesNet, and how each forecasts and detects anomalies |
| [Update methods](update-methods.md) | The ways of updating the model that are compared, their forms, and what each needs |
| [Raw data against task vectors](data-against-task-vectors.md) | How much space each takes, and why saving storage isn't an argument for task arithmetic here |
| [Experiment plan](experiment-plan.md) | Which experiment answers which sub-question, what each measures, the analyses of the task vectors, and the order the experiments run in |
| [How experiments run](how-experiments-run.md) | The five kinds of run, what each reuses from the others, what is scored, and how every scenario and experiment is covered |
| [Time-Series-Library](time-series-library.md) | What we take from the Time-Series-Library, the problems found in its evaluation and dataset handling, and how we work around them |
| [Protocol](protocol/README.md) | How every experiment is run and judged: the split, segment sizes, scaling, rolling origin, windows, training, metrics, and when a difference is real |
| [Datasets](datasets/README.md) | One doc per dataset: what it measures, its size, channels and sampling, its labels, its known issues, where to get it and how it is checked; the scenarios say which ones are used where. A dataset's source paper gets a [literature](../literature/README.md) note first |
| [Experiments](experiments/README.md) | One doc per experiment, `e<NNNN>-<slug>` ([ED-0032](../../engineering/decisions/ED-0032-experiment-ids.md)): its question, setup, runs and results |
| Findings | What the experiments support, each claim linked to the runs behind it |
