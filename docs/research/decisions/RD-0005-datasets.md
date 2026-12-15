# RD-0005 — No datasets beyond the seven

- **Status:** accepted
- **Date:** 2026-12-14
- **Decided by:** the author

## Context

Seven datasets are documented ([datasets](../method/datasets/README.md)): four for forecasting (ETT, Weather, Exchange rate, Traffic) and three for anomaly detection (PSM, SMD, SWaT). One scenario, [a faulty data dump](../method/scenarios.md#a-faulty-data-dump), needs a data dump known to be faulty, so that its effect can be removed and the result checked.

## Problem

Only ETTh2 has a real fault, a sensor stuck for weeks. Two datasets with labeled faults could fill the gap: SKAB (Skoltech Anomaly Benchmark), a water-pump testbed, and the Tennessee Eastman Process, a simulated chemical plant. But this work needs more than faults: each dataset must be a long series that changes over time, to be cut into data dumps.

## Options

- **A. Add SKAB or Tennessee Eastman,** for their labeled faults.
- **B. Keep the seven,** and inject faults on purpose where a real one is missing ([injected anomalies and faults](../knowledge/time-series/evaluation/injected-anomalies.md)).

Both datasets were downloaded and measured on 2026-12-14:

| | SKAB | Tennessee Eastman (Rieth et al., 2017) |
|---|---|---|
| What it holds | 35 files, 46,806 rows at one a second: a 2.8-hour normal recording, and 34 experiments of 13 to 23 minutes, each about a third anomalous | 500 independent simulation runs for each of 20 fault types, of 500 or 960 samples each |
| A long series that changes over time | no | no: the runs are independent, so chaining them gives no slow change |

## Decision

**B.** Neither dataset has a long series to cut into data dumps, and SKAB is small; their labeled faults don't make up for it. Which dataset serves which scenario is in the [scenarios](../method/scenarios.md).

## Consequences

- Faults are injected into ETTh1 and Weather, and anomalies into one PSM data dump, next to ETTh2's real fault.
- Injected faults follow the care described in the knowledge doc: clean data first, one kind at a time, plausible placement.
