# ED-0026 — Every run writes its metrics to `results/metrics.json`, in one fixed format

- **Status:** accepted
- **Date:** 2026-11-02
- **Decided by:** the author
- **Answers:** question EQ-0009 (opened 2026-11-01, raised by the first expert review)

## Problem

- Every number in the thesis must come from recorded results, by a script.
- Runs write `results/`, but there was no agreed format and no way to collect runs into tables.
- Fixed before the first sweep, a format costs little; fixed afterwards, earlier runs need converting.

## Options

### A — one fixed metrics format for every run, and one aggregation script

- Any run, of any experiment, can be read the same way.

### B — each experiment defines its own outputs, with its own aggregation script

- More freedom, but every experiment needs its own reader, and comparing across experiments is harder.

## Decision

Option A:

- every run writes **`results/metrics.json`**: a list of records, one per metric value, in "long" form, so new metrics or phases never change the format. The format and the meaning of each field are in [runs.md](../runs.md#resultsmetricsjson-what-the-run-measured);
- one aggregation script, written with the first experiment, joins each run's `run.json`, `config.json` and `metrics.json` into one table per sweep or experiment; thesis tables and figures are produced from those tables.

## Consequences

- The experiment code writes `metrics.json` in this format from its first version.

## Revisit if

- a result doesn't fit one number per record, beyond curves ([ED-0033](ED-0033-training-curves.md)): then add a separate file for it, and keep `metrics.json` for scalar values.
