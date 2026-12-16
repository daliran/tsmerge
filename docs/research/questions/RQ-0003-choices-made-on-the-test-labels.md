# RQ-0003 — On which data are the two early anomaly-detection choices made?

- **Status:** open
- **Opened:** 2026-12-17

## Why it matters

Two choices of [e0001](../method/experiments/e0001-references-and-headroom.md) compare VUS-PR (volume under the surface, precision-recall version) on the labeled test files: whether per-window normalization stays on ([RD-0006](../decisions/RD-0006-per-window-normalization.md)), and how many masking passes a window gets. The same test files then judge every method, so the rule that test data never choose a setting is broken ([how experiments run](../method/how-experiments-run.md#settings-are-fixed-first)).

## Evidence so far

- Reconstruction error can't make the first choice: with and without normalization, it is measured on different scales.
- SMD (Server Machine Dataset) has 28 labeled machines, and this work uses 5 ([smd](../method/datasets/smd.md)). The other 23 are free.

## Options

- **A. Choose on the test files, and say so.** Nothing to add; every later anomaly-detection result carries the doubt.
- **B. Choose on 5 SMD machines the experiments don't use.** No test file is touched; a few more short runs, of the original model only. The choice rests on one kind of data.

## Recommendation

**B.** It keeps the rule intact for very little compute.

## Next action

The author's choice.
