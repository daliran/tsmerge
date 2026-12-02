# Joint training

**In one sentence:** joint training trains one model on all the data at once, every chunk shuffled together; when data arrive in chunks over time, it's the reference that other strategies try to match, because it sees everything and forgets nothing, but it needs all the data and a full retraining each time.

- **Builds on:** [Training neural networks](training-neural-networks.md), [Pretraining and fine-tuning](pretraining-and-fine-tuning.md).
- **Used by:** [Continual learning](continual-learning/continual-learning.md), [Headroom](continual-learning/headroom.md), [Co-observation](continual-learning/co-observation.md), [Continual learning in time series](../time-series/learning/continual-learning-in-time-series.md).

## The idea

Data often come in **chunks**: several tasks, several datasets, or several periods of time. For example:

- a vision model must recognize animals, then cars, then plants: three tasks;
- a sensor model gets one more month of recordings every month: one period after another.

There are two basic ways to train on them:

- **in sequence:** train on the first chunk, then continue on the second, and so on;
- **jointly:** put all the chunks together, shuffle them, and train one model on everything at once.

![Joint training: chunks 1, 2 and 3 are shuffled together into one training, giving one model. Training in sequence: train on chunk 1, then on chunk 2, then on chunk 3, giving a final model](assets/joint-vs-sequential.png)

*Source: [assets/joint-vs-sequential.mmd](assets/joint-vs-sequential.mmd)*

When the chunks are different tasks, joint training is also called **multi-task training**: e.g. one model fine-tuned on eight image tasks together ([ilharco2023editing](../../literature/ilharco2023editing.md), p. 25), or "a model fine-tuned on the entire dataset" ([anon2026quasi](../../literature/anon2026quasi.md), pp. 7–8).

When the chunks are periods of time, joint training at each new period is the same as retraining on a window that keeps growing from the first period ([responding to drift](../drift/responding-to-drift.md#retrain-from-scratch)).

## How it's done

- **Mix and shuffle:** every training batch can hold examples from any chunk, so no chunk is learned at the expense of another.
- **One shared model, one output per task:** when the tasks need different outputs (different classes, different quantities), the usual design is a shared body that all tasks train, with a small task-specific part on top for each ([Multi-task learning][wiki-mtl]).
- **One shared output, when the chunks are periods:** the task is the same in every period (e.g. forecast the next values), so the same output serves all periods.
- **Start from a pre-trained model or from scratch:** joint training can be a [fine-tuning](pretraining-and-fine-tuning.md) of a pre-trained model on all chunks together, as in the papers below.

## Why it's the reference

A model trained in sequence sees each chunk only while training on it. Learning the later chunks can overwrite what it learned from the earlier ones ([continual learning](continual-learning/continual-learning.md)).

Joint training has no such problem: every chunk is there during the whole training, in a random order, so the order in which the chunks arrived doesn't matter, and nothing is overwritten by what comes later.

That makes it the natural yardstick: papers on learning one chunk at a time report it as an upper bound, and in their experiments it stays above every method that learns one chunk at a time:

![Bar chart from three papers: joint training against the best method that learns one chunk at a time. 86.5 against 83.2 on ImageNet-R with 10 tasks; 87.38 against 77.49 on average over 14 settings; 77.78 against 70.06 on MiniImageNet with 20 tasks](assets/joint-gap.png)

| Paper | Setting | Joint training | Best one-chunk-at-a-time method |
|---|---|---|---|
| [wang2026revitalizing](../../literature/wang2026revitalizing.md) | ImageNet-R, 10 tasks (Table 1, p. 6) | 86.5% | 83.2% |
| [anon2026quasi](../../literature/anon2026quasi.md) | average of 14 settings (Table 1, p. 8) | 87.38% | 77.49% |
| [li2025became](../../literature/li2025became.md) | MiniImageNet, 20 tasks (Tables 1–2, pp. 6–7) | 77.78% | 70.06% |

The gap between joint training and a method is how much that method loses by not seeing all the data together ([headroom](continual-learning/headroom.md)). The gap can grow with the number of chunks: on CIFAR100 (an image dataset named after the Canadian Institute For Advanced Research), joint training reaches 90.94%, while that paper's own method reaches 85.20% when the data come in 5 tasks and 77.84% when they come in 50 ([anon2026quasi](../../literature/anon2026quasi.md), Table 1, p. 8).

## When it isn't the best

It's a reference measured in practice, not a guarantee. Training tasks together can also hurt:

- **Negative transfer:** when tasks need conflicting things from the shared model, "the gradients of different tasks point to opposing directions or differ significantly in magnitude", and training them together "may hinder performance compared to single-task models" ([Multi-task learning][wiki-mtl]).
- **Changing rules over time:** when the chunks are periods and the rule linking inputs to outcomes has changed ([distribution shift](../drift/distribution-shift.md)), one model must find a compromise between the old rule and the new one, and may fit neither as well as a model of the latest period alone.

## Why it isn't always used

Joint training needs:

- **All the data, stored and available at once.** Old data may have been deleted, or may not be shareable, e.g. for privacy.
- **A full retraining for each new chunk,** on ever more data. Counting the work in chunks trained on: after 10 chunks, retraining on everything each time has cost $1 + 2 + \dots + 10 = 55$ chunks of training, against 10 for training on each new chunk only. The cost grows roughly with the square of the number of chunks.

![Total chunks trained on, as chunks arrive: joint training, retraining on all chunks so far, grows as 1, 3, 6, 10, … up to 55 after 10 chunks; training on the new chunk only grows as 1, 2, 3, … up to 10](assets/joint-cost.png)

The strategies that learn one chunk at a time exist to avoid these costs, while getting as close as possible to joint training.

## Key points

- **Joint training:** one model, trained on all the chunks at once, shuffled together; with tasks as chunks, **multi-task training**, usually a shared body with one output part per task.
- It sees everything during the whole training, so nothing is overwritten and the order doesn't matter.
- It's the **reference**: in published comparisons it stays above every method that learns one chunk at a time, and the gap can grow with the number of chunks.
- It isn't guaranteed to be best: conflicting tasks can hurt each other (**negative transfer**), and a changed rule forces a compromise.
- It needs **all the data at once** and a **full retraining** for each new chunk, a cost that grows with the square of the number of chunks.

## Sources

- [Multi-task learning (Wikipedia)][wiki-mtl]: shared and task-specific parts, negative transfer. Read on 2026-11-18.
- [ilharco2023editing](../../literature/ilharco2023editing.md): the multi-task baseline, one model fine-tuned jointly on all tasks (p. 25).
- [anon2026quasi](../../literature/anon2026quasi.md): the joint baseline, a model fine-tuned on the entire dataset (pp. 7–8), and its results, including the gap growing with the number of tasks (Table 1, p. 8).
- [wang2026revitalizing](../../literature/wang2026revitalizing.md): joint training above every continual method (Table 1, p. 6).
- [li2025became](../../literature/li2025became.md): the multi-task upper bound (Tables 1–2, pp. 6–7).

[wiki-mtl]: https://en.wikipedia.org/wiki/Multi-task_learning
