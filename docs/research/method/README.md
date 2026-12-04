# Method

Everything specific to this work: what we ask, what we decided, how we test it, and what we found.

- The general concepts it relies on are in [knowledge/](../knowledge/README.md);
- what other people published is in [literature/](../literature/README.md).

**Status:** planned. Each part is created when it's first needed, with its own README holding its template and index.

| Part | What it will hold |
|---|---|
| Protocol | How every experiment is run and judged: data use per dataset, splits, the strategies compared, selection rules, when a difference is real |
| Datasets | One doc per dataset the protocol uses: what it measures, its size, channels and sampling, its labels, its known issues, where to get it and how it is checked. Its source paper gets a [literature](../literature/README.md) note first; the ETT (Electricity Transformer Temperature), PSM (Pooled Server Metrics) and SMD (Server Machine Dataset) papers are not in the bibliography yet |
| Experiments | One doc per experiment, `e<NNNN>-<slug>` ([ED-0032](../../engineering/decisions/ED-0032-experiment-ids.md)): its question, setup, runs and results |
| Findings | What the experiments support, each claim linked to the runs behind it |
