# Assets of the models docs

The pictures shown in the models docs of this folder. The plots and diagrams are synthetic and illustrative; one figure is reproduced from a paper.

- **Plots** are drawn by [make_figures.py](make_figures.py) (how to run it: [the knowledge README](../../README.md#figures)).
- **Diagrams** are rendered from their Mermaid sources with `scripts/render_diagrams.sh` ([how diagrams are made](../../../../engineering/assets/README.md)); `rendered.sha256` records each source's hash at its last render.
- **transformer-architecture.png** is Figure 1 of Vaswani et al. (2017), [Attention Is All You Need](https://arxiv.org/abs/1706.03762) (arXiv v7, p. 3), cropped from the PDF page at 4× resolution. The paper grants permission to reproduce its figures in scholarly works with attribution, which the doc showing it gives.

| Figure | What it shows | Shown in |
|---|---|---|
| attention-on-series.png | Self-attention on an hourly series with a daily rhythm: the attention weights of one step land on the same hour of every day (projections set by hand, not learned) | [transformers.md](../transformers.md) |
| embedding-types.mmd, embedding-types.png | How a word, an image patch and a patch of a series each become a vector of the same length: a table row, or a learned matrix | [transformers.md](../transformers.md) |
| transformer-architecture.png | The original transformer: the encoder on the left, the decoder on the right (Figure 1 of Vaswani et al., 2017, reproduced) | [transformers.md](../transformers.md) |
| attention-matrix.png | The whole attention matrix of the same example, every step against every step: diagonal stripes 24 steps apart; with a causal mask, nothing right of the diagonal | [transformers.md](../transformers.md) |
| transformer-encoder.mmd, transformer-encoder.png | The transformer encoder: tokens, position, then layers of self-attention and a feed-forward network, each followed by add and normalize | [transformers.md](../transformers.md) |
| mae-masking.png | Masking as a masked autoencoder does it, on a small picture (64 patches, 75% hidden) and on a time series (8 patches, 6 hidden): the input and the target | [masked-autoencoder.md](../masked-autoencoder.md) |
| mae-reconstruction-images.png | The reconstruction error on images: a normal picture and one with a stain, the input with 75% hidden, a hand-drawn rebuild (a blurred copy of the normal picture), and the squared error per pixel on the hidden patches | [masked-autoencoder.md](../masked-autoencoder.md) |
| reconstruction-score.png | From reconstruction to anomaly score on a series with one bump: the data and a hand-drawn reconstruction (the plain rhythm), the squared error per step, and the window score | [masked-autoencoder.md](../masked-autoencoder.md) |
| mae-pipeline.mmd, mae-pipeline.png | The masked autoencoder in pre-training: the encoder (a large stack of transformer encoder blocks) sees the visible patches, the decoder (a small one) rebuilds every patch, the error is scored on the hidden ones | [masked-autoencoder.md](../masked-autoencoder.md) |
