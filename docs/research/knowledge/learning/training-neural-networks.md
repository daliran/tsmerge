# Training neural networks

**In one sentence:** training adjusts a network's weights step by step to lower a loss on the training data, each step moving the weights against the gradient by an amount set by the learning rate and shaped by the optimizer, while a validation set tells when to stop and which checkpoint to keep.

- **Builds on:** nothing: a starting point.
- **Used by:**
  - [Pretraining and fine-tuning](pretraining-and-fine-tuning.md)
  - [Parameter-efficient fine-tuning](parameter-efficient-fine-tuning.md)
  - [Joint training](joint-training.md)
  - [Sequential fine-tuning](continual-learning/sequential-fine-tuning.md)
  - [Regularization](continual-learning/regularization.md)
  - [Loss landscape](continual-learning/model-merging/loss-landscape.md)

## Words used here

- **Weights** (or parameters): the numbers inside the network that training changes.
- **Loss:** one number saying how wrong the network's outputs are on some examples, e.g. the mean squared error for numbers or the cross-entropy for classes; lower is better.
- **Gradient:** for each weight, how much the loss changes when that weight is nudged up a little. It points uphill; training steps the other way.
- **Hyperparameter:** a setting chosen before training rather than learned, such as the learning rate or the strength of weight decay ([D2L, 2.6][d2l-gen]).

## The idea

Picture standing on a hillside in fog, trying to reach the valley floor. You can't see the valley, but you can feel the slope under your feet. So you take a step downhill, feel the slope again, take another step, and so on.

Training does exactly that, with the weights as the position and the loss as the height:

1. **Forward:** run a few training examples through the network and compute the loss.
2. **Backward:** compute the gradient of the loss with respect to every weight.
3. **Step:** move every weight a little against its gradient.
4. **Repeat** until the loss stops improving.

The same loop trains an image classifier, a language model, a forecaster of a time series or a model of a table of customers: only the data and the loss change.

## Gradient descent, batches and epochs

### One step

The basic rule is **gradient descent**: with weights $\theta$, gradient $g$ and learning rate $\eta$,

$$\theta \leftarrow \theta - \eta \, g$$

The **learning rate** $\eta$ (also called the step size) sets how far each step goes ([Stochastic gradient descent][wiki-sgd]).

**A worked example.** One weight $w$, one example with input $x = 2$ and target $y = 4$, prediction $wx$, loss $(wx - y)^2$, whose gradient is $2(wx - y)\,x$. Start at $w = 1$, with $\eta = 0.1$:

| Step | $w$ | Prediction $wx$ | Loss | Gradient | New $w = w - 0.1 \times$ gradient |
|---|---|---|---|---|---|
| 1 | 1.0 | 2.0 | 4.0 | $2 \times (-2) \times 2 = -8$ | $1 + 0.8 = 1.8$ |
| 2 | 1.8 | 3.6 | 0.16 | $2 \times (-0.4) \times 2 = -1.6$ | $1.8 + 0.16 = 1.96$ |

The weight heads towards 2, the value that makes the prediction exact, and the steps shrink as the gradient shrinks.

### Batches, epochs, iterations

Computing the exact gradient means running the whole training set through the network for every single step: far too slow for large data. **Stochastic gradient descent** (SGD) instead estimates the gradient from a small random subset of the examples at each step ([D2L, 9.2][d2l-sgd]).

| Word | Meaning |
|---|---|
| **Batch** (or mini-batch) | the examples used for one step; their losses are averaged |
| **Batch size** | how many examples a batch holds, e.g. 32 or 256 |
| **Iteration** (or step, or update) | one forward, backward and step, on one batch |
| **Epoch** | one full pass over the training set |

(From [Stochastic gradient descent][wiki-sgd] and [D2L, 9.2][d2l-sgd].)

- **The arithmetic:** with 10,000 training examples and batches of 32, one epoch is $10{,}000 / 32 \approx 313$ iterations (the last batch holds the 16 left over), and 20 epochs are about 6,260 iterations. At a larger scale: 1.28 million images, batches of 256, 90 epochs make 450,000 updates ([D2L, 9.2][d2l-sgd]).
- **Shuffling:** the order of the examples is reshuffled before each pass, "to prevent cycles" ([Stochastic gradient descent][wiki-sgd]); in practice the data are permuted at the start of each epoch and cut into disjoint batches ([D2L, 9.2][d2l-sgd]).
- **Why batches rather than single examples:** a graphics card processes the examples of a batch in parallel, so a step on 100 examples takes about as long as a step on one ([D2L, 9.2][d2l-sgd]).
- **The price:** the batch gradient is noisy. With a fixed learning rate, the weights don't settle on the minimum: they keep jittering around it, in a "noise ball" that shrinks with a smaller learning rate or a larger batch ([D2L, 9.2][d2l-sgd]).

## The learning rate

The learning rate is usually the first hyperparameter to tune, because both ways of getting it wrong are costly: "Setting this parameter too high can cause the algorithm to diverge; setting it too low makes it slow to converge" ([Stochastic gradient descent][wiki-sgd]).

![Three panels. Left: gradient descent on the valley 0.1 x1 squared plus 2 x2 squared, loss on a log scale over 60 steps: learning rate 0.05 creeps down and is still near 1 at step 60; 0.45 falls below 0.001 by step 42; 0.52 grows past 1,000 by step 32. Middle: three schedules with the same peak of 0.05 over 1,000 steps: constant; step decay, divided by 10 at steps 500 and 750; a 50-step warmup then a cosine decay to zero. Right: minibatch SGD on a linear regression, training loss above its minimum on a log scale: the constant rate jitters around 0.01 to the end (0.01918 at the last step), the warmup-then-cosine run ends at 0.00008](assets/learning-rate.png)

- **Left, one problem, three learning rates.** The loss is a narrow valley, gentle along one direction and steep along the other, the toy problem of [D2L, 9.1][d2l-gd]. Steps must stay small enough for the steep direction: past 0.5 they overshoot further each time and the loss explodes (0.52, orange). Steps of 0.05 are safe but crawl along the gentle direction (gray). Just below the limit, 0.45 is the fastest of the three (blue).
- **Middle, schedules:** the learning rate needn't stay constant; the [next section](#schedules) explains these three.
- **Right, why decay helps:** with a constant rate, noisy batches keep the weights jittering, and the loss stays about 0.01 above its minimum. Lowering the rate towards the end shrinks the jitter, and the same run ends about 250 times closer (0.00008 against 0.019).

### Schedules

A **learning-rate schedule** changes the learning rate along training. Most modern schedules have two phases: a warmup from zero up to a peak, then a decay towards zero ([D2L, 9.7][d2l-lr]).

| Schedule | How the rate moves | Why |
|---|---|---|
| **Constant** | the same rate throughout | simplest; but it ends in the noise ball |
| **Step decay** | constant, then divided by a factor (e.g. 10) at chosen steps | settles the weights in stages |
| **Cosine decay** | follows half a cosine wave from the peak to (near) zero at the last step | smooth; needs the total number of steps fixed in advance |
| **Warmup** | rises linearly from 0 to the peak over the first steps, typically 1–5% of training | protects the first steps, before the optimizer's averages are reliable |

(From [D2L, 9.7][d2l-lr].)

The cosine decay, with peak $\eta_0$, final rate $\eta_T$ and $T$ steps in total, gives at step $t$ ([D2L, 9.7][d2l-lr], Eq. 9.7.5):

$$\eta_t = \eta_T + \frac{\eta_0 - \eta_T}{2}\left(1 + \cos\frac{\pi t}{T}\right)$$

**A worked example:** with $\eta_0 = 0.05$, $\eta_T = 0$ and $T = 1{,}000$: at $t = 0$ the rate is $0.05$; at $t = 500$, $\cos(\pi/2) = 0$, so $0.025$; at $t = 1{,}000$, $\cos \pi = -1$, so $0$. With a warmup, the cosine starts after the warmup steps, as in the middle panel.

**Why warmup:** at the very first step of Adam ([below](#adam)), every weight moves by about the full learning rate, based on a single batch. On a small language model in D2L, a first step at a high peak rate changed the weights by about 67% of their size and the run stalled; a 20-step warmup (1% of training) rescued it ([D2L, 9.7][d2l-lr]).

### Gradient clipping

A single unusually large gradient can throw the weights far from where training was heading. **Gradient clipping** caps the size of the gradient before each step: if its norm, computed over all the weights together, exceeds a threshold $\theta$, the gradient is scaled down to length $\theta$; a shorter one is left alone ([D2L, 8.4.3][d2l-clip], Eq. 8.4.4):

$$\mathbf{g} \leftarrow \min\left(1, \frac{\theta}{\lVert \mathbf{g} \rVert}\right) \mathbf{g}$$

- **Inputs:** the gradient $\mathbf{g}$ of all the weights, and the threshold $\theta$.
- **Output:** a gradient pointing the same way, never longer than $\theta$.
- **Why:** a spike would move the weights by "Euclidean distance $\eta\|\mathbf{g}\|$", overshooting the region where the gradient is a good guide, and "undoing dozens of updates in a single step"; clipping avoids it without lowering the learning rate for every step ([D2L, 8.4.3][d2l-clip]).

## Optimizers

The **optimizer** is the rule that turns gradients into weight changes. The plain rule is the one above; the others keep a memory of past gradients, which is why they have a **state** of their own.

### SGD with momentum

Plain steps zigzag across a narrow valley and creep along it. **Momentum** keeps a running sum of past gradients, the velocity $b$, and steps along it. In the form PyTorch uses, with momentum $\mu$ ([PyTorch SGD][pt-sgd]):

$$b \leftarrow \mu \, b + g, \qquad \theta \leftarrow \theta - \eta \, b$$

- **Steady gradients add up:** with $\mu = 0.9$ and the same gradient 1 at every step, the velocity goes 1, 1.9, 2.71, … towards $1/(1-\mu) = 10$, so the effective step becomes ten times larger ([D2L, 9.4][d2l-mom]).
- **Alternating gradients cancel**, which damps the zigzag ([D2L, 9.4][d2l-mom]).
- $\mu = 0.9$ is a robust default ([D2L, 9.4][d2l-mom]); PyTorch's default is 0, i.e. no momentum ([PyTorch SGD][pt-sgd]).
- **State:** one velocity per weight.

### Adam

**Adam** (adaptive moment estimation) gives every weight its own step size. It keeps two running averages per weight: $m$, of the gradient, and $v$, of the squared gradient. At step $t$ (counting from 1) ([Kingma and Ba, 2014][adam], Algorithm 1):

$$m \leftarrow \beta_1 m + (1-\beta_1)\,g, \qquad v \leftarrow \beta_2 v + (1-\beta_2)\,g^2$$

$$\hat m = \frac{m}{1-\beta_1^t}, \qquad \hat v = \frac{v}{1-\beta_2^t}, \qquad \theta \leftarrow \theta - \eta \, \frac{\hat m}{\sqrt{\hat v} + \epsilon}$$

- **Defaults:** $\eta = 0.001$, $\beta_1 = 0.9$, $\beta_2 = 0.999$, $\epsilon = 10^{-8}$ ([Kingma and Ba, 2014][adam], Algorithm 1).
- **The hats** correct for $m$ and $v$ starting at zero, which would otherwise make them too small in the first steps ([Kingma and Ba, 2014][adam], Section 2).
- **Dividing by $\sqrt{\hat v}$** makes the step insensitive to the scale of the gradient: each step is roughly bounded by $\eta$ ([Kingma and Ba, 2014][adam], Section 2.1).
- **State:** two numbers per weight ($m$ and $v$), plus the step count $t$.

**A worked example, the first step.** At $t = 1$: $m = 0.1\,g$ and $v = 0.001\,g^2$, so $\hat m = g$ and $\hat v = g^2$, and the step is $\eta \, g / |g|$: exactly $\eta$, against the sign of the gradient ([D2L, 9.5][d2l-adam]). A gradient of 0.003 and a gradient of 300 both move their weight by 0.001.

![Left: 40 steps of three optimizers on the narrow valley, from the same start. SGD with learning rate 0.4 zigzags across the steep direction, then creeps along the flat one. Momentum 0.5 with the same learning rate swings across the steep direction about as widely, but travels much further along the flat one. Adam with learning rate 0.2 heads diagonally, moving both directions at about the same speed, overshoots the minimum and swings back. Right: distance to the minimum on a log scale: after 40 steps, 0.18 for SGD, 0.0004 for momentum, 0.45 for Adam, still oscillating](assets/optimizers.png)

- **SGD (gray):** the steep direction is settled in a few steps; the gentle one shrinks by only 8% per step.
- **Momentum (blue):** the velocity builds up along the valley floor, so it gets about 500 times closer than SGD in the same 40 steps.
- **Adam (orange):** every coordinate moves by about the learning rate, whatever its gradient, so the path goes diagonally at first. With a constant rate, an adaptive method keeps oscillating near the minimum "until $\eta$ is decayed by a schedule" ([D2L, 9.5][d2l-adam]).
- On a toy valley momentum wins; on large networks, whose gradient scales differ by orders of magnitude between layers, Adam's per-weight steps are the reason it is the usual default for transformers ([D2L, 9.5][d2l-adam]).

## Overfitting and underfitting

Lowering the training loss is only the means; the goal is a model that does well on data it hasn't seen, i.e. one that **generalizes**. Comparing the loss on the training data with the loss on held-out data shows which of two failures is happening ([D2L, 2.6][d2l-gen]):

| | Training loss | Validation loss | What it means |
|---|---|---|---|
| **Underfitting** | high | high, close to the training loss | the model is too rigid for the pattern |
| **Overfitting** | very low | much higher, and rising | the model fits the noise of the training examples too |

The held-out data come in two parts ([D2L, 2.6][d2l-gen]):

- **Validation set:** used during development, to compare settings and to decide when to stop.
- **Test set:** kept apart and "evaluated once at the very end"; choosing anything with it would leak its noise into the choices.

How to choose on the validation set without fooling yourself is in [model selection](../evaluation/model-selection.md).

## Weight decay, L2 regularization and AdamW

### Two ways to keep weights small

Large weights often mean a model that bends to fit noise. Two ways to pull them towards zero ([D2L, 2.7][d2l-wd]):

- **L2 regularization:** add a penalty $\frac{\lambda}{2}\lVert\theta\rVert^2$ (half the sum of squared weights, times $\lambda$) to the loss. Its gradient adds $\lambda\theta$ to every weight's gradient.
- **Weight decay:** shrink every weight by a fixed fraction at each step, $\theta \leftarrow (1 - \eta\lambda)\,\theta$, besides the usual step.

**With plain SGD the two are the same thing:** the extra gradient $\lambda\theta$, times $\eta$, is exactly the shrinkage $\eta\lambda\theta$. That is why L2 regularization is so often called weight decay, "including in popular deep learning libraries" ([Loshchilov and Hutter, 2017][adamw], Section 2). PyTorch's SGD and Adam both describe their `weight_decay` option as "weight decay (L2 penalty)" ([PyTorch SGD][pt-sgd]; [PyTorch Adam][pt-adam]).

### Why Adam breaks the equivalence

Adam divides every gradient by $\sqrt{\hat v}$. With L2 regularization, the penalty's gradient $\lambda\theta$ is divided too. So a weight with large gradients gets its penalty divided by a large number, and hardly decays; a weight with tiny gradients is decayed hard. In the authors' words, weights "with large typical gradient magnitude s are regularized by a smaller relative amount than other weights" ([Loshchilov and Hutter, 2017][adamw], Section 2). D2L puts the gap at up to $10^3$ times more decay for weights with small gradients ([D2L, 9.5][d2l-adam]).

**AdamW** (Adam with decoupled weight decay) takes the decay out of the gradient: the Adam step uses the loss gradient only, and the shrinkage is applied separately, at the same rate for every weight ([Loshchilov and Hutter, 2017][adamw], Algorithm 2). In PyTorch's AdamW, each step first does ([PyTorch AdamW][pt-adamw]):

$$\theta \leftarrow \theta - \eta\lambda\,\theta$$

and then the usual Adam step, with defaults $\eta = 0.001$ and $\lambda = 0.01$. The paper reports a 15% relative improvement in test error over Adam with L2 regularization, on image classification ([Loshchilov and Hutter, 2017][adamw], Section 1).

- **One nuance:** in the paper, the decay is multiplied by the schedule's multiplier but not by the learning rate $\alpha$ ([Loshchilov and Hutter, 2017][adamw], Algorithm 2, line 12); PyTorch multiplies it by the learning rate $\eta$ ([PyTorch AdamW][pt-adamw]). The same value of $\lambda$ therefore means a different decay in the two.
- **A worked example:** with PyTorch's defaults, each step multiplies every weight by $1 - 0.001 \times 0.01 = 0.99999$. After 10,000 steps that is $0.99999^{10{,}000} \approx 0.905$; after 100,000 steps, about $0.37$.

### The trap: decay doesn't need a gradient

![Two panels, AdamW with learning rate 0.001 and weight decay 0.1, over 10,000 steps. Left: a weight meant to stay frozen. Left out of the optimizer, or with gradient None, it stays at 1.0; given to the optimizer with a gradient of exactly zero, it shrinks steadily to 0.37. Right: weights receiving zero-mean noisy gradients. With Adam plus an L2 penalty, a weight with small gradients (0.01) collapses to zero within about 2,500 steps, while one with large gradients (10) is still at 0.85 after 10,000; with AdamW both follow the decay alone, ending at 0.36 and 0.50 against 0.37 for the pure decay](assets/weight-decay.png)

- **Left, a weight meant to stay frozen:** handed to AdamW with a gradient of exactly zero, it shrinks to 0.37 after 10,000 steps (orange); left out of the optimizer, it stays at 1.0 (green).
- **Right, L2 inside Adam against AdamW:** the gradients are pure noise, so on average only the decay pulls the weights. With an L2 penalty, Adam drives the weight with small gradients (0.01) to zero within about 2,500 steps, while the one with large gradients (10) is still at 0.85 after 10,000: the penalty is divided by the size of the gradients, as [above](#why-adam-breaks-the-equivalence). With AdamW both follow the plain decay (dotted), give or take the noise of their Adam steps.

The decay step $\theta \leftarrow \theta - \eta\lambda\theta$ doesn't involve the gradient at all. So **a weight handed to AdamW shrinks even when its gradient is zero**. A weight meant to stay frozen, e.g. a pre-trained layer during [partial fine-tuning](parameter-efficient-fine-tuning.md), drifts towards zero unless the optimizer skips it.

**Not only AdamW.** With an L2 penalty the decay hides in the gradient: when `weight_decay` is not zero, PyTorch's SGD and Adam add $\lambda\theta$ to the gradient before the step ([PyTorch SGD][pt-sgd]; [PyTorch Adam][pt-adam]). A weight whose loss gradient is zero still gets the gradient $\lambda\theta$, so it moves too:

- **SGD with L2:** it shrinks by the factor $1 - \eta\lambda$ per step, exactly as under AdamW.
- **Adam with L2:** worse. Adam normalizes the penalty by its own size, so the weight moves towards zero by about the learning rate at every step ([D2L, 9.5][d2l-adam]). In our own computation with $\eta = 0.001$, $\lambda = 0.01$ and a loss gradient of exactly zero, a weight at 1.0 falls to 0.26 after 1,000 steps under Adam with L2, against 0.99 under SGD with L2 or AdamW.

What PyTorch skips, and what it doesn't:

- **A gradient of `None` is skipped; a gradient of zeros is not.** PyTorch's documentation: "torch.optim optimizers have a different behavior if the gradient is 0 or None (in one case it does the step with a gradient of 0 and in the other it skips the step altogether)" ([PyTorch AdamW][pt-adamw], `zero_grad`). In the source, Adam, AdamW and SGD collect only the parameters whose `grad` is not `None`, and only those get the decay and the step ([PyTorch source, adam.py][pt-adam-src] and [sgd.py][pt-sgd-src], `_init_group`).
- **When is a gradient `None`?** Only weights with `requires_grad` on have gradients accumulated into their `.grad` ([PyTorch autograd mechanics][pt-autograd]), so a weight with it off from the start never receives one. By default, `zero_grad()` resets gradients to `None`, and after the next backward pass they "are guaranteed to be None for params that did not receive a gradient" ([PyTorch AdamW][pt-adamw], `zero_grad`).
- **When is it zeros instead?** When the weight takes part in the computation but its gradient happens to be zero (e.g. multiplied by a zero mask), or when gradients are reset with `zero_grad(set_to_none=False)`, which fills them with zeros ([PyTorch AdamW][pt-adamw], `zero_grad`). Then the step runs: the weight decays, and if it was trained before, the running average $m$ of its old gradients keeps moving it for a while.

**The rule:** leave a frozen weight out of the optimizer altogether (give the optimizer only the trainable parameters), or turn `requires_grad` off before training starts. Don't rely on its gradient being zero.

**A worked example.** A weight at 1.0, given to AdamW with $\eta = 0.1$ and $\lambda = 0.1$, gradient exactly zero for 5 steps: the Adam part is zero, but the decay multiplies it by $1 - 0.1 \times 0.1 = 0.99$ each time, so it ends at $0.99^5 \approx 0.951$. With gradient `None`, it stays at 1.0.

The same reasoning applies to the parameters that should not be decayed at all: optimizers accept parameter groups, each with its own settings, so e.g. biases can be given a weight decay of zero ([D2L, 2.7][d2l-wd]; [PyTorch AdamW][pt-adamw], `add_param_group`).

## Early stopping

![Left: training and validation loss over 1,000 epochs of a small network (one hidden layer of 64 units, trained with Adam) on 15 noisy points of a sine wave. Both fall together at first; the validation loss reaches its lowest, 0.110, at epoch 234, then rises to 0.184 by epoch 1,000, while the training loss keeps falling to 0.03. A patience rule of 100 epochs with a minimum improvement of 0.001 stops at epoch 323. Right: the fit of the best checkpoint follows the true sine; the fit at epoch 1,000 bends towards individual noisy points](assets/early-stopping.png)

- **Left:** both losses fall at first. Then the training loss keeps falling while the validation loss turns back up: the model has started to fit the noise. The gray band is the patience window: it opens at epoch 223, the last one that beat the best by more than 0.001, and training stops 100 epochs later, at 323.
- **Right:** the best checkpoint (green) follows the true curve; the last epoch (orange) bends to pass near individual noisy points, exactly what overfitting means.

**Early stopping** halts training when the validation loss stops improving, before the model overfits ([Early stopping][wiki-es]). It needs three choices:

- **Patience:** how many epochs without improvement to wait before stopping. The validation loss fluctuates, "producing multiple local minima" ([Early stopping][wiki-es]), so stopping at the first rise would stop too soon.
- **Min-delta** (a tolerance): how much the validation loss must improve to count. D2L's rule stops once the validation loss "has failed to improve on its best value by more than $\theta$ for $k$ consecutive epochs" ([D2L, 4.5][d2l-ugen], Exercise 2).
- **Keep the best checkpoint, not the last:** the rule "retains the parameters of the epoch with the lowest validation loss so far" ([D2L, 4.5][d2l-ugen], Exercise 2). When training stops, the last weights are up to `patience` epochs past the best ones. In the figure, they would score 0.127 instead of 0.110.

**A worked example,** patience 3, min-delta 0.005:

| Epoch | Validation loss | Improves the best by more than 0.005? | Epochs without improvement |
|---|---|---|---|
| 1 | 0.500 | yes (first) | 0 |
| 2 | 0.400 | yes | 0 |
| 3 | 0.350 | yes | 0 |
| 4 | 0.349 | no: only 0.001 | 1 |
| 5 | 0.360 | no | 2 |
| 6 | 0.370 | no | 3: stop |

Training stops after epoch 6 and keeps the weights of epoch 4, the lowest validation loss seen.

**Which checkpoint counts as the best is a choice.** Epoch 4 has the lowest loss, but its gain was too small to count as an improvement. There are two consistent rules:

- **Keep the lowest loss seen**, as D2L's rule does: here, epoch 4.
- **Keep the epoch of the last counted improvement**, saving a checkpoint only when the loss beats the best by more than min-delta: here, epoch 3.

An implementation must pick one on purpose and say which. The figure uses the first: in the figure, the best epoch, 234, falls inside the patience window opened at epoch 223.

Early stopping and weight decay do similar jobs in different ways. Weight decay changes the objective itself, so its solution "stays good no matter how long we train", whereas an unpenalized run "must be halted at a sweet spot that the training loss alone gives no hint of" ([D2L, 2.7][d2l-wd]). They are often used together.

## Checkpoints

A **checkpoint** is a saved snapshot of training, to use the model later or to resume training after an interruption. In PyTorch, a checkpoint for resuming holds ([Saving and loading models][pt-save]):

| Part | What it is |
|---|---|
| **Model state** | the weights, plus buffers such as a normalization layer's running statistics |
| **Optimizer state** | the optimizer's running values (e.g. Adam's $m$, $v$ and step count) and its hyperparameters |
| **Progress** | the epoch reached, the latest loss, and anything else needed to pick up where training left off |

- **Size:** because the optimizer keeps its own numbers per weight, such a checkpoint "is often 2~3 times larger than the model alone" ([Saving and loading models][pt-save]). With Adam, two extra numbers per weight make it about three times.
- **Why the optimizer state matters:** it "contains buffers and parameters that are updated as the model trains" ([Saving and loading models][pt-save]). Resume with a fresh optimizer and Adam's averages restart at zero and its step count at 1: the [first step](#adam) then moves every weight by the full learning rate, as at the start of training. A learning-rate schedule saved without its own state restarts too, e.g. back into its warmup.
- **For inference only,** the model state is enough.

## Randomness in training

Run the same training twice and you usually get two different models. The randomness enters in several places:

- **Initialization:** the weights start random. They must: if all the units of a layer started equal, they would compute the same output, receive the same gradient and stay equal forever, behaving as a single unit ([D2L, 4.4][d2l-init]).
- **Shuffling and batching:** which examples land in which batch, in which order ([Stochastic gradient descent][wiki-sgd]).
- **Dropout:** during training, each hidden unit is zeroed at random with probability $p$, a regularizer, and the units that survive are divided by $1 - p$, so their expected value doesn't change; at test time the full network runs without it ([D2L, 4.6][d2l-dropout], Eq. 4.6.1).
- **The hardware and the library:** some operations on graphics cards are not deterministic, and "Completely reproducible results are not guaranteed across PyTorch releases, individual commits, or different platforms" ([PyTorch reproducibility][pt-rand]).

A **seed** fixes the random number generators; together with switching the nondeterministic operations to deterministic ones, it lets the same code on the same platform repeat the same run ([PyTorch reproducibility][pt-rand]). Every library that draws random numbers needs its own seed, including the workers that load the data ([PyTorch reproducibility][pt-rand]).

The other side of the coin: since each seed gives a different model, one run tells little about a method. How many runs to do and how to compare them is in [comparing results](../evaluation/comparing-results.md); which sources of randomness matter most is in its [pitfalls](../evaluation/comparing-results.md#pitfalls).

## Key points

- **Training** repeats: forward a **batch**, compute the loss, backward for the **gradient**, step the weights against it. An **epoch** is one pass over the data; an **iteration** is one batch.
- The **learning rate** sets the step: too high diverges, too low crawls. **Schedules** usually warm up, then decay (step, cosine), which also shrinks the jitter of noisy batches at the end.
- **Optimizers** remember past gradients: **momentum** builds speed along consistent directions; **Adam** gives each weight its own step, about the learning rate in size.
- **L2 regularization** equals **weight decay** for SGD, not for Adam; **AdamW** decouples them, shrinking every weight at the same rate.
- **Weight decay needs no gradient:** a weight handed to an optimizer with weight decay (AdamW, or SGD and Adam with an L2 penalty) moves even with a zero gradient, fastest under Adam with L2; only a `None` gradient is skipped. Keep frozen weights out of the optimizer.
- **Early stopping** watches the validation loss, with a **patience** and a **min-delta**, and keeps the **best checkpoint**, not the last.
- A **checkpoint** for resuming holds the **optimizer state** too; a **seed**, with deterministic operations, makes a run repeatable, and several seeds show how much results vary.

## Sources

- Zhang, A., Lipton, Z. C., Li, M., & Smola, A. J., *Dive into Deep Learning* (D2L):
  - [Section 2.6, Generalization][d2l-gen]: hyperparameters, underfitting and overfitting, validation and test sets. Read on 2026-12-02.
  - [Section 2.7, Weight Decay][d2l-wd]: the L2 penalty, weight decay in the SGD step, excluding biases, weight decay against early stopping. Read on 2026-12-02.
  - [Section 4.4, Numerical Stability and Initialization][d2l-init]: why initial weights must be random. Read on 2026-12-02.
  - [Section 4.5, Generalization in Deep Learning][d2l-ugen]: early stopping with patience, tolerance and the best checkpoint (Section 4.5.4, Exercise 2). Read on 2026-12-02.
  - [Section 4.6, Dropout][d2l-dropout]: dropout during training and at test time, rescaling by $1 - p$ (Eq. 4.6.1). Read on 2026-12-02.
  - [Section 8.4.3, Gradient Clipping][d2l-clip]: the global-norm cap (Eq. 8.4.4) and why spikes hurt. Read on 2026-12-15.
  - [Section 9.1, Landscapes and Gradient Descent][d2l-gd]: the narrow-valley toy problem and its stability limit. Read on 2026-12-02.
  - [Section 9.2, Stochastic and Minibatch Gradient Descent][d2l-sgd]: minibatches, the noise ball, shuffling per epoch, 450,000 updates for ImageNet. Read on 2026-12-02.
  - [Section 9.4, Momentum][d2l-mom]: velocity, effective step, default 0.9. Read on 2026-12-02.
  - [Section 9.5, Adam and AdamW][d2l-adam]: Adam's first step, oscillation without decay, Adam for transformers, coupled L2 against decoupled decay, Adam with L2 moving a weight towards zero by about the learning rate per step. Read on 2026-12-02.
  - [Section 9.7, Schedules][d2l-lr]: warmup and decay, cosine formula (Eq. 9.7.5), warmup length and why it helps. Read on 2026-12-02.
- Kingma, D. P., & Ba, J. (2014), [Adam: A Method for Stochastic Optimization][adam], arXiv:1412.6980 (v9): the algorithm and defaults (Algorithm 1), bias correction (Section 2), step size bounded by the learning rate (Section 2.1). Read on 2026-12-02.
- Loshchilov, I., & Hutter, F. (2017), [Decoupled Weight Decay Regularization][adamw], arXiv:1711.05101 (v3): L2 against weight decay, their equivalence for SGD and not for Adam (Section 2), AdamW (Algorithm 2), 15% relative improvement (Section 1). Read on 2026-12-02.
- [PyTorch documentation, torch.optim.AdamW (2.15)][pt-adamw]: the update rule and defaults, `zero_grad` and the 0-versus-`None` note, `add_param_group`. Read on 2026-12-02.
- [PyTorch documentation, torch.optim.SGD (2.15)][pt-sgd]: momentum as implemented, `weight_decay` as an L2 penalty added to the gradient. Read on 2026-12-02.
- [PyTorch documentation, torch.optim.Adam (2.15)][pt-adam]: `weight_decay` as an L2 penalty added to the gradient, `decoupled_weight_decay`. Read on 2026-12-02.
- [PyTorch source, torch/optim/adam.py][pt-adam-src]: only parameters whose gradient is not `None` are updated (`_init_group`); decoupled decay as `param.mul_(1 - lr * weight_decay)`; the L2 penalty as `grad.add(param, alpha=weight_decay)`. Read on 2026-12-02.
- [PyTorch source, torch/optim/sgd.py][pt-sgd-src]: only parameters whose gradient is not `None` are updated (`_init_group`); the L2 penalty added to the gradient. Read on 2026-12-02.
- [PyTorch notes, Autograd mechanics (2.15)][pt-autograd]: only weights with `requires_grad` on receive gradients; `requires_grad` as the way to freeze parts of a model. Read on 2026-12-02.
- [PyTorch tutorial, Saving and Loading Models][pt-save]: what a checkpoint for resuming holds, its size, why the optimizer state matters. Read on 2026-12-02.
- [PyTorch notes, Reproducibility (2.15)][pt-rand]: seeds, the limits of reproducibility, seeding data-loading workers. Read on 2026-12-02.
- [Stochastic gradient descent (Wikipedia)][wiki-sgd]: the learning rate, too high or too low, mini-batches, shuffling each pass. Read on 2026-12-02.
- [Early stopping (Wikipedia)][wiki-es]: definition, validation-based stopping, fluctuating validation error. Read on 2026-12-02.

[d2l-gen]: https://d2l.ai/chapter_linear-regression/generalization.html
[d2l-clip]: https://d2l.ai/chapter_recurrent-neural-networks/rnn-scratch.html
[d2l-wd]: https://d2l.ai/chapter_linear-regression/weight-decay.html
[d2l-init]: https://d2l.ai/chapter_multilayer-perceptrons/numerical-stability-and-init.html
[d2l-ugen]: https://d2l.ai/chapter_multilayer-perceptrons/generalization-deep.html
[d2l-dropout]: https://d2l.ai/chapter_multilayer-perceptrons/dropout.html
[d2l-gd]: https://d2l.ai/chapter_optimization/gd.html
[d2l-sgd]: https://d2l.ai/chapter_optimization/minibatch-sgd.html
[d2l-mom]: https://d2l.ai/chapter_optimization/momentum.html
[d2l-adam]: https://d2l.ai/chapter_optimization/adam.html
[d2l-lr]: https://d2l.ai/chapter_optimization/lr-scheduler.html
[adam]: https://arxiv.org/abs/1412.6980
[adamw]: https://arxiv.org/abs/1711.05101
[pt-adamw]: https://docs.pytorch.org/docs/2.15/generated/torch.optim.AdamW.html
[pt-sgd]: https://docs.pytorch.org/docs/2.15/generated/torch.optim.SGD.html
[pt-adam]: https://docs.pytorch.org/docs/2.15/generated/torch.optim.Adam.html
[pt-adam-src]: https://github.com/pytorch/pytorch/blob/main/torch/optim/adam.py
[pt-sgd-src]: https://github.com/pytorch/pytorch/blob/main/torch/optim/sgd.py
[pt-autograd]: https://docs.pytorch.org/docs/2.15/notes/autograd.html
[pt-save]: https://docs.pytorch.org/tutorials/beginner/saving_loading_models.html
[pt-rand]: https://docs.pytorch.org/docs/2.15/notes/randomness.html
[wiki-sgd]: https://en.wikipedia.org/wiki/Stochastic_gradient_descent
[wiki-es]: https://en.wikipedia.org/wiki/Early_stopping
