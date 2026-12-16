# How the repository works: a guided tour

What this repository's machinery does, why each piece exists, and where to read more. Read it top to bottom once; afterwards, the [inventory](#every-file-in-the-repository) at the end says what any file is for.

- **This page is a map, not the reference:** each part links to the doc that holds the details, and to the decision (`ED-NNNN`) that explains why.
- Nothing here is about the research itself: that lives in the [research area](../research/README.md).

![The repository's folders, what each holds, and where to start reading](../assets/repository-map.png)

*Source: [../assets/repository-map.mmd](../assets/repository-map.mmd)*

## 1. The idea: your machine is the source of truth

- You write code, commit and keep results **on your machine**. The Unimore cluster only computes.
- Every run, local or on the cluster, gets **its own folder with a full record**: what code ran (commit plus uncommitted changes), with which settings, on which machine, and how it ended.
- Every choice that shapes the setup is a **decision** with its reasons; every fact you need day to day is in a **doc**.

Why: results must be traceable months later, by you and by examiners; cluster storage isn't backed up and disappears when the account ends ([ED-0003](decisions/ED-0003-runs-and-jobs.md), [ED-0025](decisions/ED-0025-run-safety.md)).

## 2. The environment: the same Python everywhere

| Piece | What it does | Why |
|---|---|---|
| **uv** | Installs Python and every package, locally and on the cluster | One tool, one lockfile: identical environments on every machine ([ED-0001](decisions/ED-0001-python-and-pytorch.md)) |
| `pyproject.toml` | Lists the dependencies (PyTorch 2.14.1 for CUDA (Compute Unified Device Architecture) 12.6, numpy; pytest and ruff for development) and the tools' settings | The single place where dependencies are chosen |
| `uv.lock` | Pins the exact version of every package | Reproducibility: the same lockfile gives the same environment |
| `.python-version` | Pins Python 3.12.16 | Not just "3.12": every machine runs the identical build |

- Locally the environment is `.venv/` (`uv sync`); on the cluster it's built by `setup_remote.sh` ([section 4](#4-running-on-the-cluster)).
- **Why CUDA 12.6:** the newest PyTorch build the cluster's drivers (535) support.
  - It covers 72 of the cluster's 87 GPUs (graphics processing units).
  - Blackwell GPUs can't run it, so they're always excluded ([ED-0001](decisions/ED-0001-python-and-pytorch.md), [ED-0004](decisions/ED-0004-gpu-allow-list.md)).

Reference: [setup.md](setup.md#4-python-with-uv).

## 3. The experiment code and local runs

| Piece | What it does | Why |
|---|---|---|
| [`tsmerge/`](../../tsmerge/README.md) | The experiment code, run as `python -m tsmerge.<module>`, **not installed** | Each run imports exactly its own frozen copy of the code ([ED-0030](decisions/ED-0030-experiment-code.md)) |
| `tsmerge/run.py` | The helper every experiment uses: folders, device, seeds, numeric settings, and the records (`config.json`, `metrics.json`, `history.jsonl`) | Every experiment writes the same records, in the same formats ([ED-0009](decisions/ED-0009-run-records.md), [ED-0026](decisions/ED-0026-results-format.md), [ED-0033](decisions/ED-0033-training-curves.md)) |
| `tsmerge/hello.py` | The smallest complete experiment: fits a linear model, with every step a real one takes | The template for new experiments, and the smoke test of a new setup |
| `scripts/run_local.sh` | Runs a command as a **recorded local run**: run folder in `outputs/runs/`, `run.json`, provenance, `output.log`, end status | Local results are as traceable as cluster ones ([ED-0029](decisions/ED-0029-local-runs.md)) |

- A recorded local run executes from a **frozen copy** of the code, deleted at the end, so you can keep editing while it runs.
- A quick try (`uv run python -m tsmerge.<module>`) or a debugger session isn't recorded: its outputs go to `outputs/scratch/`.
- **How the code of the experiments is organized:** [experiment-code.md](experiment-code.md).
- **Before writing training, evaluation or merging code:** [pytorch.md](pytorch.md), the PyTorch pitfalls that can silently corrupt results, each with what to do in code.

![A recorded local run, step by step](assets/local-run.png)

*Source: [assets/local-run.mmd](assets/local-run.mmd)*

Reference: [running.md](running.md#running-locally).

## 4. Running on the cluster

![Your machine and the cluster: where code, environments, runs and data live](assets/machines-and-storage.png)

*Source: [assets/machines-and-storage.mmd](assets/machines-and-storage.mmd)*

**The cycle:** `submit.sh` sends a run, `status.sh` and `logs.sh` follow it, `pull.sh` brings its results back into `outputs/runs/`.

- `submit.sh` freezes the code, records the run and its provenance, and submits one job with every Slurm option preset in `defaults.sh` ([ED-0010](decisions/ED-0010-safe-submissions.md), [ED-0013](decisions/ED-0013-default-job-resources.md)).
- Every job runs `job.sbatch`, which checks the environment and the GPU, runs the command and **always records how the run ended** ([ED-0006](decisions/ED-0006-run-endings.md)).
- The cluster's environment is built from `uv.lock` by `setup_remote.sh`, as a Slurm step, never as heavy work on the shared login node ([ED-0008](decisions/ED-0008-environment-integrity.md)).
- Cluster storage isn't backed up, so runs come home with `pull.sh` ([ED-0025](decisions/ED-0025-run-safety.md)).
- What each script and file does: [scripts/cluster/README.md](../../scripts/cluster/README.md).

- **Before using the cluster each session:** `scripts/start-session.sh` unlocks your SSH (Secure Shell) keys and the cluster connection.
  - What it does and when: [scripts/README.md](../../scripts/README.md#start-sessionsh); why: [ED-0015](decisions/ED-0015-session-unlock.md).
- **Personal values** (account, paths, keys) live in the git-ignored `.env`; its template is `.env.example` ([ED-0014](decisions/ED-0014-personal-values.md)).
- **Lessons the cluster taught us** are in [cluster.md](cluster.md#observed-behavior): the 24 GB rule, no requeueing, the unreachable data node, the login nodes' old driver; and [keeping the home lean](cluster.md#keeping-the-home-lean).

![One cluster run, from submit.sh to the pulled results](assets/cluster-run.png)

*Source: [assets/cluster-run.mmd](assets/cluster-run.mmd)*

Reference: [running.md](running.md#running-on-the-cluster), [scripts/cluster/README.md](../../scripts/cluster/README.md).

## 5. What a run records

Every run folder, local or cluster, holds the same files ([runs.md](runs.md)):

| File | Written by | Holds |
|---|---|---|
| `run.json` | the launcher and the job | what ran, where, with which Slurm options, how it ended |
| `config.json` | the experiment code | every setting, seeds, datasets, numeric settings |
| `results/metrics.json` | the experiment code | the final values, one record each |
| `results/history.jsonl` | the experiment code | the curves, one line per value during training |
| `provenance/` | the launcher | uncommitted changes, so the exact code can be rebuilt |
| `output.log` | the launcher | everything the command printed |

![The statuses a run goes through](assets/run-statuses.png)

*Source: [assets/run-statuses.mmd](assets/run-statuses.mmd)*

Experiments are named `e<NNNN>-<slug>`, e.g. `e0001-references-and-headroom` ([ED-0032](decisions/ED-0032-experiment-ids.md)).

## 6. Quality gates: what keeps the repository clean

| Piece | What it does | Why |
|---|---|---|
| `scripts/check.sh` | Runs every check a commit must pass ([CONTRIBUTING.md](../../CONTRIBUTING.md#checks-before-committing)) | One list of checks, used by people, hooks and agents ([ED-0012](decisions/ED-0012-code-checks.md)) |
| `.githooks/pre-commit` | Runs `check.sh` on every commit | No commit skips the checks |
| `.githooks/commit-msg` | Rejects messages that aren't Conventional Commits | A readable history |
| `.shellcheckrc` | ShellCheck's options, shared by `check.sh` and the editor | Both check scripts the same way |
| [`tests/`](../../tests/README.md) | The tests of the scripts and the helper | Behavior that matters (run endings, the guard, GPU rules) can't silently break |
| `.gitignore`, `.gitattributes` | What git never stores; line endings (LF, line feed) and binary files | No personal data, outputs or datasets in git; scripts that run on Linux |

- People run every git command; AI (artificial intelligence) agents only propose commits ([ED-0017](decisions/ED-0017-git-by-people.md)).
- Committed files hold no personal data and no references to earlier implementations ([ED-0018](decisions/ED-0018-self-contained-repository.md)).

Reference: [CONTRIBUTING.md](../../CONTRIBUTING.md).

## 7. The editor

`.vscode/` holds shared settings, tasks and debug configurations: run, submit, pull and debug from the editor, with the same Ruff and ShellCheck as the checks ([ED-0031](decisions/ED-0031-vs-code.md)).

Setting it up: [setup.md](setup.md#9-vs-code); using it: [running.md](running.md#from-vs-code).

## 8. The knowledge system: decisions, questions, diagrams

- **Decisions** (`ED-NNNN`, [decisions/](decisions/README.md)): why things are the way they are, with the options considered and when to revisit. Updated in place when new information emerges.
- **Questions** (`EQ-NNNN`, [questions/](questions/README.md)): what isn't known or decided yet. The goal is zero: answered questions become decisions or docs, and their files are deleted.
- **Diagrams and other pictures** live in an `assets/` folder beside the docs that show them ([docs/README.md](../README.md#assets); diagrams: [assets/README.md](assets/README.md)).
  - Mermaid sources rendered to PNG with Docker.
  - A check fails when an image is out of date with its source ([ED-0028](decisions/ED-0028-diagrams.md)).
- **Docs are the reference; decisions explain why.** Operational facts always live in a doc ([ED-0016](decisions/ED-0016-engineering-docs.md)).

![How a question becomes a decision](assets/questions-and-decisions.png)

*Source: [assets/questions-and-decisions.mmd](assets/questions-and-decisions.mmd)*

## 9. AI agent tooling

- `CLAUDE.md`: the rules AI agents follow in this repository.
- `.claude/`: three skills (commit plans; expert reviews by a panel of independent reviewers, with a fixer for mechanical slips; docs consolidation, which makes the docs consistent and compact), their agents, and a guard hook that keeps the skills' agents off the cluster and within the files each may write ([ED-0011](decisions/ED-0011-expert-review-guard.md), [ED-0019](decisions/ED-0019-expert-reviews.md), [ED-0038](decisions/ED-0038-docs-consolidation.md)).
  - Details: [.claude/README.md](../../.claude/README.md).

## 10. The research: literature, knowledge, method

The research lives in `docs/research/`: paper notes and the bibliography, general theory, this work's method, and the research decisions and questions; the PDFs stay local ([section 11](#11-on-your-machine-only-git-ignored)).

How the docs are organized: [docs/README.md](../README.md); the research area: [docs/research/README.md](../research/README.md).

## 11. On your machine only (git-ignored)

| Path | Holds |
|---|---|
| `outputs/runs/` | local runs and pulled cluster runs |
| `outputs/scratch/` | outputs of quick tries and debug sessions, overwritten each time |
| `outputs/jobs.log` | one line per submitted cluster job: job id, run id, experiment, date, command |
| `outputs/expert-reviews/` | expert-review reports ([.claude/README.md](../../.claude/README.md)) |
| `outputs/docs-consolidations/` | docs-consolidation runs: plan, changes, check |
| `outputs/agent-guard.log` | the agent guard's log: every call of the skills' agents, allowed or blocked |
| `outputs/pages/` | papers' pages rendered as images, for their notes ([literature README](../research/literature/README.md)) |
| `data/` | datasets ([ED-0020](decisions/ED-0020-dataset-location.md)) |
| `docs/research/literature/papers/` | the papers' PDFs, named by bibkey ([RD-0001](../research/decisions/RD-0001-literature.md)) |
| `.env` | your personal values |
| `.venv/` | the Python environment |
| `CLAUDE.local.md` | personal context for AI agents |

Back up `outputs/` regularly: it exists nowhere else ([running.md](running.md#safety-net)).

## Every file in the repository

Every file in the repository, with what it's for, unless it is Markdown (`.md`, indexed by its folder's README) or sits in an `assets/` folder (listed in that folder's README). A test (`tests/test_inventory.py`) checks it, so this list stays complete.

### Root

| File | What it's for |
|---|---|
| `README.md`, `CLAUDE.md`, `CONTRIBUTING.md` | where to start; rules for AI agents; how changes get in |
| `pyproject.toml` | dependencies and tool settings (pytest, ruff) |
| `uv.lock` | exact package versions |
| `.python-version` | the exact Python version |
| `.env.example` | template of the personal values in `.env` |
| `.gitignore` | what git never stores |
| `.gitattributes` | line endings and binary files |
| `.shellcheckrc` | ShellCheck options |

### `tsmerge/`: experiment code

| File | What it's for |
|---|---|
| `tsmerge/__init__.py` | marks the package; nothing else |
| `tsmerge/run.py` | the run helper: folders, device, seeds, numerics, records |
| `tsmerge/hello.py` | the template experiment and smoke test |
| `tsmerge/datasets.py` | downloads the datasets and checks their files |
| `tsmerge/datasets.sha256` | the checksum every dataset file must have |

### `third_party/`: code copied from outside

Kept as released, apart from our code ([ED-0039](decisions/ED-0039-timesnet-code.md)).

| File | What it is |
|---|---|
| `third_party/time_series_library/LICENSE` | the Time-Series-Library's MIT (Massachusetts Institute of Technology) license |
| `third_party/time_series_library/models/TimesNet.py` | the TimesNet model |
| `third_party/time_series_library/layers/Embed.py` | its input embedding |
| `third_party/time_series_library/layers/Conv_Blocks.py` | its two-dimensional convolution block |

### `scripts/`: running and checking

| File | What it's for |
|---|---|
| `scripts/run_local.sh` | a recorded local run |
| `scripts/check.sh` | every check a commit must pass |
| `scripts/render_diagrams.sh` | renders the diagrams (`--check`: only checks them) |
| `scripts/render_pages.sh` | renders a paper's pages to images, for its distillation note |
| `scripts/runs_summary.py` | status, duration, time-limit use and cost of the runs in `outputs/runs/` |
| `scripts/start-session.sh` | unlocks SSH keys and the cluster connection once per session |
| `scripts/env.sh` | reads one value from `.env` (`env_value`) |
| `scripts/cluster/setup_remote.sh` | builds the cluster environment |
| `scripts/cluster/submit.sh` | submits one run |
| `scripts/cluster/job.sbatch` | the job every run executes |
| `scripts/cluster/status.sh` | your queue, or one job |
| `scripts/cluster/logs.sh` | the end of a job's output |
| `scripts/cluster/pull.sh` | copies runs back |
| `scripts/cluster/defaults.sh` | every Slurm setting |
| `scripts/cluster/common.sh` | helpers shared by the scripts, both launchers included |
| `scripts/cluster/run_info.py` | writes `run.json`: how a run was launched, where and how it ran and ended |
| `scripts/cluster/check_gpu.py` | stops a job on an unsupported GPU |

### `tests/`

| File | What it's for |
|---|---|
| `tests/test_timesnet_copy.py` | the copied TimesNet builds and runs for both tasks |
| `tests/test_datasets.py` | changed files and broken downloads are refused |
| `tests/test_run_helper.py` | the records `tsmerge/run.py` writes |
| `tests/test_hello.py` | the template experiment's options, and a one-step run |
| `tests/test_run_local.py` | recorded local runs: completed, failed, canceled, frozen code, provenance |
| `tests/test_run_info.py` | the launch fields and the end status `run_info.py` records |
| `tests/test_common_sh.py` | the cluster helpers that need no cluster: the launchers' shared steps, pull targets, the patch of changes, the GPU list |
| `tests/test_env_sh.py` | reading one value from `.env` |
| `tests/test_runs_summary.py` | Slurm time limits and costs in the runs summary |
| `tests/test_check_gpu.py` | which GPUs the PyTorch build supports |
| `tests/test_git_hooks.py` | which commit messages the commit-msg hook accepts |
| `tests/test_script_arguments.py` | the render scripts refuse wrong arguments; the renderer's pinned pillow |
| `tests/test_agent_guard.py` | what the agent guard blocks and allows |
| `tests/test_inventory.py` | every file is listed on this page, and every listed file exists |

### Configuration folders

| File | What it's for |
|---|---|
| `.githooks/pre-commit` | runs the checks before each commit |
| `.githooks/commit-msg` | enforces Conventional Commits |
| `.vscode/settings.json` | interpreter, Ruff, ShellCheck, tests, line endings |
| `.vscode/tasks.json` | run, submit, pull, check, … from the editor |
| `.vscode/launch.json` | the two debug configurations |
| `.vscode/extensions.json` | recommended (and unwanted) extensions |
| `.claude/settings.json` | registers the agent guard hook |
| `.claude/hooks/agent_guard.py` | the agent guard: keeps the skills' agents off the cluster and within what each may write |
| `.claude/skills/expert-review/scripts/check_hygiene.py` | review check: personal data, secrets, links, ids, US English |
| `.claude/skills/expert-review/scripts/check_citations.py` | review check: every finding's quoted line exists |
| `.claude/skills/expert-review/scripts/save_report.py` | saves the aggregator's report to its file |

### Research

| File | What it's for |
|---|---|
| `docs/research/literature/references.bib` | the bibliography of the papers the project reads |
