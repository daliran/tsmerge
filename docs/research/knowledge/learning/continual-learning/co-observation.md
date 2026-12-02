# Co-observation

**In one sentence:** co-observation is the benefit a model gets from seeing several parts of the data at the same time during training; a learner that sees them apart can miss features that only show up across parts, even if it forgets nothing and keeps learning well, so combining separately trained models may not get it back.

- **Builds on:**
  - [Joint training](../joint-training.md)
  - [Continual learning](continual-learning.md)
  - [Forgetting](forgetting.md)
  - [Plasticity](plasticity.md)
  - [Headroom](headroom.md)
  - [Replay](replay.md)
  - [Model merging](model-merging/model-merging.md)
- **Used by:** the [method](../../../method/README.md).

## The idea

A jigsaw puzzle is easier with all the pieces on the table: "overarching patterns are more readily recognized when the pieces that jointly encode them are co-observed" ([hess2026forgetting](../../../literature/hess2026forgetting.md), p. 2). Placing them one at a time, each piece can be fitted locally, but the picture that spans several pieces is hard to see.

A model trained on chunks of data one after another is in the same position. Two problems are well known:

- it [forgets](forgetting.md) earlier chunks;
- it can lose the ability to learn new ones ([plasticity](plasticity.md)).

Continual-learning results are usually judged between fine-tuning in sequence and [joint training](../joint-training.md), and this framing carries "the implicit assumption that perfectly managing stability and plasticity during sequential training would close the gap to joint training" ([hess2026forgetting](../../../literature/hess2026forgetting.md), p. 1).

Hess et al. question that assumption: even a learner with perfect stability and plasticity would fall short, because it never sees the chunks **together**. They call the effect of that missing joint view the **co-observation effect**, and propose it as "a third facet of continual learning", next to forgetting and plasticity ([hess2026forgetting](../../../literature/hess2026forgetting.md), pp. 2, 10).

## Why seeing the data together matters

The argument, for two chunks $D_1$ and $D_2$ ([hess2026forgetting](../../../literature/hess2026forgetting.md), Section 2.1, p. 3):

1. **Shared features exist.** Some features, call them $Z_{\text{shared}}$, help predict across both chunks.
2. **One chunk alone doesn't need them.** Networks tend to prefer simpler functions; trained on $D_1$ only, the model can solve it with chunk-specific shortcuts, $Z_{\text{local}}$.
3. **Remembering doesn't help.** A perfect learner keeps everything it learned on $D_1$, but $Z_{\text{shared}}$ was never learned there, so there is nothing to keep.
4. **The next chunk repeats the pattern.** Trained on $D_2$ only, the model again takes $D_2$'s shortcuts.
5. **Only both together force shared features.** "Without concurrent access to both $D_1$ and $D_2$, the model lacks the mutual constraints necessary to favor shared features" ([hess2026forgetting](../../../literature/hess2026forgetting.md), p. 3).

This is the old argument for multi-task learning, applied to chunks: related tasks learned together give "a mutually beneficial inductive bias, helping the model discover features it would not find when trained on either task in isolation" ([hess2026forgetting](../../../literature/hess2026forgetting.md), p. 9, on Caruana, 1997).

### The proof of principle

A small experiment makes it concrete ([hess2026forgetting](../../../literature/hess2026forgetting.md), Section 3, p. 5), with handwritten digits:

- **Chunk 1:** odd or even? on clean images.
- **Chunk 2:** small (0–4) or large (5–9)? on images with heavy noise.
- **Test:** odd or even? on noisy images. Solving it takes the odd/even boundary from chunk 1 **and** the handling of noise from chunk 2.

Trained in sequence, the model learned to handle noise only for the small/large question: that "capability does not transfer to the odd/even task when trained sequentially". Trained jointly, "features that serve both objectives are realized" ([hess2026forgetting](../../../literature/hess2026forgetting.md), p. 5). An ensemble that kept every stage's model, and so forgot nothing, still did worse than joint training (Figure 3, p. 5).

## How it's isolated

Measuring co-observation means removing forgetting and loss of plasticity from the comparison. The paper compares four ways of training on the same chunks ([hess2026forgetting](../../../literature/hess2026forgetting.md), Section 2.3, pp. 3–4):

![Four ways to train on chunks 1 to 3. Naive: train on chunk 1, then chunk 2, then chunk 3, one model. Ensemble: the same sequence, but a frozen copy of the model is kept after each chunk, and the copies' features are put side by side. Incremental joint: train on chunk 1, then continue on chunks 1 and 2, then on chunks 1, 2 and 3. Joint (offline): train from scratch on chunks 1, 2 and 3 at once](assets/coobservation-baselines.png)

*Source: [assets/coobservation-baselines.mmd](assets/coobservation-baselines.mmd)*

| Training | Forgetting removed? | Chunks seen together? | Plasticity kept? |
|---|---|---|---|
| **Naive**: continue training on the new chunk only | no | no | no |
| **Ensemble**: keep a frozen copy after each chunk, use all copies | yes | no | no |
| **Incremental joint**: continue training on all chunks so far | yes | yes | no |
| **Joint (offline)**: train from scratch on all chunks at once | yes | yes | yes |

(From [hess2026forgetting](../../../literature/hess2026forgetting.md), Figure 2c, p. 4.)

Each step down the table adds one ingredient, so each gap between neighbors measures one effect ([hess2026forgetting](../../../literature/hess2026forgetting.md), Figure 2b, p. 4):

- **Naive → ensemble:** forgetting.
- **Ensemble → incremental joint:** co-observation. Both have kept everything learned; only incremental joint has seen the chunks together.
- **Incremental joint → joint:** loss of plasticity, since incremental joint keeps training from earlier states.

Two controls make the comparison fair ([hess2026forgetting](../../../literature/hess2026forgetting.md), pp. 3–4, 6):

- **Linear probing:** each model's features are frozen and a new linear classifier is trained on top, using all the data. This judges what the features can do, not the state of a classifier that changed along the way.
- **Equal size:** the ensemble's side-by-side features are larger than one model's; compressing them back to one model's size (with principal component analysis) changed little in the supervised runs.

The chunks are random, equal splits of one dataset, with no shift between them: "arguably making it one of the hardest settings to show this effect" ([hess2026forgetting](../../../literature/hess2026forgetting.md), p. 2).

## How large it is

![Horizontal stacked bars for four settings, linear-probe accuracy after four chunks, from fine-tuning in sequence (left end) to joint training (right end), split into forgetting, co-observation and plasticity. Supervised CIFAR-100: 64.6 to 75.2, with 5.8, 3.9 and 0.9 points. Supervised ImageNet-100: 78.3 to 83.7, with 2.3, 2.2 and 0.9. Self-supervised Barlow Twins on ImageNet-100: 69.2 to 76.4, with 2.0, 2.2 and 2.9. Self-supervised I-JEPA on ImageNet-100: 53.8 to 69.3, with 6.0, 2.8 and 6.7](assets/coobservation-gaps.png)

Four settings, four chunks each ([hess2026forgetting](../../../literature/hess2026forgetting.md), Tables 1–4, pp. 20–21): supervised training on two image datasets (CIFAR-100, named after the Canadian Institute For Advanced Research, and ImageNet-100), and two self-supervised methods (Barlow Twins, and I-JEPA, a joint-embedding predictive method for images).

- **Co-observation is present in every setting:** 2.2 to 3.9 points of accuracy; in the two middle settings, about as large as forgetting.
- **It doesn't depend on labels:** it shows in self-supervised training as in supervised.
- **It persists with more chunks:** with 8 and 12 chunks, the ensemble "consistently falls short of incremental joint training" ([hess2026forgetting](../../../literature/hess2026forgetting.md), p. 19).

### A worked example

Supervised training on ImageNet-100, linear-probe accuracy after four chunks ([hess2026forgetting](../../../literature/hess2026forgetting.md), Table 2, p. 20):

| Step | Accuracy | Gap | Attributed to | Share of the 5.41 points |
|---|---|---|---|---|
| naive | 78.27 | | | |
| ensemble | 80.55 | +2.28 | forgetting | 42% |
| incremental joint | 82.75 | +2.20 | co-observation | 41% |
| joint (offline) | 83.68 | +0.93 | loss of plasticity | 17% |

Here a method that solved forgetting completely would close at most 42% of the [headroom](headroom.md) to joint training; another 41% would remain from never seeing the chunks together.

## Methods that combine separately trained models

If co-observation is lost when data are seen apart, then methods that only **combine** what was learned apart can't create it afterwards. The paper tests two of them:

- **Ensembles:** by construction they keep every model and forget nothing, yet stay below incremental joint training in every setting ([hess2026forgetting](../../../literature/hess2026forgetting.md), pp. 6–7). The ensemble is the paper's measuring device, not a proposed method.
- **Distillation:** training the new model to match the old model's outputs (LwF, learning without forgetting, and a self-supervised variant) reached about the ensemble's level: it "is not failing to prevent forgetting", but distilling from the "incomplete" earlier model "does not facilitate the co-observation of information" ([hess2026forgetting](../../../literature/hess2026forgetting.md), p. 8).

**Model merging** isn't tested in the paper. The same logic suggests the same limit, with one caveat:

- Each merged model saw only its own chunk, so whatever features need several chunks at once are in none of them.
- Adding the weight changes of two fine-tuned models behaves much like an ensemble of the two: its accuracy follows the ensemble's closely, slightly lower on average ([ilharco2023editing](../../../literature/ilharco2023editing.md), pp. 18–19).
- So merging can be expected to recover no more co-observation than an ensemble. This is a reasoned expectation from two separate results, not a measurement.

## What brings it back: replay

Replay mixes stored examples of earlier chunks into each new training, so some of the data are seen together again. The paper reads it as more than a cure for forgetting ([hess2026forgetting](../../../literature/hess2026forgetting.md), pp. 7–8):

![Horizontal bars, supervised ImageNet-100 after four chunks: fine-tuning in sequence 78.27%; replay of 3% of each chunk 79.41%; distillation (LwF) 79.93%; replay of 15% 80.55%; replay of 30% 81.27%. Dashed lines: the ensemble, no forgetting, at 80.55%; incremental joint training at 82.75%](assets/coobservation-replay.png)

- **Small buffers** (3% of each chunk) stay below the ensemble: they don't even remove all forgetting.
- **About 15%** matches the ensemble.
- **30%** goes past it, which forgetting alone can't explain. Replay works "by actively reintroducing data co-observation" ([hess2026forgetting](../../../literature/hess2026forgetting.md), p. 8). All trainings had the same number of steps, so the gain is not from training longer.
- **How much:** in this setting, 30% replay closes a third of the ensemble-to-incremental-joint gap ($0.72 / 2.20$); the paper's text speaks of "closing half the gap", which matches the self-supervised Barlow Twins run (60%) better than this one ([hess2026forgetting](../../../literature/hess2026forgetting.md), Tables 2–3, pp. 20–21).
- **It takes a lot of data:** "a significant amount of stored exemplars" is needed to go beyond what removing forgetting achieves ([hess2026forgetting](../../../literature/hess2026forgetting.md), p. 8).

## Limits

- **One study.** The effect is named and measured by one paper, on moderate-size image benchmarks; the authors leave open whether very large models reduce or increase it ([hess2026forgetting](../../../literature/hess2026forgetting.md), p. 10).
- **Not always the biggest effect.** The authors "do not claim the performance penalty of co-observation universally rivals the sheer magnitude of catastrophic forgetting" ([hess2026forgetting](../../../literature/hess2026forgetting.md), p. 10).
- **Smaller with pre-trained models adapted lightly.** With a frozen pre-trained backbone, discovering features across chunks "is typically of minor importance"; with conservative fine-tuning, the dynamics of forgetting "largely overpower" it. The authors expect it to matter most when the backbone itself keeps learning broadly ([hess2026forgetting](../../../literature/hess2026forgetting.md), p. 10).
- **The measuring device is an approximation.** The ensemble is a proxy for a perfect single learner, and compressing its features is a proxy for equal size ([hess2026forgetting](../../../literature/hess2026forgetting.md), pp. 4, 10).

## Key points

- **Co-observation:** the benefit of seeing several parts of the data together while training; seen apart, features that span parts may never be learned.
- **A third facet,** next to forgetting and plasticity: it can leave a gap to joint training even when nothing is forgotten.
- **Isolated** by four trainings: naive, ensemble (no forgetting), incremental joint (seen together), joint; the ensemble-to-incremental-joint gap is co-observation, 2.2 to 3.9 points in the reported settings.
- **Combining separately trained models** (ensembles, distillation, and by extension merging) can keep what each learned, but not what none of them could learn alone.
- **Replay** brings it back in part, by putting old and new data in the same batches; it takes large buffers.

## Sources

- [hess2026forgetting](../../../literature/hess2026forgetting.md): the puzzle analogy and the hypothesis (pp. 1–2), the conceptual argument (Section 2.1, p. 3), the four trainings and controls (Sections 2.2–2.4, Figure 2, pp. 3–4), the proof of principle (Section 3, p. 5), results and the role of replay and distillation (Section 4, pp. 6–8), multi-task roots (Section 5.3, p. 9), limits (Sections 6.2, 7, 8, p. 10), longer sequences (Appendix E, p. 19), the numbers (Appendix F, Tables 1–4, pp. 20–21).
- [ilharco2023editing](../../../literature/ilharco2023editing.md): adding task vectors approximates an ensemble of the fine-tuned models (pp. 18–19).
