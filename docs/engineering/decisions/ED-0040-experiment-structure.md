# ED-0040 — Shared functions, one program per kind of run, one file per experiment

- **Status:** accepted
- **Date:** 2026-12-16
- **Decided by:** the author

## Problem

The experiments compare many methods, forms and scenarios on the same data ([experiment plan](../../research/method/experiment-plan.md)). Two things can go wrong:

- **Training the same model again and again.** If one run trains, merges and scores, every new merge repeats the training.
- **Code that resists change.** If one general program serves every experiment, each new idea adds an option to it, until nobody can tell what a run does.

## Options

### A — one general framework

- One entry point, with interchangeable parts chosen by options.
- Little repetition, but every new idea must fit the framework, and options pile up and interact.

### B — one self-contained script per experiment

- Each experiment is easy to read and change.
- The same training code is copied in many places, and a fix must reach all of them. Experiments also can't reuse each other's models easily.

### C — shared functions, short programs, thin experiment files

- Training, merging and metrics exist once, as plain tested functions. Short programs call them, and each experiment only lists its runs and makes its tables.
- A little repetition between the programs.

## Decision

Option C, with **five programs: tune, base, update, merge, analyze.** A program is a Python file started from the terminal. They follow what the experiments reuse: an original model serves every method, and a set of task vectors serves every merge ([how experiments run](../../research/method/how-experiments-run.md)).

- An unusual experiment gets its own program, built from the shared functions. An option joins a shared program only when a second experiment needs it.
- Only the original models and the models another run reads are saved.
- `metrics.json` gains the fields `update`, `part`, `form`, `chosen_by` and `settings`, all optional, so its format stays one record per value ([ED-0026](ED-0026-results-format.md)).

The modules, options, saved files and tests are in [experiment code](../experiment-code.md).

## Consequences

- Every scenario and experiment was checked against the five kinds of run; the result is in [how experiments run](../../research/method/how-experiments-run.md#every-scenario-is-covered).
- Runs depend on each other: a Merge run needs its Update run, which needs its Base run. `run.json` records them as inputs ([ED-0021](ED-0021-runs-and-their-inputs.md)).
- One run covers all the data dumps of one method, so fine-tunings that last seconds are grouped, and one run per job stays practical ([ED-0003](ED-0003-runs-and-jobs.md)).

## Revisit if

- a shared program gains options that only one experiment uses;
- many runs last less than a minute (then: several runs per job).
