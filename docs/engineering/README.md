# Engineering docs

How this repository works: setting it up, running experiments, and making changes.

This folder is only about the machinery. What the research is about lives in [research/](../research/README.md).

## Reading order

New to the repository? Read in this order; the [contents](#contents) below say when to come back to each file.

1. [overview.md](overview.md): how the pieces fit together and why each exists.
2. [setup.md](setup.md): prepare your machine and your cluster account, once.
3. [running.md](running.md): run things day to day, locally and on the cluster.
4. [runs.md](runs.md): what a run is and what it records, to read and analyze results.
5. [pytorch.md](pytorch.md): the PyTorch pitfalls, before writing training, evaluation or merging code.
6. [cluster.md](cluster.md): the cluster's facts and rules, when you need one.
7. [decisions/](decisions/README.md) and [questions/](questions/README.md): why things are as they are, and what is still open.
8. [CONTRIBUTING.md](../../CONTRIBUTING.md): how a change gets in.

## Contents

| File | Concern | When you read it |
|---|---|---|
| [overview.md](overview.md) | A guided tour: how the pieces fit together, why each exists, and every file in the repository | first, to understand the repository; whenever a file's purpose is unclear |
| [setup.md](setup.md) | One-time setup of your machine and your cluster account. For the machine, Linux or WSL2 (Windows Subsystem for Linux): tools, git, SSH (Secure Shell), Python with uv, the GPU (graphics processing unit) | once per machine or account |
| [cluster.md](cluster.md) | Reference facts about the Unimore AImageLab-HPC (high-performance computing) cluster: access, partitions, GPUs, accounts, storage, rules | when you need a fact |
| [running.md](running.md) | Daily operation: running locally and on the cluster, debugging, getting results back | every working day |
| [runs.md](runs.md) | What a run is: concepts, experiment names, run ids, folder layout, what each record holds (`run.json`, `config.json`, metrics, curves), statuses, provenance | when reading or analyzing runs |
| [experiment-code.md](experiment-code.md) | How the experiment code is organized: shared functions, one program per kind of run, one file per experiment; what runs save; tests | before writing or changing experiment code |
| [conventions.md](conventions.md) | How the Python code is written: style, names, settings, randomness, tests | before writing or changing code |
| [compute-and-storage.md](compute-and-storage.md) | How much GPU time and disk space the experiments should need, and how it was estimated | before launching many runs |
| [pytorch.md](pytorch.md) | PyTorch pitfalls that can silently corrupt training, evaluation or model merging, each verified, with what to do in code | before writing or reviewing training, evaluation or merging code |
| [assets/](assets/README.md) | The diagrams shown in these docs (Mermaid sources and rendered images), and how Mermaid diagrams work everywhere in the repository | when changing a diagram |
| [decisions/](decisions/README.md) | Engineering decisions (`ED-NNNN`): template, rules, index | before changing how things work |
| [questions/](questions/README.md) | Open engineering questions (`EQ-NNNN`): template, rules, index. The goal is zero: answered questions become decisions or docs | when something isn't decided yet |

How to change the repository (git, checks, commit messages) is in the root [CONTRIBUTING.md](../../CONTRIBUTING.md).

## Planned

Written when first needed:

- **learning-log.md:** one entry per implementation step: concept, code, gotchas.
