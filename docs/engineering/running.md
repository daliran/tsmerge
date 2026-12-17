# Running: locally and on the cluster

How to run things day to day: on your machine, and on the Unimore cluster.

- One-time preparation (your machine, your cluster account): [setup.md](setup.md).
- Facts and rules of the cluster itself: [cluster.md](cluster.md).
- Every option and file of the cluster scripts: [scripts/cluster/README.md](../../scripts/cluster/README.md).

## The model: local first

**Your machine is the source of truth; the cluster only computes.**

- You edit, commit and keep results locally.
- **Code changes only locally**, never on the cluster, even while debugging there.
- Each cluster run gets a **frozen copy** of the code it was submitted with, so you can keep editing, or submit other versions, while it waits in the queue.
- Results come back to your machine with `pull.sh`. Cluster storage is not backed up, and is deleted when access ends ([cluster.md](cluster.md#storage)).

![Your machine and the cluster: where code, environments, runs and data live, and which script moves them](assets/machines-and-storage.png)

*Source: [assets/machines-and-storage.mmd](assets/machines-and-storage.mmd)*

- **`outputs/`** (git-ignored) holds everything generated on your machine, and nothing else: runs, quick tries, job records, review reports. What each of its paths holds, with every other git-ignored path: [overview.md](overview.md#11-on-your-machine-only-git-ignored).

The run folder layout, and what each run records: [runs.md](runs.md).

## Start each session

Unlock your SSH (Secure Shell) keys and the cluster connection with `scripts/start-session.sh` before pushing or using the cluster.

What it does and when to rerun it: [scripts/README.md](../../scripts/README.md#start-sessionsh).

## Running locally

Experiment code lives in the [`tsmerge/`](../../tsmerge/README.md) package and runs as a module, `python -m tsmerge.<module>`, always from the repository root ([ED-0030](decisions/ED-0030-experiment-code.md)). There are two ways to run it:

| | A recorded run | A quick try |
|---|---|---|
| Command | `scripts/run_local.sh <experiment> python -m tsmerge.<module> [args…]` | `uv run python -m tsmerge.<module> [args…]` |
| Run folder and `run.json` | yes, in `outputs/runs/<experiment>/<run id>/`, like a cluster run | no: outputs go to `outputs/scratch/`, overwritten each time |
| Runs from | a frozen copy of the code, deleted at the end: keep editing while it runs | your working tree |
| Use it for | results you may keep or compare | trying things out, and debugging |

```bash
scripts/run_local.sh hello python -m tsmerge.hello
#   run 20261102-141503-a3f9 (hello), commit a1b2c3d -> outputs/runs/hello/20261102-141503-a3f9
#   ... the command's output, also saved in output.log ...
#   run 20261102-141503-a3f9: completed (exit code 0)
```

![A recorded local run, step by step](assets/local-run.png)

*Source: [assets/local-run.mmd](assets/local-run.mmd)*

- **Ctrl-C** (or `kill`, which sends TERM) stops a recorded run and records it as `canceled`, with exit code 130 (Ctrl-C) or 143 (TERM); `output.log` keeps everything the command wrote until it stopped.
- **A run that fails while it is being set up** (before `run.json` is written, or on Ctrl-C then) leaves no folder behind.
- `SWEEP=<id>` and `INPUTS="<experiment>/<run id> …"` work as for `submit.sh`.
- The environment is checked against `uv.lock` before the run starts (`uv sync --locked`).
- Experiments use the local GPU (graphics processing unit) when PyTorch sees one (`--device auto`, the default), the CPU (central processing unit) otherwise.
- **WSL2:** the GPU's memory is shared with Windows apps; check `nvidia-smi` before a long local run ([setup.md](setup.md#5-gpu-and-cuda-optional)).

Why it works this way: [ED-0029](decisions/ED-0029-local-runs.md).

### From VS Code

The repository's tasks and debug configurations run all of the above from the editor ([ED-0031](decisions/ED-0031-vs-code.md)):

- **Tasks** (*Terminal* → *Run Task…*): run locally, submit to the cluster, status, logs, pull, set up the cluster environment, start the session, checks, render diagrams, runs summary. They ask for the experiment, the module or the job id.
- **Debugging** (*Run and Debug*): *Debug a module* (asks e.g. `tsmerge.hello`) or *Debug current file*, from the working tree, with breakpoints. Debug sessions are quick tries: their outputs go to `outputs/scratch/`.
- A failed recorded run is reproduced in the debugger with the same module and arguments (in its `run.json`'s `command`).
- Setting up VS Code and its extensions: [setup.md](setup.md#9-vs-code).

## Datasets

Datasets live outside the code ([ED-0020](decisions/ED-0020-dataset-location.md)):

- **locally:** in `data/` at the repository root (git-ignored), or wherever `DATA_DIR` in `.env` points.
  - Recorded runs (`run_local.sh`) and the VS Code debugger read `.env` by themselves.
  - For a quick try in a terminal, add `--env-file .env`: `uv run --env-file .env python -m tsmerge.<module>`;
- **on the cluster:** in the work area's `data/` folder; jobs find it as `DATA_DIR`.

### Download

```bash
uv run python -m tsmerge.datasets              # every dataset, about 750 MB
uv run python -m tsmerge.datasets etth1 psm    # only some
```

- The files come from fixed versions of their sources, so they never change.
- Every file is checked against its checksum, a fingerprint of its content kept in [`tsmerge/datasets.sha256`](../../tsmerge/datasets.sha256). A file that differs by a single byte is refused.
- Files already there are only checked, so the command can be repeated.

### Upload to the cluster

Upload the datasets once, then check them there:

```bash
rsync -az --partial data/ ailb:/work/<project account>/<username>/tsmerge/data/
scp tsmerge/datasets.sha256 ailb:/work/<project account>/<username>/tsmerge/data/
ssh ailb 'cd /work/<project account>/<username>/tsmerge/data && sha256sum -c datasets.sha256'
```

`--partial` makes an interrupted upload resume instead of restarting. Large copies go through the login node: the cluster's data-transfer node isn't reachable from outside the Unimore network ([ED-0024](decisions/ED-0024-large-transfers.md)).

## Running on the cluster

### Where jobs run

The cluster's partitions differ in hardware and cost ([cluster.md](cluster.md#partitions-and-gpus)). Each kind of work goes to one of them:

| Work | Partition | Why |
|---|---|---|
| GPU training and evaluation | `all_usr_prod` | [ED-0002](decisions/ED-0002-cluster-partition.md) |
| CPU-only work (data preparation, aggregating results) | `all_serial`, free | [ED-0002](decisions/ED-0002-cluster-partition.md), [ED-0022](decisions/ED-0022-cpu-jobs.md) |
| Very light GPU work (short checks, small evaluations) | `all_usr_prod`, billed like any GPU work: the GPUs of `all_serial` can't run this project's PyTorch ([cluster.md](cluster.md#observed-behavior)) | [ED-0002](decisions/ED-0002-cluster-partition.md) |
| Never | `boost_usr_prod` | reserved for projects that need high-memory GPUs ([ED-0002](decisions/ED-0002-cluster-partition.md)) |

- **CPU-only jobs** request and check no GPU: `CLUSTER_PROFILE=cpu scripts/cluster/submit.sh …`. They run at most 4 hours, with the same run folder and records as GPU runs.
  - For heavy or long CPU work, add `CLUSTER_CPU_PARTITION=all_usr_prod` (billed, up to 24 hours).
  - Why: [ED-0022](decisions/ED-0022-cpu-jobs.md).
- **GPU models:** jobs run only on the models allowed in `scripts/cluster/defaults.sh`.
  - Blackwell is always excluded, because this PyTorch build can't run on it ([ED-0004](decisions/ED-0004-gpu-allow-list.md)).
  - All other models are allowed, high-memory ones included as part of the mixed list ([ED-0027](decisions/ED-0027-gpu-pool.md)).
  - To compare runs on identical hardware, narrow the list for a sweep to one family of at most 24 GB, e.g. `CLUSTER_GPU_SUBSET="gpu_2080_11G gpu_2080Ti_11G" scripts/cluster/submit.sh …` (only allowed models are accepted).
- **Every Slurm option** (account, partition, GPUs, time limit, …) is preset: you pass only the experiment name and the command. Defaults and how to override them: [scripts/cluster/README.md](../../scripts/cluster/README.md#commands).

### The cycle

A cluster run takes four scripts: `submit.sh` sends it, `status.sh` and `logs.sh` follow it, and `pull.sh` brings its results back.

![One cluster run, from submit.sh to the pulled results](assets/cluster-run.png)

*Source: [assets/cluster-run.mmd](assets/cluster-run.mmd)*

```bash
scripts/cluster/submit.sh hello python -m tsmerge.hello
#   run 20261102-141503-a3f9 (hello), commit a1b2c3d
#   submitted job 123456 -> /work/…/runs/hello/20261102-141503-a3f9

scripts/cluster/status.sh            # your queue
scripts/cluster/status.sh 123456     # one job: state, exit code, elapsed time, node

scripts/cluster/logs.sh 123456       # the end of the job's output, while it runs
scripts/cluster/pull.sh hello        # bring the experiment's runs back into outputs/runs/
```

#### Submitting

`submit.sh` prepares the run on your machine, then hands the job to Slurm:

- It returns at once: the job runs on its own, even if you close your machine.
- **Don't edit files during the few seconds a submission takes:** the run records the working tree as it was when the submission started.
- Before submitting, it checks the GPU lists against the cluster, and warns if a GPU model appeared or disappeared ([ED-0004](decisions/ED-0004-gpu-allow-list.md)).
- **If a submission fails** (for example `sbatch` rejects an option, or the budget is spent), `submit.sh` says which step failed and removes the half-created run folder, so no run is left marked "submitted" without a job.

#### Following a run

Once submitted, a run keeps its own records in its run folder:

- Each run's `run.json` records what ran, where and how it ended; `output.log` holds the job's output.
- **How a run ended** is always recorded in `run.json`'s `status` (`completed`, `failed`, `timeout`, `canceled`, `stopped`; meanings in [runs.md](runs.md#how-a-run-ended-status)).
  - A run gets its time limit **minus 2 minutes**, and `sacct` shows runs stopped at the limit as `FAILED`: trust `run.json`.
- **What each run records** (`run.json`, `config.json`), its folder layout and where runs live: [runs.md](runs.md).

#### Sweeps and inputs

Runs can be related: several runs of one comparison, or a run that builds on the outputs of earlier ones. Both are given at submit time:

- **Sweeps:** give the runs of one comparison the same sweep id, so they can be grouped later: `SWEEP=<id> scripts/cluster/submit.sh …`. It's recorded in each run's `run.json`.
- **Runs that use earlier runs** (e.g. merging fine-tuned checkpoints): list them with `INPUTS="<experiment>/<run id> …" scripts/cluster/submit.sh …`.
  - They are recorded in `run.json`, and the program finds them under `RUNS_ROOT` ([runs.md](runs.md#what-a-run-provides)).

#### Keeping the environment current

Every job runs in one shared environment on the cluster, built from `uv.lock` ([below](#the-cluster-environment)):

- After a change to `uv.lock` or to your uv version, rerun `scripts/cluster/setup_remote.sh` first: jobs refuse to run against an outdated environment, or while a rebuild is in progress.
- **Don't rebuild the environment while jobs are running or queued:** there is one environment, rebuilt in place. Running jobs could load a mix of old and new packages, and queued jobs submitted with the old `uv.lock` will refuse to start.

#### Uncommitted changes

A run records the code it was submitted with, committed or not. With uncommitted changes, `submit.sh` warns, and the run records them in `provenance/patch.diff`, so it can still be rebuilt exactly. For results you'll report, prefer submitting from a clean tree.

### The cluster environment

![How setup_remote.sh builds the cluster environment, and how every job checks it](assets/environment-build.png)

*Source: [assets/environment-build.mmd](assets/environment-build.mmd)*

It holds only what runs need (`uv sync --locked --no-dev`): the dev tools (pytest, ruff) and the plotting library (matplotlib) are used locally, so they add no files to the cluster home.

Why it works this way: [ED-0008](decisions/ED-0008-environment-integrity.md) (the lock-hash guard) and [ED-0005](decisions/ED-0005-uv-cache-on-the-cluster.md) (the temporary cache).

## Durations and budget

After pulling, see how long runs took, how close they came to their time limit, and roughly what they cost:

```bash
uv run --locked python scripts/runs_summary.py            # all pulled runs
uv run --locked python scripts/runs_summary.py <experiment>
```

- **Choosing `CLUSTER_TIME`:** take the durations of similar runs, add a margin, and remember a run gets its limit minus 2 minutes. A run that hits its limit is lost: resubmit it, with a larger `CLUSTER_TIME` (runs neither resume nor get requeued: [ED-0021](decisions/ED-0021-runs-and-their-inputs.md), [ED-0025](decisions/ED-0025-run-safety.md)).
- **Cost:** the `stdh` column estimates the standard hours billed (one GPU-hour costs at least 6; `all_serial` and local runs are free). The official figure is `susage` on the cluster.

Why: [ED-0023](decisions/ED-0023-durations-and-budget.md).

## Interactive work and debugging on the cluster

Most debugging happens locally. When it must happen on the cluster:

- **An interactive shell through Slurm**, never directly on a login node:

  ```bash
  # a GPU, on the debug QOS (quality of service: high priority, at most 1 h)
  srun --partition=all_usr_prod --qos=all_qos_dbg --account=<project account> \
       --constraint="<allowed GPU models>" --gres=gpu:1 --time=00:30:00 --pty bash

  # CPU-only or light work, free of charge
  srun --partition=all_serial --account=<project account> --time=01:00:00 --pty bash
  ```

  Then activate the environment: `source /homes/<username>/tsmerge/venv/bin/activate`.
- **VS Code:** connect with *Remote-SSH* to a login node, open the code mirror (`/homes/<username>/tsmerge/code/`), and run the debugger inside an `srun` session ([cluster documentation](https://ailb-hpc.ing.unimore.it/coldfront/documentation/Zf44P)).
- **Fix the code locally**, then resubmit: the mirror is overwritten at every submit.

## Safety net

- **Pull regularly:** at least at the end of each working day, `scripts/cluster/pull.sh`. Checkpoints only when needed: `pull.sh --checkpoints <experiment>`, always for the models later experiments read ([which](experiment-code.md#keeping-the-models-safe)).
- **Mind the account's expiry:** check with `sexpiration` on the cluster; when it ends, the work folder is deleted at once ([cluster.md](cluster.md#storage)).
- **Back up your results:** after pulling, copy `outputs/` (runs and review reports alike) to a second place (another drive, a cloud-synced folder). It's git-ignored and exists only on this machine:

  ```bash
  rsync -a --exclude 'checkpoints/' outputs/ <backup folder>/tsmerge-outputs/
  ```

  Drop `--exclude 'checkpoints/'` to include model weights.
- **Push before submitting runs you'll report:** a run records its commit; an unpushed commit that is later amended or rebased disappears. `submit.sh` warns about unpushed commits.

Why: [ED-0025](decisions/ED-0025-run-safety.md).
