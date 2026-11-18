# Foundation models

**In one sentence:** a foundation model is a large model pre-trained once on broad data, usually without labels, and then used for many different tasks, either as it is (zero-shot) or after adapting it; time-series foundation models exist too, but they still have to prove they beat simple methods.

- **Builds on:** [Transformers](../models/transformers.md), [Self-supervised learning](self-supervised-learning.md), [Pretraining and fine-tuning](pretraining-and-fine-tuning.md).
- **Used by:** the [method](../../method/README.md).

## The idea

The term was coined in 2021 for "any model that is trained on broad data (generally using self-supervision at scale) that can be adapted (e.g., fine-tuned) to a wide range of downstream tasks" ([Foundation model][wiki-fm]). Well-known examples are large language models such as GPT-3 (the third generative pre-trained transformer) and BERT (Bidirectional Encoder Representations from Transformers), and image generators ([Bommasani et al., 2021][bommasani]; [Foundation model][wiki-fm]).

It is [pre-training and fine-tuning](pretraining-and-fine-tuning.md) taken to scale: one very large pre-training, then many uses.

![Broad data, mostly without labels, go through self-supervised pre-training at scale into a foundation model; it serves many tasks (forecasting, classification, anomaly detection) as it is (zero-shot), after parameter-efficient adaptation, or after full fine-tuning](assets/foundation-model.png)

*Source: [assets/foundation-model.mmd](assets/foundation-model.mmd)*

The name was chosen on purpose: "large language model" was too narrow, since these models aren't only about language; "self-supervised model" named only the training method; "pretrained model" suggested that everything interesting happened after pre-training ([Foundation model][wiki-fm]).

## How they are built

- **Architecture:** almost always a [transformer](../models/transformers.md): encoder only, decoder only, or both ([Transformer][wiki-tf]).
- **Pre-training task:** a [self-supervised](self-supervised-learning.md) one, which needs no labels and so scales to vast data:
  - **predict the next token**, for decoder-only models such as GPT ([Transformer][wiki-tf]);
  - **rebuild hidden tokens**, for encoder models such as BERT ([Transformer][wiki-tf]);
  - for time series, predict the next values or rebuild hidden patches ([anon2026when](../../literature/anon2026when.md), p. 3).
- **Scale:** vast datasets and up to trillions of weights. Building the largest costs up to hundreds of millions of dollars, for the data and the computing power ([Foundation model][wiki-fm]).

Scale is what makes them different: it brings "new emergent capabilities", abilities that smaller models trained the same way don't show ([Bommasani et al., 2021][bommasani]).

## Three ways to use one

"To use these models for a specific use case requires some form of adaptation", with different trade-offs between the cost of adapting and how specialized the model becomes ([Foundation model][wiki-fm]):

| Use | What changes | Needs | Cost | Typical result |
|---|---|---|---|---|
| **Zero-shot** | nothing: the model is used as it is, with no further training ([anon2026when](../../literature/anon2026when.md), p. 5) | no data for the task | none | general, may miss what's specific to the task |
| **Parameter-efficient adaptation** | a small part: the last layer, a few layers, or small added parts ([parameter-efficient fine-tuning](parameter-efficient-fine-tuning.md)) | some task data | small | close to full fine-tuning |
| **Full fine-tuning** | every weight ([pretraining and fine-tuning](pretraining-and-fine-tuning.md)) | more task data | the highest | the most specialized |

Because these models can have up to trillions of weights, adapting the whole model is costly, and often only the last layer or the bias vectors are adapted ([Foundation model][wiki-fm]). When task data are scarce, they may have to be labeled by hand, which "is costly and can demand expert knowledge" ([Foundation model][wiki-fm]).

## Strengths and risks

- **One pre-training, many tasks:** the costly part is done once, and shared.
- **Homogenization:** because one model works for so many tasks, many systems end up built on the same few models. This "provides powerful leverage but demands caution, as the defects of the foundation model are inherited by all the adapted models downstream" ([Bommasani et al., 2021][bommasani]).
- **Hard to predict:** "we currently lack a clear understanding of how they work, when they fail" ([Bommasani et al., 2021][bommasani]).
- **Cost of running:** the average foundation model is too large to run within the memory of a single graphics card, and needs several working together ([Foundation model][wiki-fm]).

## For time series

Foundation models now exist for time series too, pre-trained on massive collections of series. Another route adapts large language models to series, by fine-tuning or by prompting, mostly for forecasting ([wang2026deep](../../literature/wang2026deep.md), pp. 14–15).

| Model | Built as | Pre-trained to | Notes |
|---|---|---|---|
| **MOMENT** | encoder only | rebuild hidden patches | patches as tokens ([anon2026when](../../literature/anon2026when.md), Table 1, p. 4) |
| **Chronos-Bolt** | encoder and decoder | forecast | patches as tokens ([anon2026when](../../literature/anon2026when.md), Table 1, p. 4) |
| **TimesFM** | decoder only | forecast | patches as tokens ([anon2026when](../../literature/anon2026when.md), Table 1, p. 4) |
| **Time-MoE** | decoder only | forecast | single values as tokens ([anon2026when](../../literature/anon2026when.md), Table 1, p. 4) |
| **TSPulse** | a small mixing network, not a transformer | forecast and rebuild | about 1 million weights ([anon2026when](../../literature/anon2026when.md), Table 1, p. 4) |
| **TimeGPT, Lag-Llama, Timer** | — | forecast | one series at a time ([wang2026deep](../../literature/wang2026deep.md), p. 14) |
| **MOIRAI** | — | forecast | flattens several series into one sequence ([wang2026deep](../../literature/wang2026deep.md), p. 14) |

Most of them normalize each input window before using it ([anon2026when](../../literature/anon2026when.md), p. 15), which matters for anomaly detection (below).

### What they can't do yet

One study used five families of these models zero-shot for anomaly detection, on 350 series, and compared each with a trivial one-line detector of the same kind ([anon2026when](../../literature/anon2026when.md), pp. 1–5):

- for the model that rebuilds its input (MOMENT), the **variance of a moving window**;
- for the models that forecast, the **squared difference** between each value and the mean of the few values before it.

![Bar chart of mean VUS-PR (volume under the surface, precision-recall version) over 350 series: MOMENT-base 0.412 against 0.414 for the variance of a moving window; the forecasting models, over 18 configurations, 0.295 to 0.310, against 0.284 for the squared difference from a local mean](assets/tsfm-vs-baselines.png)

- **No clear win:** no foundation model was consistently or significantly better than its one-liner ([anon2026when](../../literature/anon2026when.md), pp. 1–2). MOMENT (window of 64 steps) scored 0.412 against 0.414; the forecasting models scored slightly higher than their baseline, 0.295 to 0.310 against 0.284, but the per-series scores were strongly correlated (0.848 to 0.995) and the differences small (Cohen's $d$, a standard measure of how large a difference is, between −0.18 and 0.19) ([anon2026when](../../literature/anon2026when.md), Table 8, p. 24).
- **Why, for rebuilding:** a model that normalizes each window and then rebuilds it ends up scoring roughly the variance of the window ([anon2026when](../../literature/anon2026when.md), p. 6; [masked autoencoder](../models/masked-autoencoder.md#using-the-reconstruction-error-as-an-anomaly-score)).
- **Why, for forecasting:** a model that forecasts from a context containing the anomaly can predict the anomaly itself, so it doesn't stand out ([anon2026when](../../literature/anon2026when.md), p. 7).
- **Not because they had seen the test data:** on 94 series from datasets outside MOMENT's pre-training, the result was the same ([anon2026when](../../literature/anon2026when.md), p. 20).

Among the directions the authors propose: combining short and long forecast horizons, detecting anomalies in the models' internal representations, and fine-tuning the models with labeled anomalies instead of using them zero-shot ([anon2026when](../../literature/anon2026when.md), pp. 8–10).

So a large pre-trained model is not automatically better than a simple method: it has to be checked against simple baselines on each task.

## Key points

- A **foundation model** is pre-trained once, on broad data, usually self-supervised (next-token or hidden-token prediction), and adapted to many tasks; scale brings new abilities.
- Three uses: **zero-shot** (as it is), **parameter-efficient adaptation** (a small part), **full fine-tuning** (every weight), from cheapest to most specialized.
- One costly pre-training serves many tasks, but its defects are inherited by all of them (**homogenization**).
- **Time-series** foundation models exist (MOMENT, Chronos-Bolt, TimesFM, Time-MoE, TSPulse, and more); used zero-shot for anomaly detection, they were no clear improvement over one-line detectors in one study.
- Always compare against **simple baselines**.

## Sources

- [Foundation model (Wikipedia)][wiki-fm]: definition and origin of the term, why the name, examples, cost and scale, adaptation, labeling. Read on 2026-11-18.
- Bommasani, R., et al. (2021), [On the Opportunities and Risks of Foundation Models][bommasani], arXiv:2108.07258 (abstract): examples, emergent capabilities, homogenization and inherited defects, limited understanding. Read on 2026-11-18.
- [Transformer (deep learning architecture) (Wikipedia)][wiki-tf]: encoder-only and decoder-only models, next-token and masked-token pre-training. Read on 2026-11-18.
- [wang2026deep](../../literature/wang2026deep.md): time-series foundation models and adapted language models (pp. 14–15).
- [anon2026when](../../literature/anon2026when.md): time-series foundation models (Table 1, p. 4; p. 15) used zero-shot for anomaly detection against one-line baselines (pp. 1–10, p. 20, Table 8).

[wiki-fm]: https://en.wikipedia.org/wiki/Foundation_model
[bommasani]: https://arxiv.org/abs/2108.07258
[wiki-tf]: https://en.wikipedia.org/wiki/Transformer_(deep_learning_architecture)
