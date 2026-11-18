# Self-supervised learning

**In one sentence:** self-supervised learning trains a model without human labels, by hiding or altering part of the data and asking the model to recover it or to recognize it: the data become their own answer key.

- **Builds on:** nothing: a starting point.
- **Used by:** [Masked autoencoder](../models/masked-autoencoder.md), [Pretraining and fine-tuning](pretraining-and-fine-tuning.md), [Foundation models](foundation-models.md).

## The idea

Most learning needs **labels**: for each example, someone has to say what the right answer is (this photo shows a cat; this step is an anomaly). Labels are slow and costly to collect, while unlabeled data are often plentiful: text on the web, photos, years of sensor recordings.

Self-supervised learning uses "the data itself to generate supervisory signals, rather than relying on externally-provided labels" ([Self-supervised learning][wiki-ssl]). It invents a task whose answer is already in the data, a **pretext task**:

- **text:** hide some words, and predict them;
- **images:** hide some patches, and predict what they showed;
- **time series:** hide what comes next, or some steps in the middle, and predict them.

![Three pretext tasks. Text: "The cat ___ on the ___", with "sat" and "mat" to predict. Image: a picture with some square patches hidden, to predict. Time series: a rhythmic series whose last stretch is hidden, to predict](assets/pretext-tasks.png)

To solve these tasks well, the model has to learn how the data work: grammar and meaning for text, shapes and objects for images, rhythms and trends for series. That knowledge, not the pretext task itself, is what we are after.

## Three ways of learning, compared

| | Supervised | Unsupervised | Self-supervised |
|---|---|---|---|
| **Data** | examples with human labels | examples without labels | examples without labels |
| **Where the answer comes from** | the labels | there is no answer: the model looks for structure, such as groups | from the data themselves, by hiding or altering part of them |
| **Example** | photos labeled "cat" or "dog" | grouping customers by how they shop | predicting the hidden words of a sentence |
| **Typical use** | the final task | exploring data, finding groups or outliers | pre-training a model for later tasks |

Self-supervised learning is trained like supervised learning, with an input and a right answer for each example, but the answers come for free ([Self-supervised learning][wiki-ssl]).

## From raw data to training examples

How a pretext task turns one unlabeled series into many training examples:

![Top: one unlabeled series. Middle: task 1, predict what comes next: three windows of 12 steps, each followed by its next value, the answer. Bottom: task 2, fill in the gaps: a window with some steps hidden, the hidden steps being the answer](assets/pairs-from-series.png)

- **Predict what comes next:** slide a window along the series; each window is an input, and the value right after it is its answer. A series of 10,000 steps with a window of 12 gives almost 10,000 examples, each labeled by the data alone.
- **Fill in the gaps:** hide some steps of a window; the window with gaps is the input, the hidden steps are the answer. Hiding different steps each time gives more examples from the same window.

Forecasting models learn exactly the first way: the future of a series is in the data, so no one has to label it.

## Two families

### Masked modeling: rebuild what's hidden

Hide part of the input, and train the model to rebuild it:

- **BERT** (Bidirectional Encoder Representations from Transformers) hides words in a sentence and predicts them ([Transformer][wiki-tf]; [Self-supervised learning][wiki-ssl]);
- the [masked autoencoder](../models/masked-autoencoder.md) hides 75% of an image's patches and rebuilds their pixels ([he2022masked](../../literature/he2022masked.md), p. 1);
- for time series, PatchTST and other methods hide patches of a series ([wang2026deep](../../literature/wang2026deep.md), p. 14).

The error is measured on what was hidden: the model must have learned enough about the data to fill the gap.

### Contrastive learning: tell related from unrelated

Make two altered copies (**views**) of each example, e.g. two different crops of the same photo, and train the model so that ([Self-supervised learning][wiki-ssl]):

- **the two views of the same example** end up close together in the model's representation;
- **views of different examples** end up far apart.

![Before training, the two views of each of three photos (a cat, a car, a tree) are scattered far apart; after training, the two views of each photo are close together, and the three photos are far from each other](assets/contrastive.png)

The alterations decide what the model learns to ignore: if two crops of a cat must look alike, the model learns that position and framing don't change what the photo shows. The alterations "can involve introducing noise, cropping, rotation, or other transformations" ([Self-supervised learning][wiki-ssl]).

For time series, contrastive methods include TS2Vec and TS-TCC ([wang2026deep](../../literature/wang2026deep.md), p. 14).

| | Masked modeling | Contrastive learning |
|---|---|---|
| **Pretext task** | rebuild the hidden part | bring views of the same example together, push others apart |
| **Needs** | a way to hide parts of the input | a set of alterations that keep the meaning |
| **Examples** | BERT, masked autoencoder, PatchTST | TS2Vec, TS-TCC |

## What comes out, and how it's checked

The model's internal vectors for an input, its **representation**, are the product. They are judged on a real task, with labels, in one of two ways ([he2022masked](../../literature/he2022masked.md), p. 4):

- **linear probing:** freeze the model and train only a new last layer on top; it tests how directly useful the representation is;
- **fine-tuning:** train the whole model a little more on the real task ([pretraining and fine-tuning](pretraining-and-fine-tuning.md)).

The two can disagree: for the masked autoencoder they gave "largely *uncorrelated*" results, its features being "less linearly separable" but "stronger *non-linear* features" ([he2022masked](../../literature/he2022masked.md), p. 7). So a representation should be judged the way it will be used.

## Why it works, and its limits

- **It scales with data, not labels.** Any amount of raw text, images or recordings can be used.
- **The pretext task must be hard enough.** If the answer can be copied from nearby, the model learns little. Images are very redundant, since a missing patch can often be guessed from its neighbors, so the masked autoencoder hides 75% of them ([he2022masked](../../literature/he2022masked.md), pp. 1–2, p. 4).
- **The pretext task must fit the real task.** A model that learns to fill gaps in a series learns its rhythms; whether that helps detect a rare fault has to be checked.
- **It doesn't learn the real task by itself.** It gives a good starting point; the real task still needs a second step, usually with some labels ([Self-supervised learning][wiki-ssl]).

## Key points

- **Self-supervised learning** makes labels out of the data: hide a part and predict it, or alter it and recognize it.
- One unlabeled series gives many examples: each window and its next value, or a window with gaps and the hidden steps.
- Two families: **masked modeling** (rebuild what's hidden) and **contrastive learning** (views of the same example close, of different examples apart).
- The product is a **representation**, checked by **linear probing** or **fine-tuning**, which can disagree.
- It is the usual first step, **pre-training**, before learning the real task with fewer labels.

## Sources

- [Self-supervised learning (Wikipedia)][wiki-ssl]: definition, the two steps, contrastive learning, the alterations. Read on 2026-11-18.
- [Transformer (deep learning architecture) (Wikipedia)][wiki-tf]: BERT's masked-token task. Read on 2026-11-18.
- [he2022masked](../../literature/he2022masked.md): masked modeling on images, redundancy, the 75% ratio (pp. 1–2, p. 4), linear probing and fine-tuning (p. 4, p. 7).
- [wang2026deep](../../literature/wang2026deep.md): masked and contrastive self-supervised pre-training for time series (p. 14).

[wiki-ssl]: https://en.wikipedia.org/wiki/Self-supervised_learning
[wiki-tf]: https://en.wikipedia.org/wiki/Transformer_(deep_learning_architecture)
