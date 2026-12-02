# Pretraining and fine-tuning

**In one sentence:** first train a general model once, on lots of data (pre-training), then adapt a copy of it to each specific task with a short extra training on that task's data (fine-tuning).

- **Builds on:** [Training neural networks](training-neural-networks.md), [Masked autoencoder](../models/masked-autoencoder.md), [Self-supervised learning](self-supervised-learning.md).
- **Used by:**
  - [Parameter-efficient fine-tuning](parameter-efficient-fine-tuning.md)
  - [Joint training](joint-training.md)
  - [Foundation models](foundation-models.md)
  - [Continual learning](continual-learning/continual-learning.md)
  - [Sequential fine-tuning](continual-learning/sequential-fine-tuning.md)
  - [Task arithmetic](continual-learning/model-merging/task-arithmetic.md)

## The idea

Training a large model from scratch takes a lot of data and time. But much of what a model learns is general: a model trained on millions of photos learns edges, textures and shapes, and these "may also be effective" for a new task, such as recognizing chairs, even though most of those photos have nothing to do with chairs ([D2L, 14.2][d2l-ft]).

So the work is split in two:

1. **Pre-training:** train a general model once, on a large dataset, often without labels ([self-supervised learning](self-supervised-learning.md)). It's long and costly, but done once.
2. **Fine-tuning:** start from a copy of the pre-trained model and continue training it on the data of a specific task ([Fine-tuning][wiki-ft]). It's short, since the model doesn't start from nothing.

![Lots of data, often without labels, go through one long pre-training into a pre-trained model; copies of it are fine-tuned, briefly, on the data of tasks A, B and C, giving one model per task](assets/pretrain-finetune.png)

*Source: [assets/pretrain-finetune.mmd](assets/pretrain-finetune.mmd)*

This is a form of **transfer learning**: knowledge learned on one task is reused for another ([Fine-tuning][wiki-ft]). The pre-training task is called the **upstream** task, the new one the **downstream** task ([Fine-tuning][wiki-ft]).

## How fine-tuning works

The usual recipe ([D2L, 14.2][d2l-ft]):

1. **Copy the pre-trained model,** all of it except its last layer, which was specific to the pre-training task.
2. **Add a new last layer** for the new task, e.g. one output per class to recognize, with random starting weights.
3. **Train on the new task's data:** the new layer from scratch, the copied layers only a little.

### In practice

- **A smaller learning rate for the copied layers.** The learning rate sets how big each training step is. The new last layer starts from random weights and needs big steps; the copied layers already hold useful knowledge, so they get smaller steps, to adjust it without wiping it out ([D2L, 14.2][d2l-ft]).
- **Even smaller for the earlier layers.** Some recipes go further, and shrink the learning rate layer by layer towards the input: the masked autoencoder's fine-tuning multiplies it by 0.75 for each layer down ([he2022masked](../../literature/he2022masked.md), p. 11). The early layers hold the most general features, which need the least change.
- **Few training rounds.** Starting from a good model, fine-tuning needs far less training: the masked autoencoder's large model was fine-tuned for 50 epochs (passes over the data), against 200 when trained from scratch ([he2022masked](../../literature/he2022masked.md), p. 4).

## How much of the model to change

A pre-trained model can be used, and adapted, more or less deeply:

| Way | What is trained | When it fits |
|---|---|---|
| **As a feature extractor** | nothing in the model: its outputs feed another, separate model | when the pre-trained features are already right for the task |
| **Linear probing** | only a new last layer; the rest is **frozen** (kept as it is) | quick checks of how useful the pre-trained features are; very little data |
| **Partial fine-tuning** | the last few layers, plus the new last layer | a middle ground in cost and accuracy |
| **Full fine-tuning** | every weight | the best accuracy, when there is enough data and compute |

(From [Fine-tuning][wiki-ft]; [he2022masked](../../literature/he2022masked.md), p. 4, p. 7; more on the middle options in [parameter-efficient fine-tuning](parameter-efficient-fine-tuning.md).)

How much it matters, for one large vision model on ImageNet ([he2022masked](../../literature/he2022masked.md), p. 4; Figure 5, p. 4):

![Bar chart: the same model trained from scratch on the labels reaches 82.5%; pre-trained with a masked autoencoder, then only a new last layer trained (linear probing), 73.5%; pre-trained, then every weight fine-tuned, 84.9%](assets/pretraining-gains.png)

- **Pre-training plus full fine-tuning** beats training from scratch: 84.9% against 82.5%, with a quarter of the training rounds.
- **Linear probing** stays far behind here (73.5%): these pre-trained features need some fine-tuning to shine.

## Transfer to other tasks

The same pre-trained model can be fine-tuned for tasks quite unlike the pre-training one. The masked autoencoder, pre-trained on ImageNet photos without labels, then fine-tuned for finding objects in a picture or labeling each of its pixels, beat the same model pre-trained with labels ([he2022masked](../../literature/he2022masked.md), Tables 4–5, p. 8):

![Bar chart, same large model: for object detection on COCO (Common Objects in Context), 49.3 when pre-trained with labels against 53.3 when pre-trained as a masked autoencoder; for segmentation on the ADE20K image dataset, 49.9 against 53.6](assets/transfer-gains.png)

## What can go wrong

- **Overfitting a small dataset.** With few examples, training many weights can memorize them instead of learning the task. Training fewer weights helps: freeze more of the model, or use [parameter-efficient fine-tuning](parameter-efficient-fine-tuning.md).
- **Losing what was pre-trained.** Too large a learning rate or too much training can overwrite the general knowledge the model started with; this is why the copied layers get small steps ([D2L, 14.2][d2l-ft]). The same effect, over a series of tasks, is [forgetting](continual-learning/forgetting.md).
- **Pre-training data unlike the task.** Transfer works when the two share structure. Images and language "are *signals of a different nature*" ([he2022masked](../../literature/he2022masked.md), p. 8): a recipe that works for one may not carry over to another, and the same caution applies to time series.

## What fine-tuning changes: task vectors

Fine-tuning moves the weights away from the pre-trained ones. The difference between the two, fine-tuned weights minus pre-trained weights, is called a **task vector**: it captures what the model learned for that task ([ilharco2023editing](../../literature/ilharco2023editing.md), p. 2).

Task vectors from the same pre-trained model can be added or subtracted, to combine or remove what was learned ([task arithmetic](continual-learning/model-merging/task-arithmetic.md)). This only works from a shared pre-trained starting point: started from random weights, models learn their tasks, but adding their task vectors gives a model that does about as well as chance ([ortizjimenez2023task](../../literature/ortizjimenez2023task.md), Table 3, p. 9).

## Key points

- **Pre-training:** one long training on lots of data, often without labels, to learn general knowledge.
- **Fine-tuning:** copy the pre-trained model, replace its last layer, and train briefly on the new task, with small steps for the copied layers.
- From least to most change: **feature extractor**, **linear probing**, **partial**, **full fine-tuning**.
- Pre-training then fine-tuning can beat training from scratch, with less training, and transfers to quite different tasks.
- Risks: overfitting small data, overwriting what was pre-trained, a gap between pre-training data and task.
- **Fine-tuned minus pre-trained weights** is the task vector; combining task vectors needs a shared pre-trained start.

## Sources

- Zhang, A., Lipton, Z. C., Li, M., & Smola, A. J., *Dive into Deep Learning* (D2L), [Section 14.2, Fine-Tuning][d2l-ft]: why reuse a pre-trained model, the steps of fine-tuning, the smaller learning rate. Read on 2026-11-18.
- [Fine-tuning (deep learning) (Wikipedia)][wiki-ft]: definition, upstream and downstream tasks, transfer learning, frozen layers. Read on 2026-11-18.
- [he2022masked](../../literature/he2022masked.md): pre-training then fine-tuning or linear probing against training from scratch, epochs (p. 4, Figure 5), layer-wise learning-rate decay (p. 11), partial fine-tuning (p. 7), transfer to detection and segmentation (Tables 4–5, p. 8), signals of a different nature (p. 8).
- [ilharco2023editing](../../literature/ilharco2023editing.md): task vectors (p. 2).
- [ortizjimenez2023task](../../literature/ortizjimenez2023task.md): task addition fails from random initialization (Table 3, p. 9).

[d2l-ft]: https://d2l.ai/chapter_computer-vision/fine-tuning.html
[wiki-ft]: https://en.wikipedia.org/wiki/Fine-tuning_(deep_learning)
