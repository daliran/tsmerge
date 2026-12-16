# RQ-0005 — Which part of the test file is labeled in the scenario with labels?

- **Status:** open
- **Opened:** 2026-12-17

## Why it matters

In [labels for anomaly detection](../method/scenarios.md#labels-for-anomaly-detection), the first 10% of the test file comes with its labels. A method can be tuned on them only if that part contains anomalies.

## Evidence so far

| Series | Anomalous stretches in the first 10% | In the whole file | Share of the file that holds the first one |
|---|---|---|---|
| PSM (Pooled Server Metrics) | 12 | 72 | under 1% |
| SWaT (Secure Water Treatment) | 8 | 35 | 1% |
| SMD (Server Machine Dataset) 1-6 | 3 | 30 | 1% |
| SMD 3-9, 3-1 | 1 each | 4 each | 4% |
| SMD 3-4 | 0 | 8 | 15% |
| SMD 3-11 | 0 | 3 | 74% |

## Options

- **A. Keep 10%, and run the scenario only where it holds at least 3 stretches:** PSM, SMD 1-6 and SWaT.
- **B. Extend the labeled part until it holds 3 stretches.** Every series takes part, but on SMD 3-11 almost the whole file is used up.

## Recommendation

**A.** One or two anomalies are too few to tune on, and the rule stays simple.

## Next action

The author's choice.
