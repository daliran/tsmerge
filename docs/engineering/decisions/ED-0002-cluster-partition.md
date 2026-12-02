# ED-0002 — Cluster partitions: `all_usr_prod` for GPU work, `all_serial` for light work, never `boost_usr_prod`

- **Status:** accepted
- **Date:** 2026-11-01
- **Decided by:** the author
- **Answers:** question EQ-0013 (opened 2026-11-02: can the P100 GPUs on `all_serial` run this project's PyTorch?)
- **Changes:** 2026-12-02: no GPU work on `all_serial`: the login nodes' NVIDIA driver (470) is too old for the CUDA 12.6 build, so their P100 GPUs can't run it

## Problem

Every job on the cluster runs on a partition, and the partitions differ in hardware and cost. The project needs a rule for which partition each kind of work uses, so that jobs neither pay for what they don't need nor take GPUs (graphics processing units) meant for others.

The Unimore AImageLab-HPC (high-performance computing) Slurm cluster has three GPU partitions ([documentation](https://ailb-hpc.ing.unimore.it/coldfront/documentation/UKN8n)):

- the default `all_serial`, free, on the 2 login nodes;
- `all_usr_prod`, billed, on every GPU node;
- `boost_usr_prod`, billed, on the high-end nodes only.

Their GPUs, time limits and costs are in [cluster.md](../cluster.md#partitions-and-gpus).

What bears on the choice:

- The documentation's own advice is: "When in doubt, use `all_usr_prod`".
- In the author's understanding of the cluster's internal rules, `boost_usr_prod` is meant for projects that really need high-memory GPUs, so that those GPUs stay available to the people who need them.
  - This rule is not stated on the documentation site; the cluster itself confirms it (see Consequences).
- This project's models don't need high GPU memory.
- Some work needs no GPU (CPU-only work, on the central processing unit), or very little: data preparation, result aggregation, quick checks.
- The login nodes are shared by every user.

## Options

### A — `all_usr_prod` for everything

- 87 GPUs, 24 h per job.
- Billed even for work that needs no GPU.

### B — `boost_usr_prod` for GPU work

- 54 high-end GPUs (45–96 GB), faster, with a higher scheduling priority.
- Takes high-memory GPUs this project doesn't need.

### C — `all_usr_prod` for GPU work, `all_serial` for CPU-only work

- GPU training gets the 87 GPUs of `all_usr_prod`.
- Light work runs free of charge on `all_serial`, through Slurm, with 4 h per job.
- `all_serial`'s GPUs can't run this project's PyTorch ([ED-0001](ED-0001-python-and-pytorch.md)), which needs CUDA 12 (Compute Unified Device Architecture, NVIDIA's GPU computing platform):
  - the 16 K80 GPUs are too old for it;
  - the 8 P100 GPUs have the kernels, but the login nodes' NVIDIA driver, 470.256.02 (seen on `ailb-login-02`, 2026-12-02), supports CUDA 11.4 at most, while CUDA 12 needs a driver of the 525 series or newer ([NVIDIA's CUDA compatibility table](https://docs.nvidia.com/deploy/cuda-compatibility/minor-version-compatibility.html)).

## Decision

Option C.

- **GPU training and evaluation:** `all_usr_prod`.
- **CPU-only work:** `all_serial`, always through `sbatch` or `srun`.
- **No GPU work on `all_serial`:** even very light GPU work goes to `all_usr_prod`, billed.
- **Never `boost_usr_prod`.**
- **Every job states its partition explicitly**, so a job never lands on `all_serial` by accident.
- **Never run long or blocking processes directly on a login node**, Python included: the login nodes are shared. Anything that takes more than a few minutes goes through `srun` or `sbatch`, even when it needs no GPU.

## Consequences

- **`all_usr_prod` also contains the high-end nodes**, so jobs can still land on them unless the GPU constraint excludes them:
  - Blackwell is always excluded ([ED-0001](ED-0001-python-and-pytorch.md));
  - L40S and A40 stay allowed, as part of a mixed list ([ED-0027](ED-0027-gpu-pool.md)).
- **The memory rule is real:** on `all_usr_prod`, a job asking for more than 24 GB of GPU memory is refused and sent to `boost_usr_prod`, which confirms the author's understanding of the internal rules behind this decision ([cluster.md](../cluster.md#observed-behavior)).
- **Every GPU job is billed,** short checks and small evaluations included.
- **Personal values are not part of this decision.** The Slurm account and personal paths stay out of committed files.

## Revisit if

- the cluster's rules for `boost_usr_prod` change, or a model needs more GPU memory than `all_usr_prod`'s older GPUs offer;
- the login nodes' driver reaches the 525 series or newer, so the P100 GPUs could run light GPU work for free;
- light GPU work becomes frequent enough that its cost matters.
