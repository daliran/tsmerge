# Parameter-efficient fine-tuning

**In one sentence:** instead of training every weight of a pre-trained model, parameter-efficient fine-tuning trains only a small part of it (the last layers, small added modules, or a small change to some weight matrices) and keeps the rest frozen, getting close to full fine-tuning at a fraction of the cost.

- **Builds on:** [Training neural networks](training-neural-networks.md), [Pretraining and fine-tuning](pretraining-and-fine-tuning.md).
- **Used by:** [Task arithmetic](continual-learning/model-merging/task-arithmetic.md).

## The problem

[Full fine-tuning](pretraining-and-fine-tuning.md#how-much-of-the-model-to-change) changes every weight of the model. For a large model and many tasks, that is costly:

- **storage:** "an entire new model is required for every task" ([Houlsby et al., 2019][houlsby]). With a model of 175 billion weights, keeping one fine-tuned copy per task is "prohibitively expensive" ([Hu et al., 2021][lora]);
- **memory while training:** every trained weight also needs its gradient and the optimizer's running values kept in memory; frozen weights need neither ([Hu et al., 2021][lora], Section 1).

Parameter-efficient fine-tuning changes only a small part, and **freezes** the rest: frozen weights are "not changed during backpropagation", i.e. they stay as pre-trained ([Fine-tuning][wiki-ft]). Only the small trained part is stored per task; the large frozen model is shared by all tasks.

## The options

![Four stacks of layers, from the input at the bottom. Full fine-tuning: every layer trained. Partial: only the last two layers trained. Linear probing: only a new last layer trained. Adapters or LoRA (low-rank adaptation): every layer frozen, with a small trained part added beside each](assets/peft-options.png)

| Option | What is trained | The rest |
|---|---|---|
| **Full fine-tuning** | every weight | — |
| **Partial fine-tuning** | the last few layers | frozen |
| **Linear probing** | only a new last layer | frozen |
| **Biases only** | only the bias vectors, the small offsets added in each layer | frozen |
| **Adapters** | small modules inserted in each layer | frozen |
| **LoRA** (low-rank adaptation) | a small low-rank change to some weight matrices | frozen |

(From [Fine-tuning][wiki-ft]; [Foundation model][wiki-fm]; [Houlsby et al., 2019][houlsby]; [Hu et al., 2021][lora].)

### Partial fine-tuning, linear probing, biases only

Train only the last layers, or only a new last layer. In convolutional networks, for example, the first layers capture low-level features (edges, textures) and the later ones features closer to the task, so the later ones are the ones to adapt ([Fine-tuning][wiki-ft]). To save time and space, some adapt "only the last neural layer or only the bias vectors" ([Foundation model][wiki-fm]).

### Adapters

An **adapter** is a small module inserted inside each layer of the frozen model; only the adapters (and the new last layer) are trained ([Houlsby et al., 2019][houlsby], Section 2):

1. **Down:** a learned map shrinks each token's vector from $d$ numbers to a few, $m$: the **bottleneck**.
2. **Non-linearity:** a simple non-linear function.
3. **Up:** a learned map brings it back to $d$ numbers.
4. **Shortcut:** the adapter's input is added to its output.

![Left, an adapter: an input vector of 1,024 numbers goes down to 8, through a non-linearity, back up to 1,024, and the input is added back by a shortcut; 17,416 trained numbers per adapter. Right, LoRA: a frozen 1,024 by 1,024 matrix W0, about a million numbers, plus a trained change B times A, with B of 1,024 by 8 and A of 8 by 1,024, 16,384 numbers or 1.6%](assets/peft-mechanics.png)

- **Size:** each adapter adds $2md + d + m$ numbers; with $d = 1{,}024$ and $m = 8$, that's 17,416, against about a million in a single $1{,}024 \times 1{,}024$ weight matrix. In practice adapters add 0.5–8% of the original model's weights ([Houlsby et al., 2019][houlsby], Section 2).
- **Where:** two per transformer layer, one after the attention and one after the feed-forward network ([Houlsby et al., 2019][houlsby], Figure 2).
- **Starting point:** the adapter starts close to doing nothing (near-identity), thanks to the shortcut and small starting weights, so the "original network is unaffected when training starts" ([Houlsby et al., 2019][houlsby], Section 2).
- **The bottleneck size $m$** trades accuracy against size ([Houlsby et al., 2019][houlsby], Section 2).

### LoRA

**LoRA** (low-rank adaptation) doesn't add a module; it adds a small change to existing weight matrices ([Hu et al., 2021][lora], Section 4.1):

$$W = W_0 + B A$$

- $W_0$ is a pre-trained weight matrix, e.g. of size $1{,}024 \times 1{,}024$, **frozen**;
- $B$ ($1{,}024 \times r$) and $A$ ($r \times 1{,}024$) are two thin matrices, **trained**; their product $BA$ has the same size as $W_0$, but is built from far fewer numbers;
- $r$, the **rank**, is small: e.g. 8.

With $r = 8$, $B$ and $A$ hold $2 \times 1{,}024 \times 8 = 16{,}384$ numbers, 1.6% of the matrix's 1,048,576.

- **Starting point:** $A$ starts random and $B$ at zero, so the change $BA$ is zero at the start, and the model starts exactly as pre-trained ([Hu et al., 2021][lora], Section 4.1).
- **Which matrices:** usually the attention's query and value matrices ([Hu et al., 2021][lora], Section 4.2). On their largest model, a budget of 18 million trained numbers allowed rank 8 on one kind of attention matrix, or rank 4 on two, across all 96 layers ([Hu et al., 2021][lora], Section 7.1).
- **No slowdown when used:** after training, $BA$ can be added into $W_0$ once, giving an ordinary matrix; the model then runs exactly as fast as before. To switch task, subtract $BA$ and add another task's change ([Hu et al., 2021][lora], Section 4.1). Adapters, by contrast, stay as extra steps in every layer.

**Why a low-rank change can be enough:** the authors' hypothesis is that the change to a pre-trained model's weights during adaptation has a low "intrinsic rank", i.e. needs few directions ([Hu et al., 2021][lora], Section 1).

## How close it gets

- **Partial fine-tuning,** on a large vision model with 24 blocks: training only the last block reaches 81.0% accuracy, the last 4 blocks 84.2%, against 84.9% for all 24 and 73.5% for none (linear probing) ([he2022masked](../../literature/he2022masked.md), Figure 9, p. 7).

  ![Accuracy against the number of last blocks fine-tuned, out of 24: 73.5% with none, 81.0% with one, 84.2% with four, 84.9% with all 24](assets/partial-finetuning.png)

- **Adapters,** on a language benchmark: within 0.4% of full fine-tuning, while training only 3.6% as many weights per task ([Houlsby et al., 2019][houlsby]).
- **LoRA,** on large language models: as good as or better than full fine-tuning, with up to 10,000 times fewer trained weights and 3 times less memory on the graphics card ([Hu et al., 2021][lora]).

## Which one to choose

| Need | Option |
|---|---|
| A quick check of the pre-trained features, or very little data | linear probing |
| Close to full accuracy, simple to set up | partial fine-tuning of the last layers |
| Many tasks on one shared model, each task stored small | adapters or LoRA |
| No extra cost when the model runs | LoRA (merged into the weights), or partial fine-tuning |
| The best accuracy, cost no object | full fine-tuning |

## What it changes

- **Cost:** less memory and compute to train, and each task adds only its small trained part, not a whole model ([Houlsby et al., 2019][houlsby]; [Hu et al., 2021][lora]).
- **Tasks don't disturb each other:** the shared model is never changed, so "new tasks can be added without revisiting previous ones" ([Houlsby et al., 2019][houlsby]).
- **A smaller change:** the difference from the pre-trained model is confined to a few weights, which matters when such changes are later added together or compared ([task arithmetic](continual-learning/model-merging/task-arithmetic.md)).
- **Some accuracy can be lost:** the closer to linear probing, the bigger the gap, as the curve above shows.

## Key points

- **Parameter-efficient fine-tuning** trains a small part of a pre-trained model and **freezes** the rest.
- **Partial** trains the last layers; **linear probing** only a new last layer; **biases only** the small offsets.
- **Adapters** insert a small bottleneck (down, non-linearity, up, plus a shortcut) in each layer, starting near doing nothing.
- **LoRA** adds a low-rank change $BA$ to frozen weight matrices, starting at zero, and can be merged into the weights afterwards.
- It gets close to full fine-tuning: e.g. adapters within 0.4% with 3.6% of the weights; LoRA on par with 10,000 times fewer.

## Sources

- Houlsby, N., et al. (2019), [Parameter-Efficient Transfer Learning for NLP][houlsby] (NLP: natural language processing), arXiv:1902.00751 (v2): the cost of one model per task, the adapter's design, size, placement and starting point (Section 2, Figure 2), 0.4% and 3.6% (abstract). Read on 2026-11-18.
- Hu, E. J., et al. (2021), [LoRA: Low-Rank Adaptation of Large Language Models][lora], arXiv:2106.09685 (v2): memory and the intrinsic-rank hypothesis (Section 1), the low-rank change, its starting point and merging (Section 4.1), which matrices (Sections 4.2, 7.1), 10,000 times fewer trained weights (abstract). Read on 2026-11-18.
- [Fine-tuning (deep learning) (Wikipedia)][wiki-ft]: frozen layers, which layers to adapt, adapters, LoRA. Read on 2026-11-18.
- [Foundation model (Wikipedia)][wiki-fm]: adapting only the last layer or the bias vectors. Read on 2026-11-18.
- [he2022masked](../../literature/he2022masked.md): partial fine-tuning (Figure 9, p. 7).

[houlsby]: https://arxiv.org/abs/1902.00751
[lora]: https://arxiv.org/abs/2106.09685
[wiki-ft]: https://en.wikipedia.org/wiki/Fine-tuning_(deep_learning)
[wiki-fm]: https://en.wikipedia.org/wiki/Foundation_model
