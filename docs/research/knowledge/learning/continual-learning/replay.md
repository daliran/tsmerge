# Replay

**In one sentence:** replay keeps a small memory of old examples (or a generator that makes look-alikes) and mixes them into the training on each new chunk, so the model keeps seeing a bit of the past; it reduces forgetting more reliably than any other family, at the price of storing data.

- **Builds on:** [Continual learning](continual-learning.md), [Forgetting](forgetting.md), [Sequential fine-tuning](sequential-fine-tuning.md).
- **Used by:** [Co-observation](co-observation.md), [Continual learning in time series](../../time-series/learning/continual-learning-in-time-series.md).

## Words used here

- **Memory, buffer, episodic memory:** the store of old examples kept for replay; the stored examples are also called **exemplars**.
- **Rehearsal:** training again on stored examples; **pseudo-rehearsal** trains on made-up ones.

## The idea

A student who reviews old lessons while learning new ones forgets less. Replay does the same for a model: [forgetting](forgetting.md) happens because the loss on the new chunk says nothing about the old ones, so replay puts some old examples back into that loss.

It turns [sequential fine-tuning](sequential-fine-tuning.md) part of the way back into [joint training](../joint-training.md), which forgets nothing because it sees everything at once. Keep every old example and replay is joint training; keep none and it is sequential fine-tuning. Everything in between trades memory for forgetting.

One survey describes the family as storing "samples in raw format" or generating "pseudo-samples with a generative model", which "are replayed while learning a new task to alleviate forgetting" ([De Lange et al., 2021][delange], p. 3).

Examples:

- **Images:** keep 20 photos per class seen so far, and add a few to every training batch of the new classes.
- **Text:** keep a sample of last year's documents while training on this year's.
- **Time series:** keep some windows from earlier periods and mix them with windows of the latest period.

## How it works

Three choices define a replay method: how to train with the memory, what to keep, and how much.

### Training with the memory

At every training step on chunk $t$:

1. draw a batch from the new chunk;
2. draw a batch from the memory;
3. take one training step on both together;
4. after the chunk (or while it streams in), update the memory with some of the new examples.

The share of old examples in each batch is a knob:

- **A fixed split:** one method uses "a 50-50 mixture of novel and replay experiences", and found performance not "very sensitive to this ratio" ([Rolnick et al., 2019][clear], p. 3). Training on 75% new and 25% replay already gave "significant resistance to forgetting"; 100% replay prevented forgetting "at the expense of a (slight) decrease in performance attained" on new tasks ([Rolnick et al., 2019][clear], pp. 6–7).
- **One pool:** put the memory and the new chunk together and sample batches from the union, so the share of old examples equals their share of the pool, $|M| / (|D_t| + |M|)$ ([hess2026forgetting](../../../literature/hess2026forgetting.md), Appendix D.1, p. 18).

### What to keep

| Rule | How | Effect |
|---|---|---|
| **Equal share per task** | with a total budget $M$ and $T$ tasks, keep $m = M/T$ examples of each, e.g. the last $m$ ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), p. 3) | balanced across tasks; needs to know the tasks, and how many there will be, or to shrink $m$ as tasks arrive |
| **Reservoir sampling** | a running random sample of everything seen so far (below) | no task boundaries needed; each task kept in proportion to its size |
| **Most recent** | keep the last $M$ examples | cheap, but forgets old tasks entirely once the memory is full |
| **Representative examples** | e.g. per class, the examples closest to the class's average features, as in iCaRL (Incremental Classifier and Representation Learning) ([De Lange et al., 2021][delange], p. 3) | a better summary of each class for the same budget; more computation |

**Reservoir sampling** keeps a sample of fixed size $k$ that is, at every moment, a uniform random sample of all items seen so far, without knowing how many will come. The simplest version, Algorithm R ([Reservoir sampling][wiki-res]):

1. keep the first $k$ items;
2. for the $i$-th item after that, draw a random integer $j$ between 1 and $i$;
3. if $j \le k$, the new item replaces slot $j$ of the memory; otherwise discard it.

**A worked example.** A memory of $k = 2$ slots, items arrive one by one:

- items 1 and 2 fill the memory: $\{1, 2\}$;
- item 3: draw $j$ in 1..3; with probability $2/3$ it replaces one of the two slots;
- item 100: kept with probability $2/100$.

Item 100 has the same chance of being in the memory at that moment as item 1: $2/100$. With chunks of equal size, after 5 chunks each holds about a fifth of the memory. One replay method uses it "to ensure that each buffer stores a uniform sample from all past experience" ([Rolnick et al., 2019][clear], p. 7), and the survey names it for streams without task boundaries ([De Lange et al., 2021][delange], p. 3).

### How much to keep

More memory means less forgetting, with diminishing returns:

- **GEM (Gradient Episodic Memory)** on 20 tasks of CIFAR-100 (an image dataset named after the Canadian Institute For Advanced Research): average accuracy 48.7% with 200 stored examples, 57.9% with 1,280, 63.3% with 2,560, 65.4% with 5,120 ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), Table 2, p. 7).
- **Reinforcement learning with replay (CLEAR, Continual Learning with Experience And Replay):** over 900 million frames, memories of 5 and 50 million frames worked almost as well as one of 450 million; the smallest, "storing 1 in 200 experiences", showed "some catastrophic forgetting" ([Rolnick et al., 2019][clear], p. 7).
- **Image chunks without any shift between them:** replaying 3% of each chunk didn't even remove all forgetting; about 30% was needed to go beyond it ([co-observation](co-observation.md#what-brings-it-back-replay)).
- **In a survey's comparison**, doubling a memory of 4,500 images to 9,000 raised one replay method from 47.27% to 48.76% on ten Tiny ImageNet tasks ([De Lange et al., 2021][delange], p. 9).

## A computed example

![Left: what a memory of 200 points holds after each of five tasks of 500 points. Keeping the most recent points, it holds only the last task. With reservoir sampling it holds about 100% of task 1 after task 1, about half and half after task 2, about a third each after task 3, about a quarter each after task 4 and about a fifth each after task 5. Right: a toy of four tasks in sequence with replay from a reservoir memory; average accuracy at the end and backward transfer: no memory 78 (BWT −27), 10 points 79 (−26), 25 points 86 (−16), 50 points 90 (−11), 100 points 93 (−7), 250 points 97 (−2), 500 points 97 (−1), all 1500 old points 98 (−1); joint training 99](assets/replay-buffer.png)

- **Left, what is kept:** a memory that keeps the most recent points holds only the current task, so it protects nothing that is not already being trained. Reservoir sampling keeps every task in proportion: about 20% each after five tasks.
- **Right, how much:** the same four-task toy as in [sequential fine-tuning](sequential-fine-tuning.md#a-computed-example), with a second batch of 32 replayed points at every step. A memory of 100 points, 7% of the old data, cuts forgetting from −27 to −7 points; 250 points (17%) bring the model within 2 points of joint training.
- **Tiny memories barely help** here: with 10 points (under 1% of the old data), forgetting is almost unchanged (−26 points).

## Variants

### Generative replay

When storing real examples is not allowed, a generator can make look-alikes. **Deep Generative Replay** trains two models side by side: a generator that learns to produce inputs like those of all tasks so far, and a solver for the task itself ([Shin et al., 2017][dgr], pp. 1, 3–4).

To learn task $i$, the new solver trains on a mix of real new data and generated old inputs, labeled by the previous solver ([Shin et al., 2017][dgr], Eq. 1, p. 4):

$$L = r \cdot \text{loss on the new data} + (1 - r) \cdot \text{loss on generated inputs, against the old solver's answers}$$

- **Inputs:** the new data, the previous generator and solver, and a mixing ratio $r$ set by "the desired importance of a new task compared to the older tasks".
- **Output:** the new solver; the generator is retrained the same way on new and generated inputs.

It works as well as replaying real data only if the generator is good: "the efficacy of the algorithm heavily depends on the quality of the generator" ([Shin et al., 2017][dgr], p. 8). Training generators continually adds its own difficulties ([De Lange et al., 2021][delange], p. 3).

### Replay that constrains the step

Instead of training on the stored examples, the memory can be used to check each step. **GEM** computes the gradient of the loss on each old task's stored examples and only accepts steps that don't increase any of those losses: if the proposed step conflicts with an old task's gradient, it is projected to the closest step that doesn't ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), Eqs. 6–8, p. 4). Old losses can still go down, which allows positive backward transfer. The geometry is the same as in [interference](interference.md#removing-the-conflicting-part).

## Why it helps

- **It puts the old tasks back in the loss:** each step now also has to keep the old examples right, so the weights can't move freely to wherever only the new chunk is solved.
- **It is bounded by joint training:** "The performance of these methods is upper bounded by joint training on previous and current tasks" ([De Lange et al., 2021][delange], p. 3).
- **It restores some co-observation:** old and new examples meet in the same batches, so the model can learn features that only show up across chunks. Large memories went beyond what removing forgetting alone gives, which one study reads as replay "actively reintroducing data co-observation" ([hess2026forgetting](../../../literature/hess2026forgetting.md), p. 8; [co-observation](co-observation.md)).
- **It needs no task labels:** one replay method "does not rely upon the identity of tasks or the boundaries between them" ([Rolnick et al., 2019][clear], p. 2). Replay was also the only family that worked well when the task had to be inferred at test time ([continual learning](continual-learning.md#how-much-the-scenario-matters)).

## In published results

![Left: average accuracy on CIFAR-100 with 20 tasks against memory size: GEM 48.7, 57.9, 63.3 and 65.4 with 200, 1280, 2560 and 5120 stored examples; iCaRL 43.6, 49.4, 50.0 and 50.8. Right: final cumulative scores on three DeepMind Lab tasks trained in a cycle: separate networks 29.2, 8.8, 19.9; simultaneous 32.4, 8.8, 20.6; sequential without replay 18.0, 5.0, 10.9; sequential with CLEAR 31.4, 8.0, 18.1; with a buffer of 5 million frames 30.3, 8.0, 18.1](assets/replay-published.png)

- **Left** ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), Table 2, p. 7): both replay methods gain from a larger memory; GEM gains more.
- **Right** ([Rolnick et al., 2019][clear], Figure 3, p. 5): in three tasks from DeepMind Lab (a set of 3D game environments), trained in a repeating cycle, replay brings sequential training close to training on all tasks at once (31.40 against 32.35 on the first task, from 17.99 without replay), and a memory of 5 million frames does about as well as the default one.

## Costs and limits

- **Storage:** the memory grows with the number of tasks, or the share per task shrinks; the survey names "limited scalability" and the extra "computation and storage of raw input samples" as the major drawback ([De Lange et al., 2021][delange], p. 5).
- **Privacy:** stored raw examples "may also lead to privacy issues" ([De Lange et al., 2021][delange], p. 5); old data may have been deleted or may not be shareable at all.
- **Overfitting the memory:** rehearsal "might be prone to overfitting the subset of stored samples" ([De Lange et al., 2021][delange], p. 3); with the smallest memory, one study suspects over-fitting "to the limited examples present in the buffer, on which the learner trains disproportionately often" ([Rolnick et al., 2019][clear], p. 7).
- **Compute:** each step also processes the replayed batch; constrained replay like GEM also computes old tasks' gradients, the method's "bottleneck" ([lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md), p. 7).
- **A fixed memory represents less and less:** fixing the memory size "deteriorates the ability of exemplar sets to represent the original distribution" as tasks accumulate ([De Lange et al., 2021][delange], p. 5).

## Key points

- **Replay** keeps a memory of old examples and mixes them into each new round of training, so the loss also covers the past.
- **Between the yardsticks:** no memory is sequential fine-tuning, a memory of everything is joint training.
- **What to keep:** an equal share per task, or a reservoir sample, which stays a uniform sample of everything seen without knowing the task boundaries.
- **How much:** more memory, less forgetting, with diminishing returns; a few percent of the old data often removes most forgetting, but much more is needed to recover what is learned only by seeing chunks together.
- **Variants:** a generator instead of stored data (generative replay), or stored data used only to constrain each step (GEM).
- **Costs:** storage, privacy, overfitting the memory, and extra computation.

## Sources

- De Lange, M., et al. (2021), [A continual learning survey: Defying forgetting in classification tasks][delange], arXiv:1909.08383 (v3): replay methods, rehearsal bounded by joint training, iCaRL's exemplars, reservoir sampling, overfitting, generative replay (Section 3.1, p. 3), the drawbacks of replay (Section 5.1, p. 5), memory sizes on Tiny ImageNet (p. 9). Read on 2026-12-02.
- Rolnick, D., Ahuja, A., Schwarz, J., Lillicrap, T. P., and Wayne, G. (2019), [Experience Replay for Continual Learning][clear], NeurIPS 2019; arXiv:1811.11682 (v2): no task labels needed (p. 2), the 50-50 mixture (p. 3), results (Figure 3, p. 5), new-to-replay ratios (Section 4.4, pp. 6–7), limited memories and reservoir sampling (Section 4.5, p. 7). Read on 2026-12-02.
- [lopezpaz2017gradient](../../../literature/lopezpaz2017gradient.md): the memory budget per task (p. 3), the constrained step (Eqs. 6–8, p. 4), accuracy against memory size (Table 2, p. 7), the cost of old gradients (p. 7).
- Shin, H., Lee, J. K., Kim, J., and Kim, J. (2017), [Continual Learning with Deep Generative Replay][dgr], NIPS 2017; arXiv:1705.08690 (v3): the generator and solver (pp. 1, 3), the training loss and mixing ratio (Eq. 1, p. 4), dependence on the generator (p. 8). Read on 2026-12-02.
- [hess2026forgetting](../../../literature/hess2026forgetting.md): sampling batches from the union of memory and new data (Appendix D.1, p. 18), replay and co-observation (p. 8).
- [Reservoir sampling (Wikipedia)][wiki-res]: definition and Algorithm R. Read on 2026-12-02.
- The toy figure is computed for this doc (a small network on synthetic tasks, fixed seeds); it is an illustration, not a published result.

[delange]: https://arxiv.org/abs/1909.08383
[clear]: https://arxiv.org/abs/1811.11682
[dgr]: https://arxiv.org/abs/1705.08690
[wiki-res]: https://en.wikipedia.org/wiki/Reservoir_sampling
