# ED-0033 — Training curves go in the run folder (`results/history.jsonl`); no wandb for now

- **Status:** accepted
- **Date:** 2026-11-02
- **Decided by:** the author
- **Answers:** question EQ-0011 (opened 2026-11-02: should runs also be tracked in wandb?)
- **Changes:** 2026-12-02: matplotlib approved as the plotting library, in the dev dependencies: the knowledge figures already needed it, and the cluster environment is built without the dev group, so it adds no files there

## Problem

- Each run recorded its settings (`config.json`) and final values (`results/metrics.json`), but nothing recorded values during training (loss per step or epoch).
- Training experiments need curves, to see convergence and to compare runs.

## Options

- **A. wandb,** offline on the cluster and synced from your machine after pulling: live dashboards and a shared UI (user interface).
  - Costs:
    - a new dependency (several thousand files in the cluster environment, which already ran into the home's suspected file limit, [ED-0005](ED-0005-uv-cache-on-the-cluster.md)),
    - an API (application programming interface) key
    - and a sync step.
  - Jobs on `all_serial` reach the internet, but whether jobs on the GPU nodes do is unknown, so they must work offline ([cluster.md](../cluster.md#observed-behavior)).
- **B. Curves in the run folder:** a file written by the run helper, pulled and backed up with the run; no setup, no dashboard.

## Decision

Option B:

- **`results/history.jsonl`:** one JSON line per value, `{"step", "epoch"?, "phase"?, "split", "metric", "value"}`, the same fields as `metrics.json` plus the step;
  - written by `run.log_history()` ([tsmerge/run.py](../../../tsmerge/run.py)), appended and flushed at once, so a stopped run keeps every point logged before it stopped;
- each run starts a new curve (`run.write_config()` clears a curve left in `outputs/scratch/` by an earlier quick try);
- **plots** come from a script reading these files, written with the first training experiment, with matplotlib (a dev dependency: plots are drawn locally, from pulled runs).

## Consequences

- No live dashboard: curves are seen after pulling, or with `logs.sh` while a run goes (the code also prints them).
- Run folders keep `wandb/` reserved; if wandb is added later, these files can be uploaded to it, so nothing is lost.
- Documented in [runs.md](../runs.md#resultshistoryjsonl-curves-during-the-run).

## Revisit if

- comparing many runs' curves by hand becomes slow (then: option A, or a local dashboard);
- the cluster's GPU nodes turn out to reach the internet, making live tracking cheap.
