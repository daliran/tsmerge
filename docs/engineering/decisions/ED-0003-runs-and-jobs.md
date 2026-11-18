# ED-0003 — Experiments, runs and jobs: one run per job, one folder per run

- **Status:** accepted
- **Date:** 2026-11-01
- **Decided by:** the author

## Problem

Runs happen locally and on the Unimore cluster ([running.md](../running.md)). Their outputs must be:

- easy to find and compare;
- traceable to the exact code, configuration and environment that produced them;
- safe from being overwritten;
- pulled back locally, because cluster storage is not backed up and is deleted when access ends.

Two known pitfalls to avoid:

- **Run ids taken from the Slurm job id** collide as soon as one job runs several runs, and results get silently overwritten.
- **Configuration encoded in folder names** (method, dataset, seed, …) makes analysis depend on parsing names.

## Options

### A — one run per job, run id generated locally

- Every run is independent: one failure never affects another run.
- The id is unique however runs are launched.
- Many small jobs for a sweep: some scheduling overhead, reducible later with Slurm job arrays.

### B — several runs per job

- Less scheduling overhead for many short runs.
- One failure or time-out can take several runs down; logs and outputs get mixed.

## Decision

Option A: one run per job, each run in its own folder, named by a run id generated locally.

- **One job, one run:** an experiment groups runs; a sweep is a set of runs, each still one job (or one task of a Slurm job array). The terms are defined in [runs.md](../runs.md#concepts); experiment names and ids in [ED-0032](ED-0032-experiment-ids.md).
- **Run id:** a timestamp plus 4 hex characters, generated on your machine when the run is launched, never from the Slurm job id ([runs.md](../runs.md#run-id)).
- **Run folder:** one per run, with the same layout locally and on the cluster, and never reused ([runs.md](../runs.md#run-folder), [ED-0010](ED-0010-safe-submissions.md)). Configuration lives in the run's records, never in folder names ([ED-0009](ED-0009-run-records.md)).
- **Pulled back:** cluster runs are copied into the local runs root with the same paths, without the code copy; checkpoints only on request ([runs.md](../runs.md#run-folder)).
- **Code changes** happen only locally, never on the cluster, wherever a run is executed or debugged ([running.md](../running.md#the-model-local-first)).

## Consequences

- How runs end, what they record, how they keep their provenance and how submissions stay safe are separate decisions:
  - [ED-0006](ED-0006-run-endings.md)
  - [ED-0007](ED-0007-run-provenance.md)
  - [ED-0009](ED-0009-run-records.md)
  - [ED-0010](ED-0010-safe-submissions.md)
- wandb is not used for now; curves go in `results/history.jsonl` ([ED-0033](ED-0033-training-curves.md)). If it's added, it plugs in without changing the layout: project `tsmerge`, group = experiment, run id = our run id, files in `wandb/`.
- Personal values (account, user, paths) come from the local `.env` ([ED-0014](ED-0014-personal-values.md)).

## Revisit if

- one run per job proves too costly for short runs (see [ED-0023](ED-0023-durations-and-budget.md)): then allow several runs per job, each keeping its own folder;
- runs need to span several jobs (see [ED-0021](ED-0021-runs-and-their-inputs.md)).
