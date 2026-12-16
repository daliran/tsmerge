# RQ-0007 — Which faults does the faulty data dump scenario use?

- **Status:** open
- **Opened:** 2026-12-17

## Why it matters

The scenario removes the effect of one faulty data dump ([a faulty data dump](../method/scenarios.md#a-faulty-data-dump)). Its real fault, ETTh2's stuck sensor, must lie inside the data dumps that are removed. The injected faults aren't fully defined.

## Evidence so far

At the default cut, ETTh2's base segment ends on April 6, 2017, and the first two data dumps run to June 5.

- `MUFL` is stuck from April 19 to June 1, inside those two.
- `LULL` is stuck almost without a break from March 12 to May 15, so its fault starts in the base segment. Both `LUFL` and `LULL` are also stuck there in January and February.
- Removing two task vectors therefore doesn't remove the fault: the original model learned part of it.

## Options

- **A. Keep ETTh2's real fault,** stated as only partly removable.
- **B. Injected faults only,** on ETTh1 and Weather, and PSM (Pooled Server Metrics) in anomaly detection. In forecasting: the middle data dump, the two channels that vary the most, the fault over the whole data dump, its validation and test tails included; the faulty tails are used for tuning before the fault is discovered, and never for scoring.
- **C. Both:** B for the conclusions, ETTh2 as an illustration.

## Recommendation

**C.** The conclusions rest on faults whose truth is known, and the real case shows what happens when a fault is older than the updates.

## Next action

The author's choice.
