# Tests

The tests run with `scripts/check.sh` (and so on every commit), or alone with `uv run --locked pytest`.

- **Scripts are tested as they run for real:** as subprocesses, with temporary folders; nothing touches the cluster, the network or your `outputs/`, and nothing needs a GPU (a test that checks the installed PyTorch against the cluster's GPUs is skipped without CUDA).
- **Shell helpers** are tested by sourcing `scripts/cluster/common.sh` (or a copy of `scripts/env.sh`) in `bash` and calling one function, and programs a test must control (`date`, `rsync`) are replaced by small fake scripts first on `PATH`.
- **The experiment code** is imported as `tsmerge`, from the repository root (`pythonpath` in `pyproject.toml`, [ED-0030](../docs/engineering/decisions/ED-0030-experiment-code.md)).

| File | What it protects |
|---|---|
| [test_run_helper.py](test_run_helper.py) | `tsmerge/run.py`: the formats of `config.json`, `metrics.json` and `history.jsonl`; outputs going to `outputs/scratch/` outside a recorded run (in a temporary folder; the numeric settings are restored after each test) |
| [test_hello.py](test_hello.py) | `tsmerge/hello.py`: true/false settings are `--name`/`--no-name` flags; one training step on the CPU writes every record |
| [test_datasets.py](test_datasets.py) | `tsmerge/datasets.py`: every dataset file has a checksum; a changed file and a broken download are refused |
| [test_timesnet_copy.py](test_timesnet_copy.py) | the TimesNet copied into `third_party/` builds and runs for both tasks |
| [test_run_local.py](test_run_local.py) | `scripts/run_local.sh`: every `run.json` field, in order, with its launch values; completed, failed and stopped (Ctrl-C, TERM: `canceled`, with the whole log) runs are recorded; `SWEEP` and `INPUTS` recorded, bad values refused; the provenance matches the working tree; the command runs from the frozen code, the copy is removed; an existing run folder is never reused; bad names and failed setups leave nothing |
| [test_run_info.py](test_run_info.py) | `scripts/cluster/run_info.py`: the launch fields (`init`), the same for a local and a cluster run, with the Slurm options for the cluster; the end status from the exit code or the stop reason, written without losing the rest of `run.json` or leaving a temporary file |
| [test_common_sh.py](test_common_sh.py) | `scripts/cluster/common.sh`: what both launchers share (names accepted and refused, the run id, git's status with every untracked file, the same `run.json` fields for both); the targets `pull.sh` accepts (`<experiment>`, `<experiment>/<run id>`, trailing slashes dropped) and refuses (`..`, anything else); the patch of uncommitted changes includes new files and leaves the real index alone; the GPU list and its subsets, an unknown model refused |
| [test_env_sh.py](test_env_sh.py) | `scripts/env.sh`: `env_value` reads one value from `.env` (quoted, exported, empty, missing), never takes the caller's own variable, and leaves the caller's shell options and variables as they were |
| [test_runs_summary.py](test_runs_summary.py) | `scripts/runs_summary.py`: every Slurm time-limit form, the standard-hours cost, `RUNS_ROOT`, an unreadable `run.json` skipped with a warning |
| [test_check_gpu.py](test_check_gpu.py) | `scripts/cluster/check_gpu.py`: which of the cluster's GPUs (graphics processing units) the PyTorch build supports (Pascal to Ada yes, Kepler and Blackwell no), with a fixed kernel list and with the installed PyTorch's own |
| [test_git_hooks.py](test_git_hooks.py) | `.githooks/commit-msg`: Conventional Commit subjects and git's own messages pass, anything else is rejected |
| [test_script_arguments.py](test_script_arguments.py) | `scripts/render_diagrams.sh` and `scripts/render_pages.sh` stop with their usage on a wrong or missing argument; `render_pages.sh` pins the pillow `uv.lock` has |
| [test_agent_guard.py](test_agent_guard.py) | the agent guard: what it blocks for each skill's agents (cluster commands, scripts that write files, writes outside each agent's reach, the protected files, with every write tool) and allows (reading, checks, each agent's own edits) |
| [test_inventory.py](test_inventory.py) | every file is listed in the inventory of [overview.md](../docs/engineering/overview.md#every-file-in-the-repository), unless it is Markdown (`.md`, indexed by its folder's README) or sits in an `assets/` folder (listed in that folder's README); every file it lists exists |

Not tested automatically, because they need the cluster: `submit.sh` (the steps it shares with `run_local.sh` are tested, in `common.sh` and `run_info.py`), `job.sbatch`, `setup_remote.sh`, `pull.sh` (its target parsing is tested, in `common.sh`), `status.sh`, `logs.sh`; nor `start-session.sh`, which unlocks your keys (the `env_value` it uses is tested).

They were verified by hand on the cluster (2026-11-01 and 2026-11-02), as recorded in their decisions:

- [ED-0006](../docs/engineering/decisions/ED-0006-run-endings.md)
- [ED-0007](../docs/engineering/decisions/ED-0007-run-provenance.md)
- [ED-0008](../docs/engineering/decisions/ED-0008-environment-integrity.md)
- [ED-0010](../docs/engineering/decisions/ED-0010-safe-submissions.md)
- [ED-0029](../docs/engineering/decisions/ED-0029-local-runs.md)
