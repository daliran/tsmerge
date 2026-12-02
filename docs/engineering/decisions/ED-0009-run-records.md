# ED-0009 — What every run records: `run.json` and `config.json`

- **Status:** accepted
- **Date:** 2026-11-01
- **Decided by:** the author

## Problem

A result is only useful if you can later say what produced it and compare it with others. Raised by the first expert review (2026-11-01):

- Runs recorded their command line, but no resolved configuration, seed, data version or determinism settings; analysis would have had to parse command lines.
- [ED-0003](ED-0003-runs-and-jobs.md) promised a sweep id in `run.json`, but nothing set one.
- The Slurm options a job actually got, such as its time limit, its GPUs (graphics processing units) and any overrides, weren't recorded, and `sacct`'s records expire.

## Options

### A — two records per run, with fixed contents

- `run.json` (written by the scripts): how the run was launched and how it went.
- `config.json` (written by the experiment code): what it computed with.

### B — one record, filled by the scripts

- Simpler, but the scripts can't know the configuration the code actually applied (defaults, derived values).

## Decision

Option A: two records per run, each with fixed contents. Their fields are listed in [runs.md](../runs.md).

- **[`run.json`](../runs.md#runjson-how-the-run-was-launched-and-how-it-went)**, written by the launcher (`submit.sh`, or `run_local.sh` for local runs, [ED-0029](ED-0029-local-runs.md)) and completed by the job, records five groups:
  - the run's identity, its **sweep id** included (`SWEEP=<id> scripts/cluster/submit.sh …`);
  - the code and environment;
  - **the Slurm options actually used**;
  - where it ran;
  - how it ended ([ED-0006](ED-0006-run-endings.md)).
- **[`config.json`](../runs.md#configjson-what-the-run-computed-with)**, written by the experiment code when the run starts, locally and on the cluster, records four:
  - every setting with its final value, **defaults included**;
  - the seeds: a training seed and a separate evaluation seed, so evaluation sampling doesn't depend on training;
  - each dataset, with its version, checksum and split;
  - the PyTorch determinism settings.

## Consequences

- Results are compared by reading files, never by parsing commands or folder names.
- `config.json` is written with `run.write_config()` ([tsmerge/run.py](../../../tsmerge/run.py)), as `tsmerge/hello.py` shows.
- Datasets come from `DATA_DIR` ([ED-0020](ED-0020-dataset-location.md)); `config.json` records which ones and their checksums.
- `run.json` also lists the earlier runs a run reads, in `inputs` ([ED-0021](ED-0021-runs-and-their-inputs.md)).

## Revisit if

- analysis needs a field neither record has: add it here first, then to the code.
