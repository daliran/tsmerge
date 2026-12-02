# Forgetting

**In one sentence:** catastrophic forgetting is what happens when a network trained on something new loses, often abruptly and almost entirely, what it had learned before; it comes from training in sequence, and is measured by how much the scores on old tasks drop.

- **Builds on:** [Continual learning](continual-learning.md).
- **Used by:**
  - [Plasticity](plasticity.md)
  - [Interference](interference.md)
  - [Sequential fine-tuning](sequential-fine-tuning.md)
  - [Replay](replay.md)
  - [Regularization](regularization.md)
  - [Transfer matrix](transfer-matrix.md)
  - [Co-observation](co-observation.md)
  - [Continual learning in time series](../../time-series/learning/continual-learning-in-time-series.md)

## The idea

People forget too, but slowly: learning a new phone number doesn't wipe out the old one. Neural networks can be far more drastic.

**Catastrophic forgetting**, also called catastrophic interference, is "the tendency of an artificial neural network to abruptly and drastically forget previously learned information upon learning new information" ([Catastrophic interference][wiki]). Humans "typically do not show catastrophic forgetting" ([Catastrophic interference][wiki]), which is why it first stood out.

It was first described in 1989 by McCloskey and Cohen, with a small network learning arithmetic facts ([Catastrophic interference][wiki]):

1. They trained it on the "ones" facts (1 + 1 to 9 + 1, and 1 + 2 to 1 + 9) until it answered all of them.
2. They then trained it on the "twos" facts.
3. After **one** training pass on the twos, it could no longer answer the ones.

A second experiment, on pairs of word lists, gave an image of what goes wrong: it is like "learning the word dog, followed by learning the word stool and then finding that you think of the word stool when presented with the word dog" ([Catastrophic interference][wiki]). The new answer doesn't sit beside the old one; it replaces it.

In modern terms, a deep network fine-tuned on one task after another loses most of the earlier ones: "standard neural networks forget most of the information related to previously learned tasks" ([van de Ven and Tolias, 2019][three], p. 1).

## Why it happens

Three facts explain it.

- **Knowledge is spread over shared weights.** In a typical network, each input changes many weights, and each weight serves many inputs. "When many of the weights where 'knowledge is stored' are changed, it is unlikely for prior knowledge to be kept intact" ([Catastrophic interference][wiki]).
- **Training only looks at the current data.** The loss being minimized measures only the new chunk. After training on a new task, the parameters "are optimized for the new task and no longer for the previous one(s)" ([van de Ven and Tolias, 2019][three], p. 4). Nothing in the loss asks the network to keep the old answers.
- **In weight space, it moves to where the new task is solved.** Learning is a walk through all possible weight settings. Having learned the first task, the network sits at a point good for it; learning the next, it moves to a place "for which the only concern is the recognition of the new patterns" ([Catastrophic interference][wiki]). Points good for both usually exist, but nothing steers it towards them.

McCloskey and Cohen's conclusions sum it up ([Catastrophic interference][wiki]):

- "at least some interference will occur whenever new learning alters the weights involved in representing old learning";
- "the greater the amount of new learning, the greater the disruption in old knowledge";
- "interference was catastrophic in the backpropagation networks when learning was sequential but not concurrent".

The last point is the key one: the same network, given the same data **mixed together**, learns both. That is why [joint training](../joint-training.md) is the reference.

## A toy example

A small network (two inputs, one hidden layer of 16 units) learns two tasks on points in a plane:

- **Task A:** points in an upper band; the answer is 1 if the point is right of the middle.
- **Task B:** points in a lower band; the answer is 1 if the point is **left** of the middle: the opposite rule, in a different place.

One network can do both, by looking at the height of the point as well. The figure trains it on A for 300 steps, then on B for 300 steps, and compares it with the same network trained on A and B mixed:

![Left: test accuracy while training on task A, then task B. Task A climbs to 99% during the first phase; during training on B it stays near 99% for about 30 steps, then collapses within some 20 steps to about 3%, while task B climbs from about 2% to 99.7%. Dotted lines: the same network trained on A and B mixed reaches 99% on A and 97% on B. Right: the network's answers over the plane after A (a vertical boundary, 1 on the right), after A then B (the boundary flipped, 1 on the left, for both bands), and after joint training (1 on the right in the upper band and on the left in the lower band)](assets/forgetting-toy.png)

- **Abrupt:** accuracy on A holds at 94% after 30 steps of training on B, then falls to 20% by step 50. The old skill doesn't fade gradually; it breaks.
- **Total, and worse than chance:** at the end, A scores 2.9%. The network applies B's rule everywhere, so on A it is almost always exactly wrong, like answering "stool" for "dog".
- **Not a lack of capacity:** trained on both at once, the same network reaches 99% on A and 97% on B. The right panel shows how: it learned a boundary that flips between the bands. Trained in sequence, it never needed one, and B's training simply turned the old boundary around.

(The toy is a deliberately sharp case, with conflicting rules; how much is forgotten in practice depends on how much the tasks conflict, see [interference](interference.md).)

## How it's measured

Forgetting is measured on a test set for each task, by comparing the score on an old task **just after learning it** with the score **later**.

- **Per task:** the drop on task $i$ at the end, $R_{T,i} - R_{i,i}$, where $R_{i,i}$ is the score on task $i$ right after learning it and $R_{T,i}$ the score after the last task $T$. One survey defines forgetting as the difference between "the accuracy when first learning a task, and the accuracy obtained after training one or more additional tasks" ([De Lange et al., 2021][delange], p. 7).
- **Averaged over tasks:** the **backward transfer** (BWT), the mean of these differences over all tasks but the last ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), Eq. 3, p. 3):

$$\mathrm{BWT} = \frac{1}{T-1}\sum_{i=1}^{T-1} \left(R_{T,i} - R_{i,i}\right)$$

Negative BWT means forgetting: "Large negative backward transfer is also known as (catastrophic) forgetting" ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), p. 3). Positive BWT means later learning **improved** old tasks. The full table of scores behind these numbers is the [transfer matrix](transfer-matrix.md). Some published results divide by $T$ instead of $T - 1$, so a reported BWT should say which divisor it uses ([transfer matrix](transfer-matrix.md#the-three-summary-measures)).

### A worked example

Three tasks, accuracy in %:

| Task | Just after learning it | After the last task | Change |
|---|---|---|---|
| 1 | 92 | 70 | −22 |
| 2 | 88 | 81 | −7 |
| 3 | 90 | 90 | (just learned) |

- The last task has no "later" yet, so it is left out.
- $\mathrm{BWT} = \frac{(-22) + (-7)}{2} = -14.5$ points: on average, an old task lost 14.5 points.
- Task 1 lost the most: it had the most new learning after it, as McCloskey and Cohen's second conclusion predicts.

## How large it is in practice

- **Image tasks, fine-tuning in sequence:** on ten tasks from Tiny ImageNet, fine-tuning one task after another ends with 21.30% average accuracy and 26.90% average forgetting, against 55.70% for joint training ([De Lange et al., 2021][delange], p. 8).
- **Another benchmark:** plain fine-tuning on 10-Split CIFAR-100 (an image dataset named after the Canadian Institute For Advanced Research, split into ten tasks) ends with a BWT of −20.19 ([li2025became](../../../literature/li2025became.md), Table 11, p. 17).
- **Combining models instead of training in sequence** forgets too: in continual model merging, continual task arithmetic has a BWT between −9.6 and −1.3 across nine settings ([tang2025merging](../../../literature/tang2025merging.md), Table 1, p. 7).

## What makes it better or worse

- **The scenario:** fine-tuning in sequence keeps 87.19% when the task is given at test time, but 19.90% when it must be inferred, on the same digit tasks ([van de Ven and Tolias, 2019][three], Table 4, p. 7; [continual learning](continual-learning.md#the-scenarios)).
- **How much new learning:** more training on the new task means more disruption, per McCloskey and Cohen above.
- **Starting from a pre-trained model:** a network pre-trained on a sample of a structured domain incorporates new, similar items "with little interference with existing data" ([Catastrophic interference][wiki]); general knowledge learned first constrains how new knowledge is stored ([pretraining and fine-tuning](../pretraining-and-fine-tuning.md#what-can-go-wrong)).
- **Where it's measured:** the drop seen at the output can overstate what is lost inside. Probing the internal features, "representation-level forgetting under naive finetuning is substantially milder than end-to-end metrics often suggest" ([hess2026forgetting](../../../literature/hess2026forgetting.md), p. 9, citing earlier work).

The remedies are the families of continual methods: replay old data ([replay](replay.md)), penalize changing important weights ([regularization](regularization.md)), keep separate parameters per task ([parameter isolation](parameter-isolation.md)), or combine models ([continual merging](model-merging/continual-merging.md)). Each trades some ability to learn the new task for protecting the old ones ([plasticity](plasticity.md)).

## Key points

- **Catastrophic forgetting:** a network trained on something new loses, abruptly and often almost entirely, what it learned before.
- **Why:** knowledge lives in shared weights, and training on new data moves them to wherever the new data are solved, with no reason to keep the old answers.
- **Sequential, not concurrent:** the same network trained on all the data mixed together learns both; forgetting is a product of the order.
- **Measured** by the drop on each old task between just after learning it and later; averaged, it is the **backward transfer**, negative for forgetting.
- **It varies:** worse with more new learning and when the task must be inferred; milder from a pre-trained start and in the internal features than at the output.

## Sources

- [Catastrophic interference (Wikipedia)][wiki]: definition, history (McCloskey and Cohen, 1989), their conclusions, the dog–stool image, causes (distributed representations, weight space), pre-training reducing interference. Read on 2026-12-02.
- van de Ven, G. M., and Tolias, A. S. (2019), [Three scenarios for continual learning][three], arXiv:1904.07734 (v1): forgetting in standard networks (p. 1), its simple explanation (p. 4), the effect of the scenario (Table 4, p. 7). Read on 2026-12-02.
- [lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md): backward transfer and its link to forgetting (Eq. 3, p. 3).
- De Lange, M., et al. (2021), [A continual learning survey: Defying forgetting in classification tasks][delange], arXiv:1909.08383 (v3): the forgetting measure (Section 6.1, p. 7), fine-tuning against joint training on Tiny ImageNet (Section 6.2.1, p. 8). Read on 2026-12-02.
- [hess2026forgetting](../../../literature/hess2026forgetting.md): forgetting in the features compared with the output (Section 5.2, p. 9).
- [li2025became](../../../literature/li2025became.md): BWT of plain fine-tuning (Table 11, p. 17).
- [tang2025merging](../../../literature/tang2025merging.md): BWT in continual merging (Table 1, p. 7).

[wiki]: https://en.wikipedia.org/wiki/Catastrophic_interference
[three]: https://arxiv.org/abs/1904.07734
[delange]: https://arxiv.org/abs/1909.08383
