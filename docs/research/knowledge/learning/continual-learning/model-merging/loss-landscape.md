# Loss landscape

**In one sentence:** the loss of a model, seen as a function of all its weights, is a surface over weight space with valleys (basins) and ridges (barriers); two models can be averaged without losing accuracy when the straight line between them stays low, which happens reliably when both were fine-tuned from the same pre-trained model.

- **Builds on:** [Training neural networks](../../training-neural-networks.md), [Weight-space geometry](weight-space-geometry.md).
- **Used by:** [Model merging](model-merging.md), [Continual merging](continual-merging.md).

## Words used here

- **Loss:** the number training tries to make small, e.g. the average squared error of the predictions; **error** is the share of wrong predictions.
- **Minimum:** a point where the loss is lower than all around it.
- **SGD** (stochastic gradient descent): training by small steps downhill, each computed on a random batch of examples. The random order of the batches makes two runs differ; this randomness is called **SGD noise**.

## The idea

Every point of weight space is a model, and every model has a loss on the training data. Drawing the loss above each point gives a surface: the **loss landscape**. With two weights it is a landscape in the everyday sense, a map with heights; training is a walk downhill on it.

Two everyday shapes matter:

- **Basin:** a valley of low loss. In a **flat** basin "the weights could be locally perturbed without hurting the performance"; in a narrow one, moving away from the minimum "would quickly hit a barrier, indicated by a sudden increase in the loss" ([Neyshabur et al., 2020][neyshabur], Section 3.3).
- **Barrier:** a ridge of higher loss between two low points.

Merging two models by averaging their weights puts the result halfway along the straight line between them. Whether that point is any good depends on what lies along the line: the floor of one shared basin, or a ridge between two.

![Left: a contour map of the loss over two weights, with a wide basin on the left and a narrow basin on the right; points A and B lie in the wide basin, joined by a white line; point C lies in the narrow basin, joined to B by a dashed red line. Right: the loss along the two lines: from A to B it dips lower in between, from 0.72 and 0.61 down to about 0.25; from B to C it rises to about 1.34 before falling to 0.23 at C, a barrier of about 0.9 above the average of the two ends](assets/landscape-2d.png)

- **A to B:** both ends lie in the same wide basin, and the line between them stays low; here the middle is even better than either end.
- **B to C:** the ends lie in different basins; halfway, the model sits on the ridge and is worse than both.
- This surface is a drawn formula, for illustration; real landscapes have millions of dimensions, and can only be probed along lines or planes.

## Measuring a barrier along the line

To test two models $\theta_1$ and $\theta_2$, evaluate the models on the straight line between them ([Frankle et al., 2020][frankle], Section 2):

$$\theta(\alpha) = \alpha \, \theta_1 + (1 - \alpha) \, \theta_2, \qquad \alpha \in [0, 1]$$

The **error barrier height** is the highest error along the line minus the mean error of the two ends ([Frankle et al., 2020][frankle], Section 2). In practice the line is sampled at a few dozen points, e.g. 30 evenly spaced values of $\alpha$.

Two models are **linearly mode connected** when this barrier is about zero: the error doesn't rise along the line between them ([Frankle et al., 2020][frankle], Section 2). Since measurements are noisy, a small margin counts as zero; one study used less than 2% ([Frankle et al., 2020][frankle], Section 2).

A variant subtracts the straight line between the two end losses instead of their mean, so that a path ending at a lower loss isn't penalized; it is used for continual merging ([lin2026unlocking](../../../../literature/lin2026unlocking.md), Eqs. 5–6, p. 4).

**A worked example** with the right panel above, B to C: the ends have loss 0.61 and 0.23, mean 0.42; the highest point is 1.34; the barrier is $1.34 - 0.42 = 0.92$. From A to B the highest points are the ends themselves, so the barrier is 0.

## What decides whether the line stays low

### From random starts: barriers

Training the same network twice, from the same random weights but with different SGD noise, usually gives two models with a barrier between them: except for the smallest network, "train and test error rise to the point of random guessing when linearly interpolating" ([Frankle et al., 2020][frankle], Section 3).

From two different random starts the barrier is the rule: "the linear combination of the weights of two good performing models does not necessarily define a well behaved model", even though curved low-loss paths between such minima exist ([Neyshabur et al., 2020][neyshabur], Section 3.3).

One reason is that the hidden units of two separately trained networks need not line up: unit 5 of one may do the job of unit 12 of the other, and averaging entry by entry mixes unrelated units. Some merging methods for such models first find "the neuron permutations that align the models into a shared optimization basin", and only then average ([Gargiulo et al., 2025][tsv], Section 2).

### After a shared start: one basin

The picture changes once two runs share part of their training:

- **Early in training:** networks become stable to SGD noise early on, after 3% of training for a ResNet-20 (a residual network of 20 layers) on CIFAR-10 (an image dataset named after the Canadian Institute For Advanced Research) and 20% for a ResNet-50 on ImageNet. "From this point on, the outcome of optimization is determined to a linearly connected minimum" ([Frankle et al., 2020][frankle], Section 1).
- **From pre-trained weights:** "when training from pre-trained weights, the model stays in the same basin in the loss landscape", and two such models are "close in parameter space"; between two models trained from random weights, "barriers are clearly observed ... even when the same random weights are used for initialization" ([Neyshabur et al., 2020][neyshabur], abstract and Section 1).
- **Fine-tuned with different settings:** models fine-tuned from the same pre-trained model with different hyperparameters "often appear to lie in a single low error basin", and the most accurate point is often between them, not at any of them ([Wortsman et al., 2022][soups], abstract and Figure 2).

A tiny computation shows the contrast:

![Left: mean squared error, on a log scale, along the straight line between two trained models. Two fine-tunings of one pre-trained network stay flat at about 0.006 all along the line, 0.02 apart in weight space. Two trainings from two random starts are 11.8 apart, and the error rises from about 0.004 at the ends to about 4.5 in the middle. Right: what the two midpoints compute: the midpoint of the fine-tuned pair follows the target curve; the midpoint of the random-start pair is a smooth curve that misses it entirely](assets/interpolation-toy.png)

- **The computation:** a network with one hidden layer of 32 units, first trained on one curve (the pre-training), then fine-tuned twice on a related curve with different random batch orders; and, for comparison, trained twice on the related curve from two different random starts.
- **Left:** the fine-tuned pair is linearly mode connected; the random-start pair has a barrier a thousand times higher than its ends.
- **Right:** halfway between the fine-tuned pair is still a good model; halfway between the random-start pair is no model of the task at all.

## Why it matters for merging

Averaging weights, adding [task vectors](task-arithmetic.md) and every other [merging rule](model-merging.md) put the merged model on or near the straight lines between the models it combines. So merging needs those lines to stay in low-loss regions:

- **A shared pre-trained start** puts fine-tuned models in one basin; this is why merging is "generally only feasible when the models being averaged share a common architecture and initialization" ([Matena and Raffel, 2022][fisher], Section 1).
- **Task arithmetic fails from random starts:** models fine-tuned from random weights learn their tasks, but adding their task vectors gives about chance accuracy ([ortizjimenez2023task](../../../../literature/ortizjimenez2023task.md), Table 3, p. 9).
- **Large steps can leave the basin:** in model soups, greedy selection skips models "which may lie in a different basin of the error landscape, which could happen if, for example, models are fine-tuned with high learning rates" ([Wortsman et al., 2022][soups], Section 1).
- **Merging for continual learning** relies on the same assumption: models trained one after the other are taken to lie in the same basin, with no significant barrier between them ([li2025became](../../../../literature/li2025became.md), p. 4).

## Limits of the picture

- **A line is one slice.** A low line shows that two models are connected along it, not that the whole region between them is low; a barrier on the line doesn't rule out a curved low path.
- **Training loss is not test error.** Barriers can be measured on either; one study reports both ([Frankle et al., 2020][frankle], Section 2).
- **Low loss for one task is not low loss for all.** When two models were fine-tuned on different tasks, the line between them trades one task for the other; merging asks for a point that is good enough on both, which the [model merging](model-merging.md) docs discuss.

## Key points

- The **loss landscape** is the loss as a function of the weights: **basins** are valleys of low loss, **barriers** are ridges between them.
- Averaging two models lands halfway on the straight line between them; the **barrier height** is the highest loss on that line minus the average of its ends.
- **Linearly mode connected** models have no barrier between them: any average of them is about as good as they are.
- Models trained from **different random starts** usually have a high barrier; models **fine-tuned from the same pre-trained model** usually sit in one basin.
- That is why merging needs a **shared pre-trained start**, and why large learning rates, which can leave the basin, hurt merging.

## Sources

- Frankle, J., et al. (2020), [Linear Mode Connectivity and the Lottery Ticket Hypothesis][frankle], arXiv:1912.05671 (v4): the interpolation path, error barrier height, linear mode connectivity and the 2% margin (Section 2), instability at initialization (Section 3), stability early in training (Section 1). Read on 2026-12-02.
- Neyshabur, B., Sedghi, H., Zhang, C. (2020), [What is being transferred in transfer learning?][neyshabur], arXiv:2008.11687 (v2): flat and narrow basins, barriers along the linear path, the same basin from pre-trained weights, barriers from random weights (abstract, Sections 1 and 3.3). Read on 2026-12-02.
- Wortsman, M., et al. (2022), [Model soups: averaging weights of multiple fine-tuned models improves accuracy without increasing inference time][soups], arXiv:2203.05482 (v3): fine-tuned models in a single low-error basin, the best point between them, high learning rates and different basins (abstract, Section 1, Figure 2). Read on 2026-12-02.
- Matena, M., Raffel, C. (2022), [Merging Models with Fisher-Weighted Averaging][fisher], arXiv:2111.09832: merging needs a common architecture and initialization (Section 1). Read on 2026-12-02.
- Gargiulo, A. A., et al. (2025), [Task Singular Vectors: Reducing Task Interference in Model Merging][tsv], arXiv:2412.00081 (v3): aligning neuron permutations before averaging (Section 2). Read on 2026-12-02.
- [ortizjimenez2023task](../../../../literature/ortizjimenez2023task.md): task addition from random initialization (Table 3, p. 9).
- [lin2026unlocking](../../../../literature/lin2026unlocking.md): the loss barrier along a path, for continual merging (Eqs. 5–6, p. 4).
- [li2025became](../../../../literature/li2025became.md): sequentially trained models assumed in the same basin (p. 4).
- The two figures are made for this doc: the contour map from a formula, the interpolation from a small network trained with a fixed seed; neither is a published result.

[frankle]: https://arxiv.org/abs/1912.05671
[neyshabur]: https://arxiv.org/abs/2008.11687
[soups]: https://arxiv.org/abs/2203.05482
[fisher]: https://arxiv.org/abs/2111.09832
[tsv]: https://arxiv.org/abs/2412.00081
