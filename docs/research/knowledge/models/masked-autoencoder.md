# Masked autoencoder

**In one sentence:** a masked autoencoder hides most of its input, learns to rebuild the hidden parts from the few it can see, scored by its error on the hidden parts, and is then kept as a starting point for other tasks.

- **Builds on:** [Transformers](transformers.md), [Self-supervised learning](../learning/self-supervised-learning.md).
- **Used by:** [Pretraining and fine-tuning](../learning/pretraining-and-fine-tuning.md).

## The idea

The masked autoencoder (MAE) is a way to pre-train a transformer without labels, with a [self-supervised](../learning/self-supervised-learning.md) task: "we mask random patches of the input image and reconstruct the missing pixels" ([he2022masked](../../literature/he2022masked.md), p. 1).

1. **Cut the input into patches,** e.g. small squares of an image.
2. **Hide most of them at random:** 75% by default.
3. **Rebuild the hidden patches** from the visible ones.
4. **Score only the hidden patches:** the error is measured where the model had to guess.

![Top: a small picture of a house cut into 64 patches; the input with 75% of the patches hidden; the target, made of the hidden patches only. Bottom: the same on a time series cut into 8 patches of 12 steps, with 6 hidden: the visible patches are the input, the hidden ones the target](assets/mae-masking.png)

The method was designed for images ([he2022masked](../../literature/he2022masked.md), p. 1); the time-series row shows how the same idea carries over, by cutting a series into stretches of steps.

## Two parts: encoder and decoder

![The masked autoencoder in pre-training: the input split into patches; 75% hidden at random; the visible 25% go to the encoder, a large transformer; the decoder, a small transformer, takes the encoded patches plus placeholders for the hidden ones and rebuilds every patch; the error is measured on the hidden patches only](assets/mae-pipeline.png)

*Source: [assets/mae-pipeline.mmd](assets/mae-pipeline.mmd)*

| Part | What it sees | Its size | After pre-training |
|---|---|---|---|
| **Encoder** | only the visible patches | large: the model we want | **kept**, and used on whole, unmasked inputs |
| **Decoder** | the encoded patches, plus a placeholder for each hidden one | small and light | **thrown away** |

(From [he2022masked](../../literature/he2022masked.md), pp. 1, 3–4.)

### Both parts are transformer encoders

Despite the names, the encoder and the decoder are built the same way: both are stacks of the blocks of a [transformer encoder](transformers.md#the-encoder-layer), self-attention followed by a feed-forward network, each with normalization ([he2022masked](../../literature/he2022masked.md), pp. 3–4, p. 11). They differ only in size and in what they receive:

| | Encoder | Decoder |
|---|---|---|
| **Built from** | transformer encoder blocks | transformer encoder blocks |
| **Size, in the paper's large model** | 24 blocks, vectors of 1,024 numbers | 8 blocks, vectors of 512 numbers |
| **Its tokens** | the visible patches | the encoded visible patches plus a placeholder for each hidden one, each with its position |

(Sizes from [he2022masked](../../literature/he2022masked.md), p. 5.)

So "decoder" here means *the part that rebuilds the input*, not the [decoder of the original transformer](transformers.md#the-original-transformer-encoder-and-decoder). There is no causal mask: every token sees every other, hidden or visible, in both parts. And there is no encoder–decoder attention: the decoder receives the encoder's output vectors directly, as its own tokens. Everything is rebuilt at once, not one token at a time.

The placeholder is the same learned vector for every hidden patch; its position, added to it, tells the decoder which patch to rebuild ([he2022masked](../../literature/he2022masked.md), pp. 3–4).

The two parts are unequal on purpose:

- **The encoder never sees the placeholders,** only real patches. So it learns on the same kind of input it will get later, when nothing is hidden. Letting it see placeholders cut accuracy by 14 points, from 73.5% to 59.6%, when only a new last layer was trained on top ([he2022masked](../../literature/he2022masked.md), p. 5).
- **The encoder works on a quarter of the patches,** so pre-training is 3 times faster or more ([he2022masked](../../literature/he2022masked.md), p. 1).

## How the reconstruction error is computed

The decoder outputs, for every patch, a guess of its raw values: the pixels of an image patch, the steps of a stretch of a series ([he2022masked](../../literature/he2022masked.md), p. 4). The training error compares these guesses with the true values ([he2022masked](../../literature/he2022masked.md), p. 4):

1. **Take only the hidden patches.** The visible ones were given to the model, so rebuilding them proves nothing.
2. **For each value in them,** take the difference between the guess and the true value, and square it.
3. **Average** all these squared differences: this is the mean squared error (MSE) on the hidden patches.

### A worked example

Two hidden patches of four values each:

| | True values | Guessed values | Squared differences |
|---|---|---|---|
| Patch A | 1, 2, 3, 4 | 1, 3, 3, 2 | 0, 1, 0, 4 |
| Patch B | 5, 5, 5, 5 | 5, 4, 5, 5 | 0, 1, 0, 0 |

The error is the average of the eight squared differences: $(0+1+0+4+0+1+0+0)/8 = 0.75$. Patch A, guessed worse, contributes most of it.

As a formula, with $M$ the hidden patches, $P$ the number of values in a patch, $x_i$ the true values of patch $i$ and $\hat{x}_i$ the guesses:

$$\text{error} = \frac{1}{|M| \cdot P} \sum_{i \in M} \lVert \hat{x}_i - x_i \rVert^2$$

where $\lVert \cdot \rVert^2$ is the sum of the squared differences over the values of the patch. (The paper describes the error in words; this is the formula those words give.)

Training adjusts the weights of encoder and decoder to make this number smaller, batch after batch.

### The same on images

![Two rows. A normal picture of a house: the input with 75% of the patches hidden, a slightly blurry rebuild of the hidden patches, and the squared error per pixel, faint everywhere except along sharp edges; error 0.0025. The same picture with a dark stain on the grass: the rebuild shows normal grass where the stain was, and the error is bright on the stain's patch; error 0.0042](assets/mae-reconstruction-images.png)

Each row: the picture, the input with 75% of the patches hidden, the rebuild of the hidden patches, and the squared error of every pixel of the hidden patches (white where a patch was visible, so not scored). The rebuild is drawn by hand, as a slightly blurred copy of the normal picture, standing in for what a model that learned only normal pictures would produce.

- **The normal picture:** the rebuild is close but a little blurry, so the error is faint, a bit stronger along sharp edges such as the roof. The error on the hidden patches is 0.0025.
- **The picture with a defect,** a dark stain on the grass: the model rebuilds the grass it expects, not the stain, so the error is bright exactly on the stain's patch (framed). The error rises to 0.0042.

The second row is how the error becomes an anomaly score ([below](#using-the-reconstruction-error-as-an-anomaly-score)): the patch the model can't rebuild is the anomalous one. A patch is scored only when it is hidden, so scoring every patch of a picture takes several masks, each hiding different patches.

### Two details that matter

- **Only the hidden patches count.** Scoring every patch, visible ones included, gave slightly lower accuracy, about 0.5%; the choice is "purely result-driven" ([he2022masked](../../literature/he2022masked.md), p. 4). As a side effect, the model rebuilds visible patches worse than hidden ones, since it is never scored on them ([he2022masked](../../literature/he2022masked.md), p. 2).
- **The target can be normalized per patch.** Instead of the raw values, the model can be asked to rebuild each hidden patch after subtracting its own mean and dividing by its own spread ([he2022masked](../../literature/he2022masked.md), p. 4). The patch 10, 20, 30, 40 becomes about −1.34, −0.45, 0.45, 1.34: the model rebuilds the patch's shape, not its level or size. This version gave better results on images ([he2022masked](../../literature/he2022masked.md), p. 4).

## Why hide so much

In an image, a missing patch can often be guessed from its neighbors "with little high-level understanding" ([he2022masked](../../literature/he2022masked.md), pp. 1–2). Hiding only a few patches makes the task too easy; hiding 75% forces the model to understand the whole scene.

For comparison, BERT (Bidirectional Encoder Representations from Transformers), a language model, hides about 15% of the words of a sentence: text is dense with meaning, so each missing word is already hard to guess ([he2022masked](../../literature/he2022masked.md), pp. 1–2, p. 4).

**For time series, the right amount is an open question.** A smooth or periodic series is very redundant, a noisy one much less, so the share to hide has to be tuned on each kind of data ([he2022masked](../../literature/he2022masked.md) reports results on images only).

## What it gives

On ImageNet, a large vision transformer (ViT-L) pre-trained this way and then fine-tuned reaches 84.9% accuracy, against 82.5% for the same model trained from scratch on the labels ([he2022masked](../../literature/he2022masked.md), p. 4). How the pre-trained encoder is then adapted is the subject of [pretraining and fine-tuning](../learning/pretraining-and-fine-tuning.md).

## Using the reconstruction error as an anomaly score

The masked autoencoder was made for pre-training, and its paper never uses the error to find anomalies ([he2022masked](../../literature/he2022masked.md) reports image classification and transfer only). But any model trained to rebuild its input can be turned into an [anomaly detector](../anomaly-detection/methods.md): trained on normal data, it rebuilds normal data well and anomalies badly, so its reconstruction error is the **anomaly score** ([wu2023timesnet](../../literature/wu2023timesnet.md), p. 8).

On a time series, the usual recipe ([anon2026when](../../literature/anon2026when.md), p. 3):

1. **Slide a window** over the series, e.g. 12 steps at a time.
2. **Rebuild the window** with the model.
3. **Compute the error** of the window: the mean squared difference between the data and the rebuild.
4. **Give that error to the window's center:** it becomes the score of that step. Higher score, more anomalous.

![Three panels on a rhythmic series with one short bump. 1: the data and the reconstruction, which follows the normal rhythm and misses the bump. 2: the squared error at each step, near zero except at the bump. 3: the anomaly score, the mean error over a 12-step window given to its center, which rises clearly around the bump](assets/reconstruction-score.png)

In the figure, the reconstruction is drawn by hand as the plain rhythm, standing in for what a model that learned only normal behavior would rebuild. The error is near zero wherever the data follow the rhythm, and large on the bump; averaging over the window turns it into a smooth score, high around the anomaly.

The score is then judged without a threshold ([AUROC (area under the receiver operating characteristic curve)](../evaluation/auroc.md), [AUPRC (area under the precision-recall curve)](../evaluation/auprc.md)), or a threshold turns it into calls ([precision, recall and F1](../evaluation/precision-recall-f1.md)).

**A catch with normalization.** Many time-series models normalize each window before rebuilding it, then undo the normalization. Then the window's error is roughly the window's variance times the error on the normalized window ([anon2026when](../../literature/anon2026when.md), p. 6, Eq. 1). If the model rebuilds every normalized window about equally well, the score is little more than the window's variance: in one study, such a model did no better than simply scoring each window by its variance ([anon2026when](../../literature/anon2026when.md), pp. 5–6). For the same reason, a target normalized per patch hides anomalies that change only a patch's level or size ([normalization in time series](../time-series/data-preparation/normalization.md#in-anomaly-detection)).

## Key points

- A **masked autoencoder** hides most of the input (75%), rebuilds the hidden parts, and scores only those.
- The **encoder** sees only the visible patches and is **kept**; the small **decoder** rebuilds everything and is **thrown away**.
- Both are **stacks of transformer encoder blocks**: the "decoder" only rebuilds, with no causal mask and no encoder–decoder attention.
- Hiding a lot makes the task hard enough to learn real structure, and makes pre-training faster.
- The training error is the **mean squared error on the hidden patches only**; the target can be the raw values or each patch normalized.
- Designed for images; for time series, how much to hide must be tuned on the data.
- As an **anomaly score**, the reconstruction error of a sliding window goes to its center; with per-window normalization, it can reduce to the window's variance.

## Sources

- [he2022masked](../../literature/he2022masked.md): the method, and both parts built from transformer blocks (p. 1, pp. 3–4, p. 11), their sizes (p. 5), the reconstruction target and error, only on hidden patches, and the normalized target (pp. 2, 4), the placeholder test (p. 5), redundancy and the masking ratio (pp. 1–2, p. 4), the speed-up (p. 1), accuracy against training from scratch (p. 4).
- [wu2023timesnet](../../literature/wu2023timesnet.md): the reconstruction error as the anomaly score (p. 8).
- [anon2026when](../../literature/anon2026when.md): scoring sliding windows by reconstruction error (p. 3), and why per-window normalization makes the score close to the window's variance (pp. 5–6, Eq. 1).
