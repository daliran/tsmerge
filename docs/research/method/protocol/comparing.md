# When a difference is real

**In one sentence:** two methods are run on the same seeds, and in the final forecasting comparisons on the same cuts too; one is called better only if it wins in nearly every one of these paired runs, otherwise the verdict is "no clear difference".

- **Status:** chosen for the protocol.
- **Builds on:** [comparing results](../../knowledge/evaluation/comparing-results.md), the [rolling origin](rolling-origin.md), the [metrics](metrics.md).

## Why not just compare the averages

A training run depends on chance: the starting weights, the order of the batches, which patches are hidden. Run the same method with another seed and its error moves. Two methods whose averages differ by less than that movement can't be told apart by their averages ([comparing results](../../knowledge/evaluation/comparing-results.md#why-one-run-isnt-enough)).

The fix is to compare them **run by run, on the same seed**: a seed that gives an easy run gives it to both methods, so the luck cancels out within each pair.

## How a comparison works, step by step

1. **Run both methods on the same seeds,** and in the final forecasting comparisons on the same cuts ([rolling origin](rolling-origin.md)). Each seed, or each seed and cut, is one **pair**.
2. **Score every run** after the last data dump, on the deciding metric: MASE (mean absolute scaled error) in forecasting, VUS-PR (volume under the surface, precision-recall version) in anomaly detection ([metrics](metrics.md)).
3. **In each pair, note which method did better.**
4. **Count the pairs each method wins.**
5. **Decide with the rule below:** a method is better only if it wins so many pairs that luck alone is unlikely to explain it.

![Two comparisons of methods A and B on five seeds, with the error of each run (lower is better). Left: A beats B on every seed, 5 of 5 pairs, so A is better. Right: A's average is lower than B's, but A wins only 3 of the 5 pairs, so there is no clear difference](assets/comparing.png)

The figure shows two comparisons on five seeds:

- **Left:** A has the lower error on every seed, 5 pairs out of 5. That happens by luck about 3% of the time: **A is better.**
- **Right:** A's average is still lower, but it wins only 3 pairs out of 5, which luck gives half the time: **no clear difference.** The averages alone would have said A is better.

## The rule

The number of wins needed is set by the sign test: if the two methods were equally good, each pair would be a coin toss, and a method is called better only when its wins would happen by luck less than 5% of the time ([comparing results](../../knowledge/evaluation/comparing-results.md#how-many-wins-are-enough)).

| Comparison | Pairs | A method is better if it wins |
|---|---|---|
| Forms of a method against each other, data dump size sweeps, anomaly detection | 5 seeds, one cut | 5 out of 5 |
| Final forecasting comparisons: the standard and the best form against the other methods | 3 cuts × 3 seeds = 9 | 8 out of 9 |
| The same, if the budget allows only 2 cuts | 2 cuts × 3 seeds = 6 | 6 out of 6 |

**How often luck gives a winner.** It depends on whether the direction was fixed before the runs:

| Rule | One method was expected to win | Either may win |
|---|---|---|
| 5 of 5 | 3.1% | 6.25% |
| 6 of 6 | 1.6% | 3.1% |
| 8 of 9 | 2.0% | 3.9% |

Asking whether an update method beats the original model has a direction. Comparing two methods, or two forms, usually has none, so there 5 of 5 is slightly above the 5% aimed at. It is kept, since a sixth seed would cost about 20% more runs; the table with the results gives the right column, and no conclusion rests on one such win.

**A limit of the 9 pairs:** the test assumes independent pairs, but the three windows overlap and the seeds of one cut share its data. So 8 out of 9 is weaker evidence than nine independent runs, and the wins are also reported cut by cut.

Three seeds alone are never enough: even 3 wins out of 3 happen by luck 12.5% of the time.

## In anomaly detection: does the win rest on one anomaly?

The five seeds repeat the training, not the anomalies. Every seed is scored on the same test file, and some hold very few anomalous stretches: 3 on SMD's (Server Machine Dataset) machine 3-11, 4 on 3-9 and on 3-1. Ranking a single one of them better can win all five seeds.

So every win in anomaly detection is checked again:

1. Leave out one anomalous stretch: its steps, and the 50 steps on each side that the tolerance of VUS-PR covers ([metrics](metrics.md#anomaly-detection)), are removed from the scores and the labels.
2. Compute the 5 pairs again.
3. Repeat for every stretch.

- **If the winner still wins 5 of 5 whichever stretch is left out,** the result is "better".
- **If not,** it is "better, but it depends on one anomaly", and names it. It doesn't count as a win in any conclusion.
- **The number of anomalous stretches** is shown next to every anomaly-detection result.
- **On SMD,** a conclusion needs the same winner on at least 3 of the 5 machines.

It needs no new run: only the scores of each step, which every final comparison saves.

## How results are reported

- **For each dataset and scenario separately,** never as one overall winner: a method can win on one series and lose on another.
- **The average and the spread** of each method, next to its number of wins.
- **"No clear difference"** whenever the rule isn't met, whatever the averages say.
- **Some wins are luck:** across many datasets, scenarios and pairs of methods, a few comparisons will pass the rule by chance. A conclusion rests on a pattern that repeats across datasets and scenarios, not on a single comparison.
