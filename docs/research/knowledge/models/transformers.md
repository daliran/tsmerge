# Transformers

**In one sentence:** a transformer cuts its input into tokens, turns each into a vector, and, layer after layer, lets every token look at the others and take what it needs from them (self-attention), so that each vector ends up describing its token in context.

- **Builds on:** nothing: a starting point.
- **Used by:**
  - [Masked autoencoder](masked-autoencoder.md)
  - [Tokens and patching](../time-series/models/tokens-and-patching.md)
  - [Forecasting models](../time-series/models/forecasting-models.md)
  - [Foundation models](../learning/foundation-models.md)

## The idea

The transformer was introduced in 2017 for translating text, as a network "based solely on attention mechanisms" ([Vaswani et al., 2017][vaswani]). It is now used for text, images, sound and time series ([Transformer][wiki-tf]).

It works in three steps ([Transformer][wiki-tf]):

1. **Cut the input into tokens:** words or pieces of words for text, small squares (patches) for an image, single steps or short stretches for a time series.
2. **Turn each token into a vector,** a list of numbers the network can compute with.
3. **Let the tokens look at each other,** layer after layer, so that each one is "contextualized" by the others: the important tokens are amplified, the less important ones toned down.

The result is one vector per token that now carries its context. In "the bank of the river", the vector for "bank" ends up different from the one in "the bank closed my account": the surrounding words changed it.

## Embeddings: from input to vectors

A network computes with numbers, not with words or pictures. So the first step turns every token into a vector, a list of numbers of a fixed length, called $d_\text{model}$: 512 in the original transformer ([Vaswani et al., 2017][vaswani], Sections 3.1, 3.4). This vector is the token's **embedding**.

An embedding is learned. At the start of training the vectors are random; training adjusts them, together with the rest of the network, so that they carry what the task needs. For words, the result is that "words that are closer in the vector space are expected to be similar in meaning" ([Word embedding][wiki-we]).

How the embedding is made depends on the kind of input:

![Three lanes. Text: a word, e.g. cat, is looked up by its number in the vocabulary, and that row of a learned table is its vector. Image: a patch of pixels, laid out as one list, is multiplied by a learned matrix. Time series: a patch of steps, e.g. 0.2, 0.5, 0.9, 0.4, is multiplied by a learned matrix. Each lane ends with a vector of d_model numbers](assets/embedding-types.png)

*Source: [assets/embedding-types.mmd](assets/embedding-types.mmd)*

| Input | One token is | How it becomes a vector |
|---|---|---|
| **Text** | a word or a piece of a word | each word of the vocabulary has a number; a learned **table** has one row per word, and the token's vector is its row ([Transformer][wiki-tf]) |
| **Image** | a small square of pixels (a patch) | the patch's pixel values, laid out as one list, are multiplied by a learned **matrix** ([he2022masked](../../literature/he2022masked.md), p. 3) |
| **Time series, step by step** | one time step | the values of all channels at that step are multiplied by a learned matrix; information such as the hour or the day can be embedded and added ([wang2026deep](../../literature/wang2026deep.md), p. 9, Eq. 5) |
| **Time series, patch by patch** | a stretch of consecutive steps of one channel | the stretch's values are multiplied by a learned matrix ([wang2026deep](../../literature/wang2026deep.md), p. 9, Eq. 6) |
| **Time series, channel by channel** | a whole channel, all its steps | all its values are multiplied by a learned matrix ([wang2026deep](../../literature/wang2026deep.md), p. 10, Eq. 8) |

**Why a table for words and a matrix for numbers.** A word has no numbers of its own: "cat" is just item 3 of the vocabulary, so it gets an arbitrary row that training shapes. A patch already is a list of numbers, so a matrix can map those numbers to the vector, and similar patches get similar vectors from the start. (Looking up a row is the same as multiplying a matrix by a list of zeros with a single 1 at the word's position ([Transformer][wiki-tf]).)

### A worked example on a time series

A patch of four steps, 0.2, 0.5, 0.9, 0.4, and a tiny matrix that maps four numbers to three (in a real model, $d_\text{model}$ is in the hundreds, and the matrix is learned):

| Output number | Weights on the four steps | Result |
|---|---|---|
| 1 | 1, 1, 1, 1 | 0.2 + 0.5 + 0.9 + 0.4 = **2.0**: the overall level |
| 2 | 0, 0, 1, 1 | 0.9 + 0.4 = **1.3**: the second half |
| 3 | 1, −1, 0, 0 | 0.2 − 0.5 = **−0.3**: the change at the start |

The patch becomes the vector (2.0, 1.3, −0.3). Here the weights were picked to be readable; a trained model learns its own, in whatever combinations help the task.

**What an embedding doesn't know yet:** its context. "Bank" gets the same starting vector in "the bank of the river" and "the bank closed my account", and a patch gets the same vector wherever it sits. Position is added [next](#position), and context comes from attention.

## Attention: looking at the others

Attention is how one token gathers information from the others. Each token plays three roles, each obtained by multiplying its vector by a learned matrix ([Transformer][wiki-tf]; [D2L, 11.1][d2l-qkv]):

| Role | Question it answers |
|---|---|
| **Query** | what am I looking for? |
| **Key** | what do I offer? |
| **Value** | what do I pass on, if chosen? |

For one token, attention takes four steps ([Vaswani et al., 2017][vaswani], Section 3.2.1):

1. **Compare:** multiply its query with the key of every token (a dot product). The more they match, the higher the score.
2. **Scale:** divide every score by $\sqrt{d_k}$, the square root of the length of a key.
3. **Turn into weights:** the softmax makes the scores positive and adding up to 1.
4. **Mix:** the output is the weighted average of the values.

### A worked example

One query and three tokens, with keys of length 2 and, to keep it readable, values that are single numbers:

| Token | Key | Value | Score: query · key | Scaled: ÷ √2 | Weight (softmax) |
|---|---|---|---|---|---|
| 1 | (1, 0) | 10 | 2 | 1.41 | 0.45 |
| 2 | (0, 1) | 50 | 0 | 0 | 0.11 |
| 3 | (1, 1) | 30 | 2 | 1.41 | 0.45 |

The query is (2, 0). Tokens 1 and 3 match it best and share most of the weight; token 2 doesn't match and gets little.

The output is $0.45 \cdot 10 + 0.11 \cdot 50 + 0.45 \cdot 30 \approx 23$: mostly the values of tokens 1 and 3, a little of token 2's.

**Why scale.** With long keys, dot products get large, which pushes the softmax to give almost all the weight to one token and slows learning; dividing by $\sqrt{d_k}$ keeps the scores in a workable range ([Vaswani et al., 2017][vaswani], Section 3.2.1).

### For all tokens at once

Stacking the queries, keys and values of all tokens as the rows of matrices $Q$, $K$, $V$, attention is one formula ([Vaswani et al., 2017][vaswani], Section 3.2.1):

$$\mathrm{Attention}(Q, K, V) = \mathrm{softmax}\!\left(\frac{Q K^\top}{\sqrt{d_k}}\right) V$$

$QK^\top$ is a table of scores, one row per token looking (query) and one column per token looked at (key). The softmax turns each row into weights.

When the queries, keys and values all come from the same tokens, it's **self-attention**: the tokens of one input look at each other ([D2L, 11.6][d2l-self]).

### An example on a time series

![Top: an hourly series with a daily rhythm over four days, with step 80 marked as the query. Bottom: the attention weights of step 80 over all steps: four bumps, at the same hour of each day](assets/attention-on-series.png)

Each hourly step is a token whose vector says what time of day it is. Step 80 (the query) compares itself with every step, and its weights land on the steps at the same hour on every day.

The whole table of weights, every step against every step, shows the same pattern for all of them:

![Left: the attention matrix of the hourly series, 96 steps by 96: each row, a step looking, has its weight on diagonal stripes 24 steps apart, the same hour on other days. Right: the same with a causal mask: everything to the right of the diagonal is zero, each step looks only at itself and the steps before](assets/attention-matrix.png)

- **Left:** every step looks at every step; the stripes, 24 steps apart, are the same hour on other days.
- **Right:** the same with a **causal mask**, explained [below](#the-original-transformer-encoder-and-decoder): each step can look only at itself and the steps before.

In both figures the matrices are set by hand to show the mechanism; in a real transformer they are learned, and the model finds by itself what each token should look for.

## Several heads

One attention gives one weighted average per token, which can mix different kinds of information into a blur. So a transformer runs several attentions side by side, called **heads** ([Vaswani et al., 2017][vaswani], Section 3.2.2):

1. each head has its own query, key and value matrices, working on shorter vectors;
2. all heads run in parallel, each producing its own output per token;
3. the outputs are joined end to end and multiplied by one more learned matrix, back to length $d_\text{model}$.

This lets the model "jointly attend to information from different representation subspaces at different positions" ([Vaswani et al., 2017][vaswani], Section 3.2.2): each head can learn to look for something different, e.g. one for the same hour on other days, another for the steps just before.

The original transformer uses 8 heads of length 64 each ($8 \times 64 = 512$), so the total cost is about the same as one head of full length ([Vaswani et al., 2017][vaswani], Section 3.2.2).

## Position

Attention on its own ignores order: shuffle the tokens, and each one gathers the same information ([D2L, 11.6][d2l-self]). For a sentence or a series, order matters.

So a **positional encoding** is added to each token's vector before the first layer: a vector that depends only on the token's position ([Vaswani et al., 2017][vaswani], Section 3.5).

- **Fixed:** made from sines and cosines of different frequencies, the original choice.
- **Learned:** a vector per position, learned like the other weights.

The two "produced nearly identical results" in the original paper; the fixed one was kept because it may work on sequences longer than those seen in training ([Vaswani et al., 2017][vaswani], Section 3.5).

## The encoder layer

The transformer stacks identical **layers**: 6 in the original ([Vaswani et al., 2017][vaswani], Section 3.1). Each layer has two parts:

- **multi-head self-attention:** the tokens exchange information;
- **a feed-forward network:** each token is then processed on its own, by the same small network: two learned linear maps with a simple non-linearity in between. In the original, it widens each vector from 512 to 2048 numbers and back ([Vaswani et al., 2017][vaswani], Section 3.3).

Attention mixes information across tokens; the feed-forward network works on what each token has gathered.

Around each part come two more steps ([Vaswani et al., 2017][vaswani], Section 3.1):

- **add:** the part's input is added to its output (a residual connection), so a layer only has to learn a correction to what it receives, which makes deep stacks easier to train;
- **normalize:** each vector is rescaled to a standard range (layer normalization).

![The transformer encoder: input, tokens, plus position, then a layer of self-attention, add and normalize, feed-forward network, add and normalize, repeated N times, then one output vector per token](assets/transformer-encoder.png)

*Source: [assets/transformer-encoder.mmd](assets/transformer-encoder.mmd)*

Each layer refines the vectors: after one layer a token knows about its neighbors, after several it can carry information gathered across the whole input.

## The original transformer: encoder and decoder

The transformer was built to translate: read a sentence in one language, write it in another. So it has two stacks ([Vaswani et al., 2017][vaswani], Section 3.1, Figure 1):

![The transformer architecture: on the left, the encoder: input embedding plus positional encoding, then N times multi-head attention, add and norm, feed forward, add and norm. On the right, the decoder: output embedding (outputs shifted right) plus positional encoding, then N times masked multi-head attention, add and norm, multi-head attention over the encoder's output, add and norm, feed forward, add and norm; then linear and softmax, giving output probabilities](assets/transformer-architecture.png)

*Figure 1 of [Vaswani et al., 2017][vaswani], "The Transformer - model architecture", reproduced with the permission granted in the paper: "Provided proper attribution is provided, Google hereby grants permission to reproduce the tables and figures in this paper solely for use in journalistic or scholarly works."*

| | Encoder (left) | Decoder (right) |
|---|---|---|
| **Its job** | read the whole input | write the output, one token at a time |
| **Its input** | the input tokens, e.g. the English sentence | the output written so far, e.g. the start of the Italian sentence ("outputs, shifted right") |
| **Parts of each layer** | self-attention, feed-forward network | **masked** self-attention, attention **over the encoder's output**, feed-forward network |
| **What each token can look at** | every input token, before and after | itself and the output tokens before it, plus every input token |
| **Its output** | one vector per input token | after a final linear layer and softmax, the probability of every possible next token |

(From [Vaswani et al., 2017][vaswani], Sections 3.1, 3.2.3, 3.4.)

**The three attentions** ([Vaswani et al., 2017][vaswani], Section 3.2.3):

- **encoder self-attention:** the input tokens look at each other, freely;
- **decoder masked self-attention:** the output tokens look at each other, but only backwards;
- **encoder–decoder attention:** the queries come from the decoder, the keys and values from the encoder's output, so that each output token can look at the whole input. This is how the decoder reads the sentence it is translating.

### Translating, step by step

To translate "I am happy" into Italian:

1. **The encoder reads** "I am happy" once, and outputs one vector per word.
2. **The decoder starts** from a special start token, looks at the encoder's vectors, and gives the probability of every word as the first one: "Sono" is the most likely.
3. **It continues** from "start, Sono", and predicts "felice".
4. **Then** from "start, Sono, felice", and predicts the end token: the translation is done.

Each new word is fed back as input for the next step: the decoder writes one token at a time ([Transformer][wiki-tf]).

**The causal mask.** In training the whole target sentence is known, so all positions are computed at once, in parallel. To keep the decoder from cheating by looking at the word it must predict, the scores for later tokens are set to minus infinity before the softmax, which gives them weight zero ([Vaswani et al., 2017][vaswani], Sections 3.1, 3.2.3; [Transformer][wiki-tf]). The right half of the [attention matrix](#an-example-on-a-time-series) above shows the result: nothing to the right of the diagonal.

### Encoder only, decoder only, or both

Many models since keep only one of the two stacks:

| Kind | What each token can look at | Typical use | Examples |
|---|---|---|---|
| **Encoder only** | every token, before and after | understanding a whole input: classify it, rebuild hidden parts | BERT (Bidirectional Encoder Representations from Transformers) ([Transformer][wiki-tf]); PatchTST, iTransformer for time series ([wang2026deep](../../literature/wang2026deep.md), Table 2, p. 9) |
| **Decoder only** | itself and the tokens before, never after | generating: predict the next token, again and again | the GPT models (generative pre-trained transformers) ([Transformer][wiki-tf]) |
| **Encoder and decoder** | the decoder also looks at the encoder's output | turning one sequence into another | the original transformer, for translation ([Vaswani et al., 2017][vaswani]) |

## What comes out, and what is learned

**The output** is one vector per token, of length $d_\text{model}$. A small final layer turns it into what the task needs ([Transformer][wiki-tf]):

- **one answer per token:** e.g. the next word, or the values of a hidden patch, computed from each token's vector;
- **one answer for the whole input:** e.g. a class, computed from the average of all the vectors, or from one extra token added for that purpose ([he2022masked](../../literature/he2022masked.md), p. 11).

**What is learned:** the vectors for the tokens; the query, key, value and output matrices of every head of every layer; the feed-forward networks; the normalization settings. All are trained together, by gradient descent, on the task's error.

**How big:** the original transformer had about 65 million weights in its base version and 213 million in its big one ([Vaswani et al., 2017][vaswani], Table 3); a large vision transformer has about 304 million ([he2022masked](../../literature/he2022masked.md), p. 12).

## Strengths and costs

- **Any distance in one step:** two tokens far apart are compared directly, in a single layer: self-attention "has the shortest maximum path length" ([D2L, 11.6][d2l-self]).
- **Parallel:** all tokens are processed at once, so training is faster than with networks that read one token at a time ([D2L, 11.6][d2l-self]; [Vaswani et al., 2017][vaswani]).
- **Cost grows with the square of the length:** every token is compared with every other. With 512 tokens that's 262,144 pairs per head and layer; with 1,024 tokens, over a million. That makes it "prohibitively slow for very long sequences" ([D2L, 11.6][d2l-self]). One reason time-series models group steps into patches is to have fewer tokens ([tokens and patching](../time-series/models/tokens-and-patching.md)).

## In time series

The main design question for time series is what one token is: a single step, a patch of steps, or a whole channel. Forecasting benchmarks find transformer-based models among the best, e.g. iTransformer and PatchTST ([wang2026deep](../../literature/wang2026deep.md), p. 1). More in [tokens and patching](../time-series/models/tokens-and-patching.md) and [forecasting models](../time-series/models/forecasting-models.md).

## Key points

- A transformer cuts the input into **tokens** and turns each into a learned vector, its **embedding** (a table row for a word, a learned matrix for a patch), then lets the tokens look at each other, layer after layer.
- **Attention:** each token's **query** is compared with every **key**; the scores are scaled, turned into weights by the softmax, and used to average the **values**.
- Several **heads** look for different things in parallel; a **positional encoding** tells the tokens where they are.
- Each **layer** has self-attention (tokens exchange information) and a **feed-forward network** (each token on its own), each followed by add and normalize.
- The original transformer has an **encoder** (reads the whole input) and a **decoder** (writes the output one token at a time, looking backwards and at the encoder); many models keep only one.
- It links distant tokens directly and trains in parallel, but its cost grows with the **square** of the number of tokens.

## Sources

- Vaswani, A., et al. (2017), [Attention Is All You Need][vaswani], arXiv:1706.03762 (v7): the architecture and Figure 1, reproduced with the paper's permission (Section 3.1), scaled dot-product attention and why to scale (Section 3.2.1), multi-head attention (Section 3.2.2), the causal mask (Sections 3.1, 3.2.3), the feed-forward network (Section 3.3), embeddings (Section 3.4), positional encoding (Section 3.5), model sizes (Table 3). Read on 2026-11-18.
- [Word embedding (Wikipedia)][wiki-we]: what an embedding is, and similar meanings close together. Read on 2026-11-18.
- [Transformer (deep learning architecture) (Wikipedia)][wiki-tf]: tokens, embedding by a lookup table, generation one token at a time, contextualization, queries, keys and values, encoder-only and decoder-only models, masked attention, output layers. Read on 2026-11-18.
- Zhang, A., Lipton, Z. C., Li, M., & Smola, A. J., *Dive into Deep Learning* (D2L): [Section 11.1, Queries, Keys, and Values][d2l-qkv], [Section 11.6, Self-Attention and Positional Encoding][d2l-self], [Section 11.7, The Transformer Architecture][d2l-tf]: attention as a weighted average, self-attention, order, path length, quadratic cost. Read on 2026-11-18.
- [wang2026deep](../../literature/wang2026deep.md): step, patch and channel embeddings (pp. 9–10, Eqs. 5, 6, 8), encoder-only time-series models (Table 2, p. 9), transformer-based models in benchmarks (p. 1).
- [he2022masked](../../literature/he2022masked.md): linear patch embedding (p. 3), class token or average pooling (p. 11), model size (p. 12).

[vaswani]: https://arxiv.org/abs/1706.03762
[wiki-tf]: https://en.wikipedia.org/wiki/Transformer_(deep_learning_architecture)
[wiki-we]: https://en.wikipedia.org/wiki/Word_embedding
[d2l-qkv]: https://d2l.ai/chapter_attention-mechanisms-and-transformers/queries-keys-values.html
[d2l-self]: https://d2l.ai/chapter_attention-mechanisms-and-transformers/self-attention-and-positional-encoding.html
[d2l-tf]: https://d2l.ai/chapter_attention-mechanisms-and-transformers/transformer.html
