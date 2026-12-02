# Continual learning

**In one sentence:** continual learning updates one model as data keep arriving, chunk after chunk, without retraining from scratch on everything each time; the hard part is learning the new chunk without losing what the earlier ones taught.

- **Builds on:** [Responding to drift](../../drift/responding-to-drift.md), [Pretraining and fine-tuning](../pretraining-and-fine-tuning.md), [Joint training](../joint-training.md).
- **Used by:**
  - [Transfer matrix](transfer-matrix.md)
  - [Forgetting](forgetting.md)
  - [Plasticity](plasticity.md)
  - [Sequential fine-tuning](sequential-fine-tuning.md)
  - [Replay](replay.md)
  - [Regularization](regularization.md)
  - [Parameter isolation](parameter-isolation.md)
  - [Continual merging](model-merging/continual-merging.md)
  - [Co-observation](co-observation.md)

## Words used here

- **Chunk:** a batch of data that arrives at one time: a new task, a new dataset, or a new period of a series.
- **Task:** what the model must do on a chunk, e.g. tell cats from dogs, or forecast the next hour.
- **Task identity:** the label saying which task an input belongs to.
- **Head:** the last layer of a model, the part that gives the final answer; a model can have one head per task.

## The idea

Most models are trained once: collect a dataset, train, deploy. But data often keep coming: a new month of sensor readings, a new set of product photos, a new language for a chatbot.

Two simple answers both fall short:

- **Retrain from scratch on everything** each time ([joint training](../joint-training.md)): it works best, but needs all the old data stored and a full training that grows with every chunk. Retraining on all past data "becomes expensive or sometimes infeasible due to, e.g. computational, privacy, or storage constraints" ([Hess et al., 2026][hess], p. 1).
- **Keep training the current model on the new chunk only** ([sequential fine-tuning](sequential-fine-tuning.md)): cheap, but the model tends to lose what it learned before ([forgetting](forgetting.md)).

**Continual learning** looks for the middle way: "networks that can continually accumulate knowledge over different tasks without the need to retrain from scratch" ([De Lange et al., 2021][delange], p. 1). The same problem is also called lifelong, sequential or incremental learning ([De Lange et al., 2021][delange], p. 1).

It is one of the ways to [respond to drift](../../drift/responding-to-drift.md#update-the-model): updating the model with new data, without paying for a full retraining.

![Continual learning: a starting model is updated on chunk 1, then chunk 2, then chunk 3, and so on. Each update sees only the new chunk and what the method carries forward: a few stored examples (replay), which weights mattered (regularization), parameters set aside per chunk (parameter isolation), or earlier models to combine (model merging). After each update the model is tested on every chunk, giving one row of the transfer matrix](assets/cl-setting.png)

*Source: [assets/cl-setting.mmd](assets/cl-setting.mmd)*

## What makes it hard

A continual learner meets three challenges that ordinary training does not ([Lopez-Paz and Ranzato, 2017][gem], p. 2):

1. **The data are not shuffled:** a whole run of examples from one task arrives before the next task starts, so the training data are not a random sample of everything.
2. **Forgetting:** "learning new tasks may hurt the performance of the learner at previously solved tasks" ([forgetting](forgetting.md)).
3. **An opportunity:** when the tasks are related, learning one can make later ones faster to learn, and improve old ones ([transfer matrix](transfer-matrix.md)).

Behind the first two lies the **stability–plasticity dilemma**: plasticity is "the ability of integrating new knowledge", stability is "retaining previous knowledge while encoding it" ([De Lange et al., 2021][delange], p. 1). A model needs both, and they pull in opposite directions ([plasticity](plasticity.md)).

## The scenarios

The same tasks can be harder or easier depending on what the model is told at test time. A widely used scheme distinguishes three scenarios ([van de Ven and Tolias, 2019][three], Table 1, p. 2):

| Scenario | At test time, the model… | Typical layout | Example on handwritten digits, two digits per task |
|---|---|---|---|
| **Task-incremental** | is told which task the input belongs to | one head per task, the rest shared | "given the task, is it the first or second digit?" |
| **Domain-incremental** | isn't told the task, but needn't name it: the answers are the same in every task | one shared head | "is it the first or second digit of its pair?", whatever the pair |
| **Class-incremental** | isn't told the task and must also tell which task (which classes) the input is from | one output per class seen so far | "which digit, 0 to 9?" |

(Layouts and examples from [van de Ven and Tolias, 2019][three], pp. 2–3, p. 5, Table 2.)

- **Task-incremental** is the easiest: since the task is known, the model can keep task-specific parts ([van de Ven and Tolias, 2019][three], p. 2).
- **Domain-incremental** fits problems where "the structure of the tasks is always the same, but the input-distribution is changing" ([van de Ven and Tolias, 2019][three], p. 2): the same question about a signal whose behavior changes from one period to the next is of this kind.
- **Class-incremental** covers the common case of "incrementally learning new classes of objects" ([van de Ven and Tolias, 2019][three], p. 2), and is the hardest.

A fourth setting removes the change of task altogether: **data-incremental** learning, or "chunking", where one dataset is split at random into chunks that all look alike and arrive one at a time ([Hess et al., 2026][hess], p. 2, p. 6). There is no shift between chunks; the only difficulty is that they are seen apart.

These scenarios assume clear boundaries between tasks. When the change is gradual, there is no moment to switch, and the problem "becomes less structured and potentially a lot harder" ([van de Ven and Tolias, 2019][three], p. 3).

### How much the scenario matters

![Bar chart, split MNIST, average accuracy in three scenarios. Fine-tuning in sequence (lower bound): 87, 59 and 20 percent in the task-, domain- and class-incremental scenarios. Elastic weight consolidation: 99, 64, 20. Replay of generated data with distillation: 100, 97, 92. Joint training on all tasks so far (upper bound): 100, 98, 98](assets/cl-scenarios.png)

The same five two-digit tasks of MNIST (handwritten digits, from the Modified National Institute of Standards and Technology database), in the three scenarios ([van de Ven and Tolias, 2019][three], Table 4, p. 7):

- **The lower bound falls** from 87.19% to 59.21% to 19.90% as the scenario gets harder, while joint training stays near 98–100%.
- **A regularization method (EWC, elastic weight consolidation)** almost matches joint training in the task-incremental scenario (98.64%) but is no better than fine-tuning in the class-incremental one (20.01%).
- **Replay** stays close to the upper bound in all three (91.79% class-incremental).

So a method's result means little without its scenario: "only methods using replay" did well when the task had to be inferred ([van de Ven and Tolias, 2019][three], pp. 6–7).

## The families of methods

Methods differ in what they carry from one chunk to the next, besides the current model. The classic taxonomy has three families ([De Lange et al., 2021][delange], Section 3, pp. 3–4); combining models in weight space is a more recent line.

| Family | What it carries forward | How it protects the past | Example | Limits | Doc |
|---|---|---|---|---|---|
| **Replay** | a small store of old examples, or a generator that produces look-alikes | mixes old examples into each new training | rehearsal on a buffer; generated replay | needs storage; old data may be private ([van de Ven and Tolias, 2019][three], p. 5) | [replay](replay.md) |
| **Regularization** | the old model, or an estimate of which weights mattered | an extra loss term penalizes changing what mattered, or matching the old model's outputs (distillation) | EWC; LwF (learning without forgetting) | weak when the task must be inferred ([van de Ven and Tolias, 2019][three], p. 8) | [regularization](regularization.md) |
| **Parameter isolation** | parameters reserved for each task, or one model per task | each task's parameters are frozen or masked while later tasks train | a branch or a model copy per task | usually needs to know the task at test time ([De Lange et al., 2021][delange], p. 4) | [parameter isolation](parameter-isolation.md) |
| **Model merging** | earlier models, or their sum | trains a model on the new chunk, then combines it with the earlier ones in weight space | continual task arithmetic | the combined model keeps only part of what each model learned: adding what eight fine-tuned models learned, all at once, kept 91.2% of their separate accuracy ([ilharco2023editing](../../../literature/ilharco2023editing.md), p. 5) | [continual merging](model-merging/continual-merging.md) |

(Mechanisms from [De Lange et al., 2021][delange], pp. 3–4; model merging from [tang2025merging](../../../literature/tang2025merging.md), pp. 1–3, and [li2025became](../../../literature/li2025became.md), p. 2.)

- **Replay** "stores samples in raw format or generates pseudo-samples with a generative model", replayed while learning the new task; retraining on stored samples "is upper bounded by joint training on previous and current tasks" ([De Lange et al., 2021][delange], p. 3).
- **Regularization** "avoids storing raw inputs, prioritizing privacy", and adds "an extra regularization term ... in the loss function" ([De Lange et al., 2021][delange], p. 4). That survey counts distillation, such as LwF, here; another scheme counts LwF as replay, of the current inputs labeled by the old model ([van de Ven and Tolias, 2019][three], p. 4).
- **Parameter isolation** "dedicates different model parameters to each task, to prevent any possible forgetting" ([De Lange et al., 2021][delange], p. 4).
- **Model merging:** in continual model merging, fine-tuned models arrive one at a time, and each is merged into the current merged model without the earlier models or any training data ([tang2025merging](../../../literature/tang2025merging.md), pp. 1–3). Merging can also be used to balance a stable and a plastic model of the same task ([li2025became](../../../literature/li2025became.md), p. 2).

The families combine: a method can replay a few examples and regularize at the same time.

## The yardsticks

Every continual method is judged between two references, trained on the same chunks ([van de Ven and Tolias, 2019][three], p. 6; [De Lange et al., 2021][delange], p. 7):

- **Below: fine-tuning in sequence**, the model "sequentially trained on all tasks in the standard way", with no protection: "a lower bound" ([van de Ven and Tolias, 2019][three], p. 6); it shows how much is forgotten when nothing is done ([sequential fine-tuning](sequential-fine-tuning.md)).
- **Above: joint training**, "always trained using the data of all tasks so far", "an upper bound" ([van de Ven and Tolias, 2019][three], p. 6); it breaks the continual rules by seeing all the data, and serves as "a target reference performance" ([De Lange et al., 2021][delange], p. 7). Details in [joint training](../joint-training.md).

A method is useful when it lands well above the lower yardstick and close to the upper one, at a fraction of the upper one's cost. How much room lies between the two, and how much of it a method recovers, is its [headroom](headroom.md).

The gap between the yardsticks is usually read as forgetting plus lost plasticity. One recent study argues there is a third part: what a model gains from seeing the chunks together, which even a method that forgets nothing cannot get back ([co-observation](co-observation.md)).

## How results are reported

After each chunk, the model is tested on every chunk, filling a table of scores, one row per step ([transfer matrix](transfer-matrix.md)). From it come the usual summary measures:

- **average accuracy (ACC)** at the end;
- **backward transfer (BWT):** how much later learning changed old tasks, negative when they are forgotten;
- **forward transfer (FWT):** how much earlier learning helps tasks not yet trained on.

## Key points

- **Continual learning** updates one model as chunks of data arrive, without retraining on everything each time.
- **The core tension** is stability against plasticity: keep the old, learn the new.
- **The scenario matters:** task-, domain- and class-incremental, from easiest to hardest; data-incremental chunking has no shift at all. The same method can shine in one and fail in another.
- **Four families:** replay, regularization, parameter isolation and model merging, distinguished by what they carry from chunk to chunk.
- **Two yardsticks:** fine-tuning in sequence below, joint training above; results are read from the transfer matrix.

## Sources

- De Lange, M., et al. (2021), [A continual learning survey: Defying forgetting in classification tasks][delange], IEEE Transactions on Pattern Analysis and Machine Intelligence; arXiv:1909.08383 (v3): definition and other names, the stability–plasticity dilemma (p. 1), the three families (Section 3, pp. 3–4), the fine-tuning and joint-training baselines (Section 6.1, p. 7). Read on 2026-12-02.
- van de Ven, G. M., and Tolias, A. S. (2019), [Three scenarios for continual learning][three], arXiv:1904.07734 (v1): the three scenarios (Table 1, pp. 2–3), task boundaries (Section 2.3, p. 3), strategies (Section 3, pp. 4–5), the lower and upper bounds (p. 6), results on split MNIST (Table 4, p. 7) and conclusions (pp. 6–8). Read on 2026-12-02.
- Lopez-Paz, D., and Ranzato, M. (2017), [Gradient Episodic Memory for Continual Learning][gem], NIPS 2017; arXiv:1706.08840 (v6): the three challenges of continual learning (p. 2). Read on 2026-12-02.
- Hess, T., Jha, A., van de Ven, G. M., and Tuytelaars, T. (2026), [Forgetting, Plasticity, and Co-observation: A Third Facet of Continual Learning][hess], CoLLAs 2026; arXiv:2608.18803 (v1): why retraining on everything can be infeasible (p. 1), the data-incremental chunking setting (p. 2, p. 6). Read on 2026-12-02.
- [MNIST database (Wikipedia)][mnist]: the name behind the acronym. Read on 2026-12-02.
- [tang2025merging](../../../literature/tang2025merging.md): continual model merging (pp. 1–3).
- [ilharco2023editing](../../../literature/ilharco2023editing.md): the task vectors of eight fine-tuned models added together keep 91.2% of their separate accuracy, on average (p. 5).
- [li2025became](../../../literature/li2025became.md): merging a stable and a plastic model (p. 2).

[delange]: https://arxiv.org/abs/1909.08383
[three]: https://arxiv.org/abs/1904.07734
[gem]: https://arxiv.org/abs/1706.08840
[hess]: https://arxiv.org/abs/2608.18803
[mnist]: https://en.wikipedia.org/wiki/MNIST_database
