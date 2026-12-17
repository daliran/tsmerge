# Rolling origin

**In one sentence:** in forecasting, the final comparisons are repeated three times, each on a window of the series ending at a different point, so that a winner doesn't depend on where the one test period happens to fall.

- **Status:** chosen for the protocol.
- **Builds on:** [splitting](../../knowledge/time-series/data-preparation/splitting.md#mitigations), the [segmented split](segmented-split.md), the [segment sizes](segment-sizes.md).

## The problem it solves

In forecasting, the question "does the model predict what comes next?" is answered on the test block: the last 20% of the data a run uses. That is one stretch of time, so it is **one measurement.**

One measurement can mislead. Suppose method X beats method Y on the test block. Maybe X is better; or maybe the test block happens to fall in a calm month that suits X, and a test block a month earlier would have shown the opposite. With a single test block there is no way to tell.

Repeating the run with other random seeds doesn't help: seeds change the training, not the test period. They measure how much training randomness moves a result; they say nothing about how much the position of the test period does.

## What it does

![Three runs of the segmented split on the same series: each uses a window of the same length, ending at 100%, 90% and 80% of the series; within each window, the base segment, four data dumps and the test block keep the same sizes, and only their position in time changes](assets/rolling-origin.png)

The same experiment is run three times, each time on a window of the series ending at a different point, the **cut**: at 100%, 90% and 80% of the series' length.

- **Every window has the same length, 80% of the series.** It is cut into segments exactly as in the [segment sizes](segment-sizes.md): the same base segment, the same data dump size, the same number of data dumps.
- **Only the position in time changes,** so the test block moves by 10% of the series from one cut to the next, about 60% of its own length.
- **If the same method wins on all three,** the result doesn't hang on one test period. If the winner changes, that is reported: the comparison is too close to call.

### Why the windows have the same length

The windows can't simply be the series cut shorter, at 100%, 90% and 80%: the shorter cuts would have fewer data dumps. A method that does better with more updates would then look better at the full cut for that reason, not because of the test period, and the two effects couldn't be told apart. With windows of the same length, the number of data dumps is the same in every run.

The window is 80% of the series because that is what the earliest cut leaves.

**Every forecasting run uses it,** including the experiments that use one cut only, which take the window ending at 100%. The reason is the two-step comparison of the [update methods](../update-methods.md#how-they-are-compared):

1. the forms of a method are ranked against each other; the comparison reported uses one cut, and each cut then uses the form chosen on its own validation tails ([choosing the best form](../how-experiments-run.md#choosing-the-best-form));
2. the best form is compared with the other methods, with three cuts.

If step 1 used the whole series and step 2 the shorter windows, the forms would be ranked with more data dumps (15 for ETTh1) than the comparison that follows (11). A form that is best after 15 updates isn't necessarily best after 11, so step 2 could test the wrong winner. With one window length everywhere, both steps see the same data. The price is that the experiments with one cut never use the first 20% of each series.

## When it is used

| Comparison | Cuts | Why |
|---|---|---|
| Forecasting, final comparisons: the standard form and the best form against the other methods, in every scenario | 3 | the claims of the thesis rest on them |
| Forecasting, forms against each other, and the data dump size sweeps | 1, the window ending at 100% | many configurations; one cut compares them, and the final comparisons check the result. To choose the form that goes forward, they also run at the other two cuts |
| Anomaly detection | none | the test file is given: there is no cut to move |

"All the data seen so far" is less exposed than the test block: it is measured on the test tails of every data dump, spread over the window.

## How the results are reported

- **Three seeds per cut,** so 9 runs per configuration in the final comparisons.
- **Two spreads, reported separately:** over the cuts (where the test period falls) and over the seeds (training randomness), so it's clear which kind of variation drives a result.

## Cost

About three times the runs of the final forecasting comparisons, and nothing extra elsewhere. The number of cuts can be lowered to 2 if one run proves too slow ([the rule for 6 pairs](comparing.md#the-rule)); that rule is fixed now, and only its outcome waits for the first runs.
