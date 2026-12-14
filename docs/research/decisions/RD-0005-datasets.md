# RD-0005 — No datasets beyond the seven candidates

- **Status:** proposed
- **Date:** 2026-12-14
- **Decided by:** the author

## Problem

The faulty-data-dump scenario needs a known fault. Of the seven candidate datasets ([datasets](../method/datasets/README.md)), only ETTh2 has one, its stuck sensors. Two datasets with labeled faults were considered to fill the gap: SKAB (Skoltech Anomaly Benchmark) and the Tennessee Eastman Process simulation.

## Options

- **Add SKAB or Tennessee Eastman.**
- **Keep the seven,** and inject faults on purpose where a real one is missing ([injected anomalies and faults](../knowledge/time-series/evaluation/injected-anomalies.md)).

Both were downloaded and measured on 2026-12-14:

| | SKAB | Tennessee Eastman (Rieth et al., 2017) |
|---|---|---|
| Content | 35 files, 46,806 rows at one a second: a 2.8-hour normal recording and 34 experiments of 13 to 23 minutes, a third of each anomalous | 500 independent simulation runs for each of 20 fault types, 500 or 960 samples each |
| A long series that changes over time | no | no |

## Decision

**Keep the seven.** Neither dataset has a long series to cut into data dumps, and SKAB is small; their labeled faults don't make up for it. Which dataset serves which scenario is in the [scenarios](../method/scenarios.md).

## Consequences

- Faults are injected into ETTh1 and Weather, and anomalies into one PSM data dump, next to ETTh2's real fault.
