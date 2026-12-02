# Assets of the learning docs

The pictures shown in the learning docs of this folder.

- **Plots** are drawn by [make_figures.py](make_figures.py) (how to run it: [the knowledge README](../../README.md#figures)). The synthetic ones are illustrative; the ones with published numbers copy them from the verified [literature notes](../../../literature/README.md), named in each figure.
- **Diagrams** are rendered from their Mermaid sources with `scripts/render_diagrams.sh` ([how diagrams are made](../../../../engineering/assets/README.md)); `rendered.sha256` records each source's hash at its last render.

| Figure | What it shows | Shown in |
|---|---|---|
| pretext-tasks.png | Self-supervised tasks on three kinds of data: hidden words, hidden image patches, the hidden next values of a series | [self-supervised-learning.md](../self-supervised-learning.md) |
| pretrain-finetune.mmd, pretrain-finetune.png | One pre-training on lots of data, then a short fine-tuning of a copy for each task | [pretraining-and-fine-tuning.md](../pretraining-and-fine-tuning.md) |
| pretraining-gains.png | Published numbers (he2022masked): one model trained from scratch, pre-trained then linearly probed, and pre-trained then fully fine-tuned | [pretraining-and-fine-tuning.md](../pretraining-and-fine-tuning.md) |
| peft-options.png | Which layers each kind of fine-tuning trains: full, partial, linear probing, adapters or LoRA (low-rank adaptation) | [parameter-efficient-fine-tuning.md](../parameter-efficient-fine-tuning.md) |
| partial-finetuning.png | Published numbers (he2022masked): accuracy as more of the last blocks are fine-tuned | [parameter-efficient-fine-tuning.md](../parameter-efficient-fine-tuning.md) |
| joint-vs-sequential.mmd, joint-vs-sequential.png | Joint training on all chunks at once, against training on one chunk after another | [joint-training.md](../joint-training.md) |
| joint-gap.png | Published numbers (wang2026revitalizing, anon2026quasi, li2025became): joint training against the best method that learns one chunk at a time | [joint-training.md](../joint-training.md) |
| pairs-from-series.png | How one unlabeled series becomes training examples: windows with their next value, or a window with hidden steps | [self-supervised-learning.md](../self-supervised-learning.md) |
| contrastive.png | Contrastive learning: two altered views of each of three photos, far apart before training, close together after, the photos apart (points placed by hand) | [self-supervised-learning.md](../self-supervised-learning.md) |
| transfer-gains.png | Published numbers (he2022masked): masked-autoencoder pre-training against supervised pre-training, after fine-tuning for detection and segmentation | [pretraining-and-fine-tuning.md](../pretraining-and-fine-tuning.md) |
| peft-mechanics.png | How an adapter (a bottleneck with a shortcut) and LoRA (a low-rank change B × A to a frozen matrix) are built, with sizes for a 1,024 × 1,024 matrix and rank 8 | [parameter-efficient-fine-tuning.md](../parameter-efficient-fine-tuning.md) |
| joint-cost.png | Total chunks trained on as chunks arrive: retraining on everything (1, 3, 6, … 55) against training on the new chunk only (1, 2, 3, … 10) | [joint-training.md](../joint-training.md) |
| tsfm-vs-baselines.png | Published numbers (anon2026when): time-series foundation models used zero-shot for anomaly detection against one-line baselines | [foundation-models.md](../foundation-models.md) |
| foundation-model.mmd, foundation-model.png | A foundation model: pre-trained once on broad data, then used zero-shot, adapted in part, or fully fine-tuned for many tasks | [foundation-models.md](../foundation-models.md) |
| learning-rate.png | The learning rate on toy problems: gradient descent on a narrow valley with three learning rates (too low, good, too high); constant, step-decay and warmup-then-cosine schedules; minibatch SGD (stochastic gradient descent) ending 250 times closer to the minimum with a decayed rate than with a constant one | [training-neural-networks.md](../training-neural-networks.md) |
| optimizers.png | 40 steps of SGD, SGD with momentum and Adam on the narrow valley, from the same start: their paths and their distance to the minimum | [training-neural-networks.md](../training-neural-networks.md) |
| early-stopping.png | A small network fitted to 15 noisy points: training and validation loss, the best epoch (234), where a patience of 100 epochs stops (323), and the fits of the best and last checkpoints | [training-neural-networks.md](../training-neural-networks.md) |
| weight-decay.png | AdamW's decoupled weight decay: a weight with a zero gradient shrinks while one left out of the optimizer does not; an L2 penalty inside Adam decays weights with small gradients far faster than AdamW does | [training-neural-networks.md](../training-neural-networks.md) |
