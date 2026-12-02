# Transfer matrix

**In one sentence:** the transfer matrix is the table of a continual learner's test scores, one row per training step and one column per task, from which forgetting, forward transfer and the usual summary measures (ACC, BWT, FWT) are read.

- **Builds on:** [Continual learning](continual-learning.md), [Forgetting](forgetting.md).
- **Used by:** [Headroom](headroom.md), [Splitting](../../time-series/data-preparation/splitting.md), [Continual learning in time series](../../time-series/learning/continual-learning-in-time-series.md).

## The idea

A model that learns one task after another changes at every step. One final score can't show what happened along the way: whether old tasks were kept, and whether learning helped tasks still to come.

So the model is tested **on every task after every step** ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), p. 3):

- after learning task 1, test on tasks 1, 2, 3, …: the first row;
- after learning task 2, test on all tasks again: the second row;
- and so on, until the last task.

Formally, $R_{i,j}$ is "the test classification accuracy of the model on task $t_j$ after observing the last sample from task $t_i$" ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), p. 3). The tasks can be classes, datasets or periods of a series, and the score any test measure; papers call the same table an **accuracy matrix** ([tang2025merging](../../../literature/tang2025merging.md), p. 34) or write its entries $a_{k,i}$ ([lin2026unlocking](../../../literature/lin2026unlocking.md), p. 3) or $A_{t,i}$ ([li2025became](../../../literature/li2025became.md), p. 15).

Testing on every task needs a held-out test set for each one, including the tasks not trained on yet ([splitting](../../time-series/data-preparation/splitting.md) shows how for periods of a series).

## Reading the matrix

Each part of the matrix answers a different question:

| Part | Cell | Question it answers |
|---|---|---|
| **Diagonal** | $R_{i,i}$ | how well was task $i$ learned, just after training on it? (plasticity) |
| **Below the diagonal**, down a column | $R_{k,i}$, $k > i$ | after learning later tasks, how much of task $i$ is left? (forgetting, or improvement) |
| **Above the diagonal** | $R_{k,j}$, $k < j$ | before training on task $j$, how well does the model already do on it? (forward transfer) |
| **Last row** | $R_{T,j}$ | how good is the final model on every task? |

![Heatmap of a four-task example matrix of accuracies (%). Row 1, after task 1: 90, 40, 31, 33. Row 2: 81, 88, 46, 38. Row 3: 73, 80, 91, 49. Row 4: 66, 76, 85, 89. The diagonal (90, 88, 91, 89) is outlined in orange; the cells just above it (40, 46, 49), each task one step before it is learned, in green; the last row in red](assets/transfer-matrix.png)

- **The diagonal** stays high (88–91): each task is learned well when it's trained on.
- **Each column fades downwards:** task 1 goes 90, 81, 73, 66 as tasks 2, 3 and 4 are learned. That fading is forgetting.
- **Above the diagonal** the scores are above the untrained model's 25% (chance for four classes in this example): learning earlier tasks already helps later ones. The cells just above the diagonal (green) are what forward transfer measures.
- **The last row** is the final model: it's what's left at the end.

The same matrix, read column by column, gives one curve per task:

![Each column of the matrix as a curve over the four steps. Each task's line is dotted before it is learned (rising from 31 to 49% for tasks 3 and 4, 40% for task 2) and solid after, starting high (88 to 91%) and sloping down: task 1 ends at 66%, task 2 at 76%, task 3 at 85%, task 4 at 89%. A dashed black line, the average over the tasks seen so far, goes 90.0, 84.5, 81.3, 79.0](assets/transfer-curves.png)

- **Solid lines slope down:** forgetting, steepest for the oldest task.
- **Dotted lines** are each task before it is trained on: forward transfer.
- **The dashed line** is the average over the tasks seen so far after each step; at the end it's the average accuracy below.

## The three summary measures

Three numbers summarize the matrix ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), Eqs. 2–4, p. 3), for $T$ tasks, with $\bar{b}_i$ the test accuracy on task $i$ of the model at random initialization:

**Average accuracy (ACC):** the final model's average over all tasks, the mean of the last row.

$$\mathrm{ACC} = \frac{1}{T}\sum_{i=1}^{T} R_{T,i}$$

**Backward transfer (BWT):** how much learning later tasks changed the earlier ones, the mean change from the diagonal to the last row.

$$\mathrm{BWT} = \frac{1}{T-1}\sum_{i=1}^{T-1} \left(R_{T,i} - R_{i,i}\right)$$

**Forward transfer (FWT):** how much learning the earlier tasks helps a task before it's trained on, the mean of the cells just above the diagonal, minus what an untrained model scores.

$$\mathrm{FWT} = \frac{1}{T-1}\sum_{i=2}^{T} \left(R_{i-1,i} - \bar{b}_i\right)$$

How to read them ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), pp. 2–3):

- **For all three, larger is better.** "If two models have similar ACC, the most preferable one is the one with larger BWT and FWT."
- **Negative BWT is forgetting;** "Large negative backward transfer is also known as (catastrophic) forgetting." **Positive BWT** means learning later tasks improved earlier ones.
- **Positive FWT** means the model does better on a task it hasn't been trained on than an untrained one. In that paper's own setting, where each task is known only by a number and has its own outputs, "one cannot expect significant positive forward transfer" ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), p. 3). When the tasks share their outputs and structure, as in the example, earlier learning can already help.
- **Edges:** "it is meaningless to discuss backward transfer for the first task, or forward transfer for the last task" ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), p. 3); hence the $T - 1$ in both.
- **Which divisor:** the paper's own printed BWT and FWT match its full matrices only when the sums are divided by $T$, not $T - 1$ ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), pp. 12–17, recomputed in the note). With few tasks the two differ noticeably (by a factor of 4/3 for $T = 4$), so a reported BWT or FWT should say which divisor it uses.

### A worked example

The example matrix above, with an untrained model at 25% on every task.

**ACC,** the last row:

$$\mathrm{ACC} = \frac{66 + 76 + 85 + 89}{4} = \frac{316}{4} = 79$$

**BWT,** last row minus diagonal, for tasks 1 to 3:

| Task | Diagonal $R_{i,i}$ | Last row $R_{4,i}$ | Change |
|---|---|---|---|
| 1 | 90 | 66 | −24 |
| 2 | 88 | 76 | −12 |
| 3 | 91 | 85 | −6 |

$$\mathrm{BWT} = \frac{-24 - 12 - 6}{3} = -14$$

**FWT,** the cells just above the diagonal, minus 25, for tasks 2 to 4:

| Task | Before training on it, $R_{i-1,i}$ | Untrained $\bar{b}_i$ | Gain |
|---|---|---|---|
| 2 | 40 | 25 | +15 |
| 3 | 46 | 25 | +21 |
| 4 | 49 | 25 | +24 |

$$\mathrm{FWT} = \frac{15 + 21 + 24}{3} = +20$$

So: the final model averages 79%; an old task lost 14 points on average; and a new task started 20 points above chance before training on it.

## Variants

- **Weighted by importance:** when some tasks matter more, each task gets a weight $w_i$, and ACC and BWT become weighted averages; with equal weights they are the usual ones ([lin2026unlocking](../../../literature/lin2026unlocking.md), Eqs. 2–3, p. 3).
- **More rows than tasks:** evaluating more often, e.g. every few training steps, gives a taller matrix whose columns are learning curves ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), p. 3).
- **Other forward-transfer measures:** for instance, the accuracy on each new task after only one epoch of training on it, a measure of how fast it is learned ([li2025became](../../../literature/li2025became.md), Eq. 28, p. 9).
- **Average forgetting:** some papers report the drop from the accuracy "when first learning a task" to the accuracy after later tasks ([De Lange et al., 2021][delange], p. 7), as a positive number; averaged over the same tasks on the last row, it is BWT with the sign flipped.
- **Scores where lower is better,** such as an error: the same differences change sign, so a positive change means forgetting. Say which convention is used.

## Pitfalls

- **ACC alone hides the story.** A method can raise ACC by learning each new task harder while forgetting more. One paper's best-ACC method also had the most negative BWT on long sequences: "improving ACC can come with a more aggressive update and thus more negative BWT in some long-stream configurations" ([lin2026unlocking](../../../literature/lin2026unlocking.md), p. 6). Report ACC and BWT together.
- **BWT alone can flatter.** A model that barely learns anything has little to forget. A BWT near zero means something only next to a high diagonal ([plasticity](plasticity.md)).
- **One order of tasks is one sample.** The matrix depends on the order the tasks came in; papers average over several random orders, e.g. 10 ([tang2025merging](../../../literature/tang2025merging.md), Table 1, p. 7).
- **Averages hide single tasks.** Some tasks can collapse while the average holds; in one accuracy matrix, the decline was "particularly significant" for the two tasks least like the others ([tang2025merging](../../../literature/tang2025merging.md), p. 34). Look at the columns, not just the summary.

## Key points

- **The transfer matrix:** row $i$ = the model after learning task $i$; column $j$ = its score on task $j$; it needs a test set per task.
- **Diagonal:** how well each task was learned. **Below:** what was kept or forgotten. **Above:** forward transfer. **Last row:** the final model.
- **ACC** = mean of the last row; **BWT** = mean of last row minus diagonal (negative = forgetting); **FWT** = mean of the cells just above the diagonal minus an untrained model's score.
- Larger is better for all three; with similar ACC, prefer larger BWT and FWT.
- Report ACC and BWT together, average over task orders, and look at single columns.

## Sources

- [lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md): the matrix $R$, ACC, BWT and FWT (Eqs. 2–4, p. 3), how to read them, the edge cases and taller matrices (p. 3), forward transfer without task descriptions (p. 3), the divisor behind the printed results (Appendix B, pp. 12–17).
- De Lange, M., et al. (2021), [A continual learning survey: Defying forgetting in classification tasks][delange], arXiv:1909.08383 (v3): forgetting measured from first learning (Section 6.1, p. 7). Read on 2026-12-02.
- [tang2025merging](../../../literature/tang2025merging.md): the accuracy matrix and the tasks that decline most (p. 34), results over 10 task orders (Table 1, p. 7).
- [lin2026unlocking](../../../literature/lin2026unlocking.md): the notation $a_{k,i}$ and the utility-weighted ACC and BWT (Eqs. 2–3, p. 3), higher ACC with more negative BWT (p. 6).
- [li2025became](../../../literature/li2025became.md): the notation $A_{t,i}$ (p. 15) and a one-epoch measure of forward transfer (Eq. 28, p. 9).

[delange]: https://arxiv.org/abs/1909.08383
