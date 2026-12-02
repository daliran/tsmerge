# Tokens and patching

**In one sentence:** before a transformer can read a series, the series must be cut into tokens, and there are three main ways to do it: one step of all channels per token (point-wise), a short stretch of one channel per token (patch-wise), or a whole channel per token (series-wise); the choice decides how many tokens there are, what attention compares, and what the model can and can't see.

- **Builds on:** [Transformers](../../models/transformers.md), [Time series](../time-series.md), [Windows](../data-preparation/windows.md).
- **Used by:** [Forecasting models](forecasting-models.md).

## Words used here

- **Token:** one unit of input that a transformer turns into a vector and compares with the others through attention ([transformers](../../models/transformers.md#the-idea)).
- **Look-back** (context), $L$: the number of past steps the model is given ([windows](../data-preparation/windows.md#windows-for-forecasting)).
- **Channel:** one variable of a multivariate series, also called variate ([time series](../time-series.md#univariate-and-multivariate)); $C$ is their number.
- **Patch:** a short stretch of consecutive steps of one channel; $P$ is its length, $S$ the stride between the starts of two patches.
- **$d_\text{model}$:** the length of the vector each token becomes.

## The idea

A transformer reads a list of tokens. For text, the choice is natural: words or pieces of words. A series has no words, so someone has to decide what one token is. The TSLib (Time-Series-Library) survey groups transformer forecasters by exactly this choice, the "token granularity": point-wise, patch-wise and series-wise ([wang2026deep](../../../literature/wang2026deep.md), p. 8, Figure 7).

An everyday comparison: to describe a week of weather to someone, you can read out every hourly reading one by one (point-wise), summarize each half day as a short shape, "warm and rising", "cool and flat" (patch-wise), or give one summary per instrument for the whole week: "temperature: mild, daily swings; wind: calm, one gust" (series-wise).

![The same 3-channel, 64-step series cut three ways. Point-wise: 64 tokens, each one step of all 3 channels, one highlighted at step 41. Patch-wise: 3 × 8 = 24 tokens, each 16 steps of one channel, patches starting every 8 steps, the last one reaching into 8 padded steps; one token, channel 2 steps 25 to 40, highlighted. Series-wise: 3 tokens, each a whole channel of 64 values, channel 2 highlighted](assets/token-kinds.png)

- **Point-wise (top):** a token is a vertical slice: the values of all channels at one step.
- **Patch-wise (middle):** a token is a horizontal piece of one channel; the bars under channel 2 are its 8 patches, every channel is cut the same way.
- **Series-wise (bottom):** a token is a whole row: one channel, all its steps.

| | Point-wise | Patch-wise | Series-wise |
|---|---|---|---|
| **One token is** | one step, all $C$ channels | $P$ consecutive steps of one channel | all $L$ steps of one channel |
| **Number of tokens** | $L$ | about $L/S$ per channel | $C$ |
| **Attention compares** | steps with steps | stretches of time with stretches of time, within a channel | channels with channels |
| **Examples** | Informer, Pyraformer, LogSparse | PatchTST, Crossformer | iTransformer |

(Groups and examples from [wang2026deep](../../../literature/wang2026deep.md), pp. 8–10, Table 2.)

## Point-wise: one step per token

**How it's embedded.** The $C$ values at step $t$ are multiplied by a learned matrix, from $C$ numbers to $d_\text{model}$; a position embedding is added, and often an embedding of the timestamp (hour, day, month) ([wang2026deep](../../../literature/wang2026deep.md), p. 9, Eq. 5):

$$\mathbf{h}_t = \mathrm{Projection}(\mathbf{x}_t) + \mathrm{PE}(t) + \mathrm{TE}(\text{timestamp}_t)$$

This copies how text is read, one word per token. Two problems come with it:

- **One step means little.** "A single time step does not have semantic meaning like a word in a sentence" ([Nie et al., 2023][patchtst], p. 1). A temperature of 21 °C says nothing until you know whether it was rising or falling.
- **Unrelated quantities are mixed into one vector.** The values of one step are "completely different physical meanings recorded by inconsistent measurements", e.g. a temperature and a power load, yet they are "embedded into one token"; and the token is too local, with "excessively local receptive field" ([Liu et al., 2024][itransformer], p. 2).
- **Cost.** With $L$ tokens, attention compares $L^2$ pairs. Several point-wise models were designed mainly to reduce that cost ([wang2026deep](../../../literature/wang2026deep.md), p. 9).

## Patch-wise: a stretch of steps per token

### How patches are cut

Each channel is cut into patches of length $P$, a new one starting every $S$ steps, the same mechanism as [sliding windows](../data-preparation/windows.md#the-two-parameters-window-size-and-stride), at a smaller scale. PatchTST first repeats the last value $S$ times at the end, so the last steps get a full patch; the number of patches is then ([Nie et al., 2023][patchtst], p. 4)

$$N = \left\lfloor \frac{L - P}{S} \right\rfloor + 2$$

### A worked example by hand

A channel of $L = 8$ steps, $x_1, \dots, x_8$, with $P = 4$ and $S = 2$:

1. Pad with $S = 2$ copies of the last value: $x_1, \dots, x_8, x_8, x_8$.
2. Cut a patch of 4 every 2 steps: $(x_1, x_2, x_3, x_4)$, $(x_3, x_4, x_5, x_6)$, $(x_5, x_6, x_7, x_8)$, $(x_7, x_8, x_8, x_8)$.
3. Check with the formula: $\lfloor (8 - 4)/2 \rfloor + 2 = 2 + 2 = 4$ patches.

Neighboring patches share $P - S = 2$ steps.

### A worked example at full size

The setting of PatchTST/64: look-back $L = 512$, patch length $P = 16$, stride $S = 8$ ([Nie et al., 2023][patchtst], p. 6).

| Quantity | Computation | Value |
|---|---|---|
| Patches per channel | $\lfloor (512 - 16)/8 \rfloor + 2 = 62 + 2$ | **64**, the "64 words" of the paper's title |
| Patch $k$ covers | steps $8(k-1) + 1$ to $8(k-1) + 16$ | patch 1: steps 1–16; patch 2: 9–24; patch 64: 505–512 plus 8 padded copies of step 512 |
| Attention pairs per channel | $64^2$ | **4,096** |
| Point-wise, for comparison | $512^2$ | **262,144**: 64 times more |
| Embedding matrix | 16 numbers in, $d_\text{model}$ out | with $d_\text{model} = 128$: $16 \times 128 = 2{,}048$ weights, shared by all patches |

With $L = 336$, the default look-back, the same formula gives $\lfloor 320/8 \rfloor + 2 = 42$ patches: PatchTST/42 ([Nie et al., 2023][patchtst], p. 6). ($d_\text{model} = 128$ is an illustrative value.)

![Top: one channel of 512 steps with its 64 patches drawn as bars under it, in two rows because they overlap; the last patch, in red, reaches into the 8 padded steps. Bottom: a zoom on steps 1 to 40 with patch 1 covering steps 1 to 16, patch 2 steps 9 to 24, patch 3 steps 17 to 32, patch 4 steps 25 to 40](assets/patching-512.png)

- **Top:** 64 patches cover the 512 steps; each step sits in two patches, except at the edges.
- **Bottom:** each patch starts 8 steps after the previous one and shares 8 steps with it.

### How a patch is embedded

Each patch of $P$ values is multiplied by a learned matrix from $P$ numbers to $d_\text{model}$, and a learned position vector is added for each of the $N$ positions ([Nie et al., 2023][patchtst], p. 4; [wang2026deep](../../../literature/wang2026deep.md), p. 9, Eq. 6). This is the same move as cutting an image into 16 × 16 squares in the vision transformer, which PatchTST cites as its inspiration ([Nie et al., 2023][patchtst], p. 3); a small worked embedding of a patch is in [transformers](../../models/transformers.md#a-worked-example-on-a-time-series).

### What patching buys

PatchTST names "three-fold" benefits ([Nie et al., 2023][patchtst], p. 1):

- **Local meaning:** a patch is a shape (rising, a peak, flat), not an isolated number: "local semantic information is retained in the embedding".
- **Cost:** with about $L/S$ tokens instead of $L$, "computation and memory usage of the attention maps are quadratically reduced".
- **Longer history:** for the same cost, the model "can attend longer history". On the Traffic dataset at horizon 96, going from a look-back of 96 to 336 steps lowered the error (MSE, mean squared error) from 0.518 to 0.397, and patching the 336 steps into 42 tokens lowered it further to 0.367, while training ran up to 22 times faster ([Nie et al., 2023][patchtst], p. 2, Table 1).

### Channel independence

Patch-wise models usually also choose what goes into a token across channels. PatchTST defines the two options ([Nie et al., 2023][patchtst], p. 2):

- **Channel-mixing:** a token holds information from several channels, as a point-wise token does.
- **Channel-independence:** "each input token only contains information from a single channel". Each channel is passed through the same transformer, with the same weights, as if it were a separate univariate series.

| | Channel-independent | Channel-mixing |
|---|---|---|
| **Sees** | each channel's own past | all channels together |
| **Can't see** | that one channel moves another, except through the shared weights | — |
| **Number of channels** | free: the same model can read 7 or 862 channels, or a different number in pre-training and later ([Nie et al., 2023][patchtst], p. 5) | fixed by the embedding |
| **Data needed** | less: it "only focus[es] on learning information along the time axis" | more, to learn time and channels "jointly and appropriately" |
| **Overfitting** | "less likely" | shows it "after a few initial epochs" in PatchTST's tests |

(Last two rows: [Nie et al., 2023][patchtst], Appendix A.7.1, p. 21.)

Intuitively a channel-mixing model should win, having more information; PatchTST reports the opposite on its benchmarks, and leaves modeling "the cross-channel dependencies properly" as future work ([Nie et al., 2023][patchtst], p. 9, p. 20). Crossformer, also patch-wise, adds a second attention across channels ([wang2026deep](../../../literature/wang2026deep.md), p. 10).

## Series-wise: a whole channel per token

**How it's embedded.** iTransformer turns each channel's whole look-back, $L$ numbers, into one vector of length $d_\text{model}$; the survey calls this a trainable linear projector, the paper implements it as a small multilayer perceptron (MLP) ([wang2026deep](../../../literature/wang2026deep.md), p. 10, Eq. 8; [Liu et al., 2024][itransformer], p. 4).

The roles of the transformer's parts are then "inverted" ([Liu et al., 2024][itransformer], pp. 2–5):

- **Attention** compares channels: its score map, $C \times C$, "exhibits the multivariate correlations between paired variate tokens".
- **The feed-forward network** works on each channel's vector alone, and learns the shape of each series over time.
- **No position embedding:** order in time now lives inside each token, "implicitly stored in the neuron permutation of the feed-forward network".
- **Any number of channels:** "the token number can vary from training to inference".

**What it sees and misses.** Time is handled only inside each token, by the embedding and feed-forward layers; attention never compares one moment with another. Relations between channels, the part channel independence gives up, become the main thing attention looks at.

**Cost.** The number of tokens is $C$, not $L$: cheap for 7 channels (49 pairs), expensive for 862 (743,044 pairs). On Traffic, with 862 channels and a look-back of 96, the authors note that a point-wise transformer, with 96 tokens, is the more efficient one ([Liu et al., 2024][itransformer], p. 17).

## The cost in one figure

![Left: the number of tokens against the look-back length from 96 to 2048: point-wise grows as L, reaching 512 at L equal to 512; patch-wise with patch 16 and stride 8 grows about eight times slower, 64 at 512; series-wise is flat, at 7 or 862 depending on the number of channels. Right: the same squared, the attention pairs: 262,144 point-wise and 4,096 patch-wise at L equal to 512, flat at 49 or 743,044 series-wise](assets/token-cost.png)

- **Point-wise and patch-wise** grow with the look-back; patching divides the tokens by about the stride, so the pairs by about its square.
- **Series-wise** doesn't depend on the look-back at all, only on the number of channels: a long history is free, a wide dataset is not.

## What attention can't see on its own

Whatever the token, attention treats its input as a set: shuffle the tokens and each one gathers the same information ([transformers](../../models/transformers.md#position)). For a series, where order is everything, this is a known criticism: self-attention is "permutation-invariant and 'anti-order' to some extent", and positional encodings recover order only in part ([Zeng et al., 2022][dlinear], p. 1). Each token kind answers it differently:

- **point-wise and patch-wise** add a position embedding to every token;
- **series-wise** puts the whole time order inside each token, so attention needs none.

## Other ways to make tokens

Time-series foundation models use the same ideas, plus one more ([anon2026when](../../../literature/anon2026when.md), p. 4, Table 1; p. 15):

- **patches:** Chronos-Bolt, TimesFM, MOMENT;
- **single values:** Time-MoE;
- **discrete tokens:** Chronos-t5 maps each value to one of a fixed set of bins, like a vocabulary of words, the only family in that comparison to do so.

More in [foundation models](../../learning/foundation-models.md#for-time-series).

## Key points

- A transformer reads tokens; for a series, a token can be **one step of all channels** (point-wise), **a patch of one channel** (patch-wise) or **a whole channel** (series-wise).
- **Point-wise:** $L$ tokens, each a single, meaningless-on-its-own step mixing unrelated channels; attention costs $L^2$.
- **Patch-wise:** about $L/S$ tokens per channel, $N = \lfloor (L-P)/S \rfloor + 2$; with $L = 512$, $P = 16$, $S = 8$: 64 tokens and 4,096 pairs instead of 262,144. Each token is a local shape.
- **Channel independence** runs every channel through the same model on its own: robust, flexible in the number of channels, but blind to how channels drive each other.
- **Series-wise:** $C$ tokens; attention compares channels, time lives inside each token; cost grows with the number of channels, not the look-back.
- Attention ignores order, so order comes from position embeddings or from inside the token.

## Sources

- Nie, Y., Nguyen, N. H., Sinthong, P., & Kalagnanam, J. (2023), [A Time Series is Worth 64 Words: Long-term Forecasting with Transformers][patchtst], ICLR 2023, arXiv:2211.14730 (v2): patching and its benefits (pp. 1–2, Table 1), channel-mixing and channel-independence (p. 2), the vision transformer as inspiration (p. 3), the number of patches, padding and patch embedding (p. 4), different numbers of channels (p. 5), PatchTST/64 and PatchTST/42 (p. 6), cross-channel dependencies as future work (p. 9), why channel independence works (Appendix A.7, pp. 20–21). Read on 2026-12-02.
- Liu, Y., Hu, T., Zhang, H., Wu, H., Wang, S., Ma, L., & Long, M. (2024), [iTransformer: Inverted Transformers are Effective for Time Series Forecasting][itransformer], ICLR 2024, arXiv:2310.06625 (v4): criticism of point-wise tokens (p. 2), the inverted embedding, attention, feed-forward network, no position embedding, variable number of channels (pp. 4–5), efficiency on Traffic (Appendix, p. 17). Read on 2026-12-02.
- Zeng, A., Chen, M., Zhang, L., & Xu, Q. (2022), [Are Transformers Effective for Time Series Forecasting?][dlinear], arXiv:2205.13504 (v3): self-attention as permutation-invariant (p. 1). Read on 2026-12-02.
- [wang2026deep](../../../literature/wang2026deep.md): the three token granularities and their models (pp. 8–10, Figure 7, Table 2), point-wise, patch and series embeddings (Eqs. 5, 6, 8), point-wise models reducing attention cost (p. 9), Crossformer (p. 10).
- [anon2026when](../../../literature/anon2026when.md): tokenization in time-series foundation models (Table 1, p. 4; p. 15).

[patchtst]: https://arxiv.org/abs/2211.14730
[itransformer]: https://arxiv.org/abs/2310.06625
[dlinear]: https://arxiv.org/abs/2205.13504
