# RQ-0004 — How is the best form of a method chosen?

- **Status:** open
- **Opened:** 2026-12-17

## Why it matters

Experiment 4 compares the forms of each method, and the best one goes into the final comparisons ([experiment plan](../method/experiment-plan.md#4-forms-of-the-methods)). Chosen on test scores and then compared on partly the same test data, the winner of about ten forms would look better than it is. The rule also doesn't say what happens when several forms, or none, beat the standard one.

## Evidence so far

- The final comparisons include the 100% cut, the one the forms are compared on, and in anomaly detection the same test file.

## Options

- **A. On test scores,** stated as a limitation.
- **B. On validation scores.** For each dataset, the form with the best average validation score over the seeds goes forward; if it is the standard form, only that one does. The test scores of all the forms are still reported, as the answer to sub-question 3. In anomaly detection without labels, validation means reconstruction error.

## Recommendation

**B.**

## Next action

The author's choice.
