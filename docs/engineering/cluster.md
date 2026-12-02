# The Unimore cluster

Reference facts about the **AImageLab-HPC (high-performance computing) Slurm cluster of the University of Modena and Reggio Emilia (Unimore)**: access, partitions, GPUs (graphics processing units), accounts, storage and rules. They hold whatever scripts or workflow we use.

- How this project runs things on it: [running.md](running.md).
- Preparing your machine and your cluster account: [setup.md](setup.md).

**Official documentation:** <https://ailb-hpc.ing.unimore.it/coldfront/documentation/jG2I5>

- This summary was taken from it on 2026-11-01, and the storage section checked again against its file-systems page on 2026-12-02; the GPU counts come from `sinfo` on 2026-11-01.
- When they disagree, the official documentation wins.

## Access

- **Login nodes:**
  - `ailb-login-02.ing.unimore.it`
  - `ailb-login-03.ing.unimore.it`

  Both share the same home and work folders.
- **Data-transfer node:** `ailb-data.ing.unimore.it`, for large transfers. It accepts only `scp`, `sftp` and `rsync`.
- **Authentication:**
  - From outside the Unimore network, an SSH (Secure Shell) key is required, and the password is still asked after the key.
  - Password-only login works only from a Unimore network or VPN (virtual private network).
  - Scripts can't type the password: see [scripts/README.md](../../scripts/README.md#start-sessionsh).
- **Login nodes are shared by every user, so they are for light work only:** editing files, submitting and monitoring jobs, commands that end within a few minutes.
  - **Never run long or blocking processes directly on a login node**, Python scripts included, even when they need no GPU. Run them through Slurm instead: `srun` (interactive) or `sbatch` (batch).
  - Long or heavy processes started directly are killed without warning.
  - Using the login nodes' GPUs outside Slurm is forbidden.
- **Usernames expire:**
  - check the date with `sexpiration`;
  - renew in ColdFront ("Renew Account").

## Connecting manually

For checking something by hand: the queue, a log, a folder, your quota. The scripts don't need this.

**Prerequisites** ([setup.md](setup.md#3-ssh-github-and-the-cluster)): your key is registered on the cluster, and the alias `ailb` is in your `~/.ssh/config`.

**Log in:**

```bash
ssh ailb                      # with the session open (scripts/start-session.sh): no password asked
```

Without the alias, or to reach the other login node:

```bash
ssh <username>@ailb-login-02.ing.unimore.it
ssh <username>@ailb-login-03.ing.unimore.it
```

**Run one command without opening a shell:**

```bash
ssh ailb squeue -u '$USER'    # quoted, so $USER is expanded on the cluster
ssh ailb squota
```

**The shared connection** (what `start-session.sh` opens):

```bash
ssh -O check ailb             # "Master running": open
ssh -fN ailb                  # open it (asks the password once)
ssh -O exit ailb              # close it
```

**Copy files by hand:**

```bash
scp ailb:/work/<project account>/<username>/tsmerge/runs/<experiment>/<run id>/run.json .
rsync -az <local folder>/ ailb:/work/<project account>/<username>/<folder>/
```

For large transfers, use the data-transfer node instead: `<username>@ailb-data.ing.unimore.it`.

**Once logged in:** the [common commands](#common-commands). Keep to light, short commands; anything long goes through `srun` or `sbatch` ([Access](#access)). **Never edit the project's code there**: change it locally and resubmit. Leave with `exit`.

## Partitions and GPUs

The GPU partitions:

| Partition | Nodes | GPUs | Max time per job | Cost |
|---|---|---|---|---|
| `all_serial` (the default) | the 2 login nodes, through Slurm | 24: 16 K80, 8 P100 | 4 h | free |
| `all_usr_prod` | every GPU node, older hardware included | 87 (table below) | 24 h | billed |
| `boost_usr_prod` | high-end only | 54: 4 A40, 36 L40S, 14 RTX PRO 6000 | 24 h | billed |

- Student and thesis accounts get their QOS (quality of service) automatically, so no `--qos` is needed. It allows at most 4 GPUs per user.
- The debug QOS `all_qos_dbg` suits quick tests: 1 GPU, 1 h, high priority.

The GPUs in `all_usr_prod` (87 in total, counted on 2026-11-01 with `sinfo`):

| Model | Feature (for `--constraint`) | Architecture | Memory | GPUs | Share |
|---|---|---|---|---|---|
| GTX 1080 | `gpu_1080_8G` | Pascal | 8 GB | 2 | 2% |
| RTX 2080 | `gpu_2080_11G` | Turing | 11 GB | 5 | 6% |
| RTX 2080 Ti | `gpu_2080Ti_11G` | Turing | 11 GB | 6 | 7% |
| Quadro RTX 5000 | `gpu_RTX5000_16G` | Turing | 16 GB | 10 | 11% |
| Quadro RTX 6000 | `gpu_RTX6000_24G` | Turing | 24 GB | 4 | 5% |
| RTX A5000 | `gpu_RTX_A5000_24G` | Ampere | 24 GB | 5 | 6% |
| A40 | `gpu_A40_45G` | Ampere | 45 GB | 4 | 5% |
| L40S | `gpu_L40S_45G` | Ada | 45 GB | 36 | 41% |
| RTX PRO 6000 | `gpu_RTXPro6000B_96G` | Blackwell | 96 GB | 14 | 16% |
| (untagged, node `vegeta`) | none | unknown | unknown | 1 | 1% |

The A40, L40S and RTX PRO 6000 nodes are also in `boost_usr_prod`. The login nodes have `gpu_K80_12G` and `gpu_P100_16G`, in `all_serial` only; their driver is too old for this project's PyTorch ([Observed behavior](#observed-behavior)).

**Choosing GPU models:**

- GPU models are chosen with `--constraint`, joining features with `|`.
- Slurm can't exclude a feature, so a job lists the features it allows.

## Accounts and budget

- **Every job on a GPU partition needs `--account=<project account>`.** List your accounts with `susage`.
- **Billing** is in standard hours, from the CPUs (central processing units), memory and GPUs a job holds:
  - billed hours = max(CPUs × 0.39, memory GB × 0.06, GPUs × 6.0) × elapsed hours;
  - so one GPU-hour costs at least 6.
- **The yearly budget is a hard limit:**
  - submissions are rejected once it's spent;
  - it resets on January 1;
  - check it with `susage`.
- **Default reservation:** each GPU reserves 6 CPU cores and 18 GB of RAM (random-access memory), unless `--cpus-per-task` or `--mem` is set.

## Storage

| Path | Use | Quota | On expiry |
|---|---|---|---|
| `/homes/<username>` | code, configs, Python environments | 100 GB | deleted 6 months after the username expires, with no archive |
| `/work/<project account>` | datasets, checkpoints, job outputs | per project | **deleted immediately** |
| `/dres/<project>` | long-term storage of results; provisioned only on request (HPC helpdesk) | per request | not deleted: kept until the HPC team removes it |
| node-local `/tmp` | per-job scratch; in memory (tmpfs) on most compute nodes | varies by node | cleared at job end |

- Members of a project use `/work/<project account>/<username>`.
- What this project keeps where, and which script moves it: [running.md](running.md#the-model-local-first).
- There are no `$HOME` or `$WORK` variables for these: use absolute paths.
- Check quotas with `squota`. Don't run `du` on `/work`.
- Prefer a few large files (tar, HDF5, …), and at most about 10,000 files per folder.
- **Nothing is backed up.**

### Keeping the home lean

- **Whether `/homes` limits the number of files is unknown.** The official documentation describes no file-count quota, and of `squota`'s chunk quota it says "usually not enforced - GB quota applies".
- **Environment builds still failed once** with `Disk quota exceeded` while creating files, in a home far below its 100 GB but holding very many files; a home with far fewer files than the failing one works ([ED-0005](decisions/ED-0005-uv-cache-on-the-cluster.md)).
- **So keep the home lean.** The usual sources of files:
  - **old VS Code server versions:** VS Code's *Remote-SSH* keeps one server per VS Code version in `~/.vscode-server/cli/servers/`, tens of thousands of files each. Keep only the version your local VS Code uses (its commit, in *Help* → *About*), and remove the others while VS Code isn't connected;
  - **the uv cache:** `uv cache clean` (environment builds use a temporary cache anyway, [ED-0005](decisions/ED-0005-uv-cache-on-the-cluster.md)); other caches likewise: pip's (`pip cache purge`), Hugging Face's (set `HF_HOME` to a `/work` folder);
  - **old project folders** and their environments.
- **Check the count** with `squota`: the *Usage (chunks)* column of the `/homes` row. It refreshes with a delay, not live. To count one folder: `find <folder> | wc -l`.

## Common commands

Run them on a login node (`ssh ailb`, or one at a time: `ssh ailb <command>`). All are light.

### Your account, budget and storage

These are the cluster's own commands, not standard Slurm.

| Command | Shows |
|---|---|
| `susage` | your Slurm accounts and their budget: total, used, used this year |
| `squota` | your storage use and quotas: `/homes` and each `/work` project (refreshed periodically, not live) |
| `sexpiration` | when your username expires, and the days left |

### Your jobs

| Command | Shows or does |
|---|---|
| `squeue -u $USER` (or `squeue --me`) | your queued and running jobs |
| `squeue --start -u $USER` | estimated start times of your pending jobs |
| `sprio -u $USER` | the priority of your pending jobs, and what it's made of |
| `scontrol show job <jobid>` | everything about one job: resources, node, times, reason it's pending |
| `sacct -j <jobid> -X --format=JobID,JobName%30,State,ExitCode,Elapsed,NodeList` | a job's outcome, also after it ended |
| `scancel <jobid>` | cancels one job |
| `scancel -u $USER -t PD` | cancels all your pending jobs |

### Submitting and interactive sessions

| Command | Does |
|---|---|
| `sbatch <script>` | queues a batch job and returns at once (this project: through `scripts/cluster/submit.sh`) |
| `srun … --pty bash` | an interactive shell on a compute node; ends when you exit |
| `salloc …`, then `srun --pty bash` | reserves resources first, then opens shells in them; better when you run several commands |

Every job needs at least `--account=<project account>` and `--partition=…`; see [running.md](running.md#interactive-work-and-debugging-on-the-cluster) for complete examples.

### The cluster's state

| Command | Shows |
|---|---|
| `sinfo` | partitions and node states |
| `sinfo -p all_usr_prod` | the nodes of one partition |
| `sinfo -p all_usr_prod -N -o "%N %G %f"` | per node: its GPUs and their feature (for `--constraint`) |

**Help:**

- HPC Helpdesk: `aimagelab-srv-support@unimore.it`
- Service desk: <https://ailb-web.ing.unimore.it/tickets/>
- Web portal for projects and accounts (ColdFront): <https://ailb-hpc.ing.unimore.it/coldfront/>

## Observed behavior

Seen on this cluster in practice, but not in its documentation:

- `--exclude` is rejected: use `--constraint`.
- An explicit `sbatch --export=VAR=value` gets the job canceled within seconds, with no log. Pass variables as an environment prefix instead: `VAR=value sbatch …`.
- Node-local `/tmp` can fill up: point `TMPDIR` to a per-job folder under `/work`.
- The folder of a job's log file must exist before submitting.
- **On `all_usr_prod`, a job asking for more than 24 GB of GPU memory (VRAM, video random-access memory) is refused:** "Jobs requiring > 24G VRAM must be run on the 'boost_usr_prod' partition" (2026-11-02).
  - The cluster derives the memory from `--constraint`, taking the smallest GPU in the list: a list of only L40S or A40 (45 GB) is refused, a mixed list including smaller GPUs is accepted.
  - When submitting, it also prints the minimum it deduced ("you need at least 8GB of VRAM") and may suggest more GPU models.
- **Jobs are not requeued** (`JobRequeue = 0`), and there is no preemption; Slurm waits 90 seconds between its stop signal and the hard kill (`KillWait`) (2026-11-02).
- **Node feature tags don't always match the hardware:** node `germano`, tagged `gpu_2080_11G`, reports an RTX 2080 Ti (2026-11-02).
- **The data-transfer node (`ailb-data`) isn't reachable from outside the Unimore network:** its SSH port doesn't answer, and the login nodes refuse to forward connections to it (2026-11-02). From outside, large copies go through the login nodes.
- **Jobs on `all_serial` reach the internet:** `setup_remote.sh` runs `uv sync --locked` inside an `srun --partition=all_serial` step, with an empty cache, and it downloads the packages. Whether jobs on the GPU nodes (`all_usr_prod`) do is unknown, so jobs there must work offline.
- **The login nodes' GPUs can't run this project's PyTorch:** `ailb-login-02` runs NVIDIA driver 470.256.02 (CUDA (Compute Unified Device Architecture) 11.4 at most), while the CUDA 12.6 build needs a driver of the 525 series or newer ([NVIDIA's CUDA compatibility table](https://docs.nvidia.com/deploy/cuda-compatibility/minor-version-compatibility.html)) (2026-12-02). So no GPU work runs on `all_serial` ([ED-0002](decisions/ED-0002-cluster-partition.md)).
- **The login node's `/tmp` is a local disk** (71 GB free on 2026-11-01), not visible from compute nodes: fine for temporary files of commands run on the login node, never for files a job must read.
