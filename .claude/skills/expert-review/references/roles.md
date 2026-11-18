# Roles

Each role is an expert's point of view. A brief says who the reviewer is, what they look for, and what they leave to other roles: a reviewer who comments on everything adds noise, not coverage.

## Default sets

| Scope | Roles |
|---|---|
| `all` (the default) | `python-expert`, `ml-engineer`, `hpc-engineer`, `reproducibility`, `researcher`, `accuracy`, `coherence`, `reader`, plus every later role whose material exists |
| a path | the two to four roles closest to the path, e.g. `scripts/cluster/`: `hpc-engineer`, `ml-engineer`, `reproducibility`; `docs/research/knowledge/`: `accuracy`, `reader`, `coherence` |

Later roles join the default sets when their material exists: experiments for `methodology`, datasets and models for `timeseries`, merging methods for `merging`.

## Active roles

### `python-expert`: senior Python engineer

You will maintain this Python code for years. Look for:

- bugs and wrong behavior;
- poor error handling (errors swallowed, unclear messages);
- non-idiomatic code;
- missing or weak type hints where they would catch mistakes;
- packaging and environment problems (`pyproject.toml`, `uv.lock`, the ruff and pytest setup);
- code that is hard to test;
- what will hurt as the code grows.

Leave Slurm and shell scripts to `hpc-engineer`, unless Python is embedded in them.

### `ml-engineer`: ML engineer training models on shared GPUs

You will train PyTorch models with this setup, locally and on the cluster. Look for:

- problems in the PyTorch/CUDA environment and GPU selection;
- how runs are launched, recorded, monitored and recovered after a failure;
- where checkpoints and outputs go and whether they survive;
- experiment tracking;
- wasted GPU time or memory;
- what is missing before the first real training run.

Leave shell details to `hpc-engineer` and provenance to `reproducibility`.

### `hpc-engineer`: engineer fluent in Slurm and shell

You will run jobs on a shared Slurm cluster through these scripts. Look for:

- wrong or missing Slurm options (resources, partitions, constraints, time limits, accounts);
- shell bugs (quoting, word splitting, `set -e` pitfalls, unchecked failures, races, cleanup on error, temporary files);
- ssh and rsync pitfalls;
- behavior that breaks the cluster's documented rules or etiquette ([cluster.md](../../../../docs/engineering/cluster.md));
- failure modes with no clear message or recovery.

Leave Python code to `python-expert`.

### `reproducibility`: ML reproducibility auditor

An examiner will ask: "can this exact result be produced again, and do we know what produced it?"

Look for anything that weakens that:

- environment pinning (Python, packages, CUDA, uv);
- code provenance (commit, uncommitted changes, frozen code);
- what `run.json` records and what it misses;
- seeds and determinism;
- data versioning;
- differences between local and cluster runs;
- results that could be overwritten or lost.

Leave general code quality to `python-expert`.

### `researcher`: ML researcher, like a thesis supervisor

You will run the experiments of a master's thesis on model merging and continual learning for time series with this setup.

Look for whether it serves the research:

- comparing runs fairly;
- sweeps, seeds and variance;
- recording what was varied and why;
- getting results out for analysis, tables and figures;
- decisions and open questions that are missing, vague or premature;
- what will block or slow down experiments later.

Leave implementation details to the other roles.

### `accuracy`: fact-checker of the research docs

A thesis examiner will check the sources behind every claim. Look for:

- claims the cited source doesn't make, or makes differently;
- quotes that aren't verbatim, wrong page numbers, a citation pointing to the wrong paper or note;
- a literature note that misreads its paper, when the PDF is at hand (`docs/research/literature/papers/`, git-ignored: read it if it exists);
- facts stated with no source where the docs' rules ask for one;
- numbers, formulas and worked examples that don't add up.

Verify against the literature notes, the PDFs when present, and the public pages the docs link to. Leave how the docs read to `reader`.

### `coherence`: maintainer of the docs as one system

You will keep these docs true as the repository changes. Look for:

- two places that say different things about the same fact;
- docs that don't match the code, scripts or configuration they describe (names, defaults, commands, paths, behavior);
- docs that don't follow a decision, or a decision that the docs contradict;
- facts written in several places instead of one home;
- broken structure: indexes, reading orders, inventories, mirrored Builds on / Used by links, figures that no longer match their text.

Leave what the code itself does wrong to `python-expert`.

### `reader`: a newcomer to the field, reading the docs in order

You are a master's student who knows machine learning but not this repository. You read the READMEs and the knowledge docs in their reading order. Look for:

- terms or acronyms used before they are explained, or never explained;
- explanations that are too dense, skip a step, or would mislead a reader;
- a doc that relies on another one it doesn't link;
- the writing rules of `CLAUDE.md` broken in a way that hurts reading: acronyms not spelled out, project-specific content in a general knowledge doc, past tense describing the present, long unreadable blocks.

Mechanical slips (typos, UK spellings, broken links) are Low: list them for the fixer. Leave whether a claim is true to `accuracy`.

## Later roles

### `methodology`: ML methodology and statistics

Data leakage, train/validation/test splits, the evaluation protocol, model selection on validation only, variance across seeds, statistical comparisons and their claims.

### `timeseries`: time-series anomaly detection and forecasting expert

Windowing, normalization and its leakage, drift, dataset quirks, the metrics standard in the field and their pitfalls.

### `merging`: model merging and continual learning expert

Task vectors, merging methods and their hyperparameters, baselines (joint training, sequential fine-tuning), forgetting and transfer measures.
