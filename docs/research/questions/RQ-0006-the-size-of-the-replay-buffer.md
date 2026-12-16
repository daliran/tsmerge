# RQ-0006 — How large is the replay buffer?

- **Status:** open
- **Opened:** 2026-12-17

## Why it matters

When no old data is kept, experience replay gets a buffer as large as the task vectors, to ask whether storing data or storing task vectors is worth more ([no old data kept](../method/scenarios.md#no-old-data-kept)). In the other scenarios the size isn't set.

## Evidence so far

Our models are small, and so are the series. All the raw data of the base segment and the data dumps, against all the task vectors:

| Dataset | Raw data | Task vectors |
|---|---|---|
| ETTh1, ETTh2 | 0.3 MB | 33 MB |
| Weather | 2.5 MB | 15 MB |
| Exchange rate | 0.15 MB | 30 MB |
| Traffic | 37 MB | 60 MB |
| PSM (Pooled Server Metrics) | 13 MB | 33 MB |
| SMD (Server Machine Dataset), one machine | 3 MB | 21 MB |
| SWaT (Secure Water Treatment) | 62 MB | 15 MB |

- With equal bytes, the buffer would hold all the old data everywhere except on SWaT: no longer "a small sample".
- So at this scale **storage is not a reason to prefer task vectors to raw data.** The reasons left are rules that forbid keeping data, and the compute of retraining.

## Options

- **A. Equal bytes.** Replay becomes training on all the old data.
- **B. A fixed share of the old rows,** 10%, as whole stretches of consecutive rows drawn at random, the base segment included; the same in every scenario that allows replay. The bytes of both are reported.

## Recommendation

**B,** and the table above is reported as a result: it limits what can be claimed for task arithmetic.

## Next action

The author's choice.
