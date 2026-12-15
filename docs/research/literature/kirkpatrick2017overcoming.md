# kirkpatrick2017overcoming — Overcoming catastrophic forgetting in neural networks

- **Status:** verified (2026-12-15)
- **Reference:** Kirkpatrick, Pascanu, Rabinowitz, Veness, Desjardins, Rusu, Milan, Quan, Ramalho, Grabska-Barwinska, Hassabis, Clopath, Kumaran, Hadsell; PNAS (Proceedings of the National Academy of Sciences) 114(13):3521–3526, 2017; DOI 10.1073/pnas.1611835114; arXiv 1612.00796 ([references.bib](references.bib))
- **Version read:** arXiv v2 (25 January 2017), 13 pages: main text pp. 1–7, references pp. 7–9, appendix pp. 10–13.
  - The PNAS version is a separate typeset text: its pages, and possibly its wording, sections and appendix, differ from this one. Every page below is a page of arXiv v2.
- **Read:** everything (main text, Section 4 appendix 4.1–4.3, Tables 1–2, Figures 1–4)
- **Code:** none linked in the paper

## In one paragraph

The paper introduces **elastic weight consolidation** (EWC), an algorithm that lets one network learn tasks in sequence without forgetting the earlier ones, "by selectively slowing down learning on the weights important for those tasks" (p. 1).

After task A, training on task B adds a quadratic penalty that pulls every weight back toward its value after A, with a stiffness given by the diagonal of the Fisher information matrix of task A (Eq. 3, p. 3). The penalty comes from a Laplace approximation of the posterior over the weights given task A's data (pp. 2–3).

On permuted MNIST (Modified National Institute of Standards and Technology handwritten digits), EWC keeps old tasks while learning new ones, where plain SGD (stochastic gradient descent) forgets and a uniform L2 penalty fails to learn the new task (Figure 2A, p. 4). Over up to 10 tasks it shows "only modest growth in the error rates", while SGD with dropout "does not scale to more tasks" (Figure 2B, p. 4).

On sequences of 10 Atari 2600 games, a DQN (Deep Q-Network) agent with EWC learns several games, while without the penalty it "never learns to play more than one game" (p. 5). It still falls short of ten separately trained DQNs (p. 6).

## Problem

**Continual learning:** "the ability to learn consecutive tasks without forgetting how to perform previously trained tasks" (p. 1).

- Catastrophic forgetting "occurs specifically when the network is trained sequentially on multiple tasks because the weights in the network that are important for task A are changed to meet the objectives of task B" (p. 1).
- Interleaving data from all tasks (the multitask learning paradigm) avoids forgetting, but with sequential tasks it needs an episodic memory that stores and replays the data; the authors call this impractical for many tasks, since the memory grows with the number of tasks (p. 1).
- **Setting:** one network with fixed capacity (p. 5), tasks seen one after the other, with no further training on a task's dataset once its training is over (MNIST, p. 3).

## Method

### Why a nearby solution exists

Many configurations of the weights $\theta$ give the same performance; "over-parameterization makes it likely that there is a solution for task B, $\theta_B^*$, that is close to the previously found solution for task A, $\theta_A^*$" (p. 2).

EWC therefore constrains the parameters "to stay in a region of low error for task A centered around $\theta_A^*$" (p. 2). The constraint is a quadratic penalty, "a spring anchoring the parameters to the previous solution, hence the name elastic", whose stiffness "should be greater for those parameters that matter most to the performance during task A" (p. 2).

### The probabilistic derivation (pp. 2–3)

Bayes' rule for the parameters given data $\mathcal{D}$ (Eq. 1, p. 2):

$$\log p(\theta \mid \mathcal{D}) = \log p(\mathcal{D} \mid \theta) + \log p(\theta) - \log p(\mathcal{D})$$

The log-likelihood $\log p(\mathcal{D} \mid \theta)$ "is simply the negative of the loss function for the problem at hand $-\mathcal{L}(\theta)$" (p. 2).

With the data split into two independent parts, $\mathcal{D}_A$ for task A and $\mathcal{D}_B$ for task B (Eq. 2, p. 2):

$$\log p(\theta \mid \mathcal{D}) = \log p(\mathcal{D}_B \mid \theta) + \log p(\theta \mid \mathcal{D}_A) - \log p(\mathcal{D}_B)$$

- The left side is the posterior given the *entire* dataset, while the right side, in the paper's words, "only depends on the loss function for task B" (p. 2); **our reading:** together with the posterior of task A, as Eq. 2 shows.
- So "[a]ll the information about task A must therefore have been absorbed into the posterior distribution $p(\theta \mid \mathcal{D}_A)$" (p. 3).

**The approximation** (p. 3): the true posterior is intractable. Following MacKay's Laplace approximation, it is approximated as a Gaussian with mean $\theta_A^*$ and a **diagonal precision given by the diagonal of the Fisher information matrix $F$**.

$F$ has three key properties, cited from Pascanu and Bengio, 2013 (p. 3):

- (a) "it is equivalent to the second derivative of the loss near a minimum";
- (b) "it can be computed from first-order derivatives alone and is thus easy to calculate even for large models";
- (c) "it is guaranteed to be positive semi-definite".

The authors note the approach is similar to expectation propagation, with each subtask seen as a factor of the posterior (p. 3).

### The penalty (Eq. 3, p. 3)

$$\mathcal{L}(\theta) = \mathcal{L}_B(\theta) + \sum_i \frac{\lambda}{2} F_i \left(\theta_i - \theta^*_{A,i}\right)^2$$

- $\mathcal{L}_B(\theta)$: the loss for task B only;
- $\lambda$: "sets how important the old task is compared to the new one";
- $i$: "labels each parameter" (p. 3).

### How the Fisher is estimated

- **The paper gives no formula for $F$** (no expectation of squared gradients, no statement of whether labels are sampled from the model or taken from the data). It only says $F$ is the Fisher information matrix and that its diagonal is used (p. 3).
- **For MNIST,** the paper does not say how $F$ is computed (number of samples, data used) (pp. 3–4, p. 10).
- **For Atari:** "we compute the Fisher information matrix at each task switch" (p. 5). "Whenever the diagonal of the Fisher is recomputed for a task, one hundred mini-batches are drawn from the replay buffer" ("num. samples Fisher" = 100, Table 2, p. 12), with mini-batches of 32 (Table 2, p. 12).
- **Cost:** EWC's run time "is linear in both the number of parameters and the number of training examples", obtained by approximating the posterior with a factorized Gaussian whose variance is computed from a point estimate of the parameters, via the diagonal of the Fisher (p. 7).
- **Storage:** "three values have to be stored for each synapse: the weight itself, its variance and its mean" (p. 7).

### Several tasks

- **In general** (p. 3): "When moving to a third task, task C, EWC will try to keep the network parameters close to the learned parameters of both task A and B. This can be enforced either with two separate penalties, or as one by noting that the sum of two quadratic penalties is itself a quadratic penalty."
- **In the Atari experiments** (p. 5): "For each task, a penalty is added with anchor point given by the current value of the parameters and with weights given by the Fisher information matrix times a scaling factor $\lambda$" — one penalty per task.
  - A penalty is added only for games that have been played for at least 20 million frames (p. 5; Figure 3 caption, p. 6; "start EWC" = 20E6, Table 2, p. 12, described there as "after 5 million steps (20 million frames)").
  - Games recur in the schedule (p. 5; Figure 3A, p. 6); the paper does not spell out whether a returning game's penalty replaces its earlier one or is added to it. **Our reading:** "Whenever the diagonal of the Fisher is recomputed for a task" (Table 2, p. 12) suggests one penalty per task, recomputed on each return.
- **For MNIST,** the paper does not say which of the two options it uses.

### Choosing $\lambda$

- **Atari:** $\lambda$ "was optimized by hyperparameter search" (p. 5); the value used is **400** ("a scaling factor for the EWC penalty of 400", p. 11; "Fisher multiplier" = 400, Table 2, p. 12).
- **MNIST:** the paper does not report the value of $\lambda$ or how it was chosen.
  - The comparison with dropout used "a similar cross-validated hyperparameter search as [Goodfellow et al., 2014]" (p. 4).
  - Where Table 1 gives a range, "the parameter was randomly varied and the reported results were obtained using the best hyperparameter setting"; random search tried "50 combinations of parameters ... for each number experiment" (p. 10). $\lambda$ is not in Table 1.

### Fisher overlap between tasks (Appendix 4.3, p. 13)

To check whether two tasks use the same weights, the two tasks' Fishers $F_1, F_2$ are normalized to unit trace, $\hat{F}_1, \hat{F}_2$, and compared with the Fréchet distance:

$$d^2(\hat{F}_1, \hat{F}_2) = \frac{1}{2} \mathrm{tr}\left(\hat{F}_1 + \hat{F}_2 - 2(\hat{F}_1 \hat{F}_2)^{1/2}\right) = \frac{1}{2} \lVert \hat{F}_1^{1/2} - \hat{F}_2^{1/2} \rVert_F$$

- It is bounded between zero and one; the **overlap** is $1 - d^2$: 0 means the tasks depend on non-overlapping sets of weights, 1 means $F_1 = \alpha F_2$ for some $\alpha > 0$ (p. 13).
- **Our reading:** the second line is printed with the Frobenius norm not squared; for the equality to hold it should be squared.

## Experimental setup

### Permuted MNIST (Section 2.1, pp. 3–4; Appendix 4.1, p. 10)

- **Tasks:** for each task, "a fixed, random permutation by which the input pixels of all images would be shuffled"; each task is as hard as MNIST but needs a different solution (p. 3).
- **Training:** within a task, shuffled data in small batches; after a fixed amount of training on a task, no further training on its dataset (p. 3).
- **Models:** fully connected networks with rectified linear units (p. 10).
- **Baselines:** plain SGD; a uniform L2 penalty ("a fixed quadratic constraint for each weight", p. 4); SGD with dropout (0.2 on the input, 0.5 on hidden layers) plus early stopping (p. 10).
  - Early stopping: validation error computed on all permutations seen so far; if it rose for more than five subsequent steps, training on the task stopped and the weights were reset to those with the lowest average validation error on all previous datasets (p. 10).
- **Hyperparameters** (Table 1, p. 10). The table labels its columns as Figures 3A–3C and the text calls them "the three graphs in Figure 3 of the main text" (p. 10); **our reading:** they are the panels of Figure 2, since Figure 3 is the Atari figure.

| Hyperparameter | "3A" | "3B" | "3C" |
|---|---|---|---|
| learning rate | $10^{-3}$ | $10^{-5}$–$10^{-3}$ | $10^{-3}$ |
| dropout | no | yes | no |
| early stopping | no | yes | no |
| n. hidden layers | 2 | 2 | 6 |
| width hidden layers | 400 | 400–2000 | 100 |
| epochs / dataset | 20 | 100 | 100 |

### Atari 2600 (Section 2.2, pp. 4–6; Appendix 4.2, pp. 10–12)

- **Tasks:** each experiment uses 10 games chosen at random from a pool of 19 on which a standalone DQN reaches human level in $50 \times 10^6$ frames (p. 11); the order is randomized and games return several times (p. 5; Figure 3A, p. 6).
- **Agent:** close to the Double DQN of van Hasselt et al., 2016 (pp. 5, 10), with:
  - a larger network: 3 convolutions (8×8 stride 4, 32 filters; 4×4 stride 2, 64 filters; 3×3 stride 1, 128 filters) and a 1024-unit fully connected layer, about four times the parameters of the standard network (p. 10);
  - **game-specific biases and multiplicative gains** at every layer (Eq. 4, p. 10): $y_i = \left(\sum_j W_{ij} x_j + b_i^c\right) g_i^c$;
  - the full set of 18 actions in every game (p. 11);
  - separate replay buffers for each inferred task (p. 5);
  - a **task-recognition model** (FMN, Forget Me Not): a Hidden Markov Model over a categorical task context, with a Dirichlet-multinomial generative model of the observations per task, able to create new tasks (pp. 5, 11).
- **Training** (p. 11; Table 2, p. 12): RMSProp, learning rate $2.5 \times 10^{-4}$ (maximum $2.5 \times 10^{-3}$), momentum 0, decay 0.95; mini-batches of 32 every 4 steps; EWC multiplier 400; Fisher from 100 mini-batches.
- **Measure** (p. 5): total human-normalized score over the ten games, each game's score clipped to 1, so the maximum is 10; 0 means as good as a random agent. Averaged over 10 sets of 10 games and 4 random seeds per set (p. 11).

## Results

### Permuted MNIST

**Three tasks** (Figure 2A, p. 4; text pp. 3–4):

- **SGD** forgets: the old task degrades, and "the forgetting of task A compounds further with more training time, and the addition of subsequent tasks" (pp. 3–4).
- **L2:** "the performance in task A degrades much less severely, but task B cannot be learned properly as the constraint protects all weights equally, leaving little spare capacity for learning on B" (p. 4).
- **EWC:** "the network can learn task B well without forgetting task A" (p. 4).

**Up to 10 tasks** (Figure 2B, p. 4): SGD with dropout "is limited, and ... does not scale to more tasks", while EWC allows many tasks "with only modest growth in the error rates" (p. 4).

The paper prints no table; values below are **our reading of the plot** (Figure 2B, p. 4), average fraction correct across all tasks:

| Number of tasks | EWC | SGD + dropout |
|---|---|---|
| 2 | ≈ 0.98 | ≈ 0.97 |
| 5 | ≈ 0.98 | ≈ 0.91 |
| 10 | ≈ 0.97 | ≈ 0.78 |

The single-task performance line is at about 0.98 (our reading, Figure 2B, p. 4).

**Fisher overlap** (Figure 2C, p. 4):

- For two very similar tasks (only an 8×8 square of pixels permuted), the tasks depend on similar weights throughout the network.
- For dissimilar tasks (a 26×26 square permuted), the overlap is smaller in early layers, but layers closer to the output are reused for both, since the output domain (the class labels) is shared (p. 4).

### Atari

- **Without the penalty** (plain gradient descent as in Mnih et al., 2015), "the agent never learns to play more than one game", and the total human-normalized score "remains below one" (p. 5).
- **With EWC,** the agents "do indeed learn to play multiple games" (p. 5). Our reading of Figure 3B (p. 6): after 500 million frames, EWC + FMN reaches about 6 and EWC with the true task labels about 7, out of 10; no penalty stays around 0.
- **Task oracle:** giving the true task label instead of FMN's inferred one improved results, but "The improvement here was only modest" (p. 5).
- **Against separate networks:** EWC "does not reach the score that would have been obtained by training ten separate DQNs" (p. 6; per-game curves in Figure 4, p. 13).

**Is the diagonal Fisher a good importance measure?** (Figure 3C, p. 6). A DQN trained on one game, with Gaussian noise added to its weights:

- noise shaped by the inverse Fisher, $(F + \lambda I)^{-1}$, hurts less than uniform noise, which "validates that the diagonal of the Fisher is a good estimate of how important a certain parameter is";
- noise in the Fisher's nullspace, which should have no effect, hurts as much as inverse-Fisher noise: "we are over-confident about certain parameters being unimportant", so "the chief limitation of the current implementation is that it under-estimates parameter uncertainty" (p. 6).

## Assumptions and limitations

- **Diagonal, point-estimate Laplace approximation:** the posterior of a task is a factorized Gaussian around one point, with its variance from the Fisher diagonal; "our use of a point estimate of the posterior's variance (as in a Laplace approximation) does constitute a significant weakness" (p. 7).
  - The authors suggest Bayesian neural networks as a possible improvement (p. 7).
- **Under-estimated uncertainty:** the nullspace experiment (Figure 3C, p. 6), stated by the authors as the chief limitation (p. 6).
- **Gap to separate networks** on Atari (p. 6).
- **Same architecture across tasks:** EWC works in "a single network with fixed resources" (p. 5); the Atari agent still adds game-specific biases and gains (pp. 5, 10).
- **Not stated:** how $F$ is computed for MNIST, the formula for $F$, the MNIST $\lambda$, how $\lambda$ trades off as tasks accumulate.
- **Inconsistencies in the arXiv v2 text** (our reading, as printed):
  - p. 3: "the performance for task B falls rapidly, while for task A it climbs steeply", where the context (forgetting of task A) implies the reverse.
  - Table 1 (p. 10) and Appendix 4.1 refer to "Figure 3" for the MNIST graphs, Appendix 4.3 (p. 13) to "Figure 3C" for the Fisher overlap, and the Discussion (p. 7) to "Fig 4C" for the nullspace experiment; the matching figures are 2, 2C and 3C.
  - Table 2 (p. 12) is captioned "Hyperparameters for each of the MNIST figures" but lists the Atari hyperparameters.
  - The replay buffer is $5 \times 10^5$ experiences in the text (p. 11) and 50000 transitions in Table 2 (p. 12).
  - p. 5 refers to "Appendix app:atari", an unresolved reference.
  - p. 6 refers to "Figure 1 in Appendix 4.2" for the per-game curves, which are Figure 4 (p. 13).
- **Our reading:**
  - the experiments are classification with permuted inputs and reinforcement learning; nothing on regression, forecasting or time series;
  - every MNIST task has the same output space and similar difficulty; tasks that differ in their outputs or in their scale of loss are not studied, and the Fisher's scale follows the loss, so $\lambda$ may not transfer between settings.

## Relevance to this thesis

**Our reading:**

- **EWC is our regularized form of sequential fine-tuning** ([update methods](../method/update-methods.md)): train on each new data dump with Eq. 3, anchored at the previous model.
- **What the paper leaves to us,** and the method must state:
  - the Fisher estimator: true Fisher (outputs sampled from the model) or empirical Fisher (true targets); for a regression loss such as MSE (mean squared error), what "the Fisher" means depends on the assumed likelihood, e.g. a Gaussian with fixed variance;
  - how many samples, from which data (the paper's only number: 100 mini-batches of 32, Atari);
  - one penalty per past data dump, or one combined penalty (the paper allows both, p. 3; it uses one per task on Atari, p. 5);
  - how $\lambda$ is chosen without breaking the continual rules (the paper only says "hyperparameter search", p. 5).
- **A link to merging:** the same diagonal Fisher is used as an importance weight by Fisher merging and by BECAME ([li2025became](li2025became.md)); the Fisher-overlap measure (p. 13) could tell whether our data dumps use the same weights, much as cosine similarity between task vectors does in [ilharco2023editing](ilharco2023editing.md).
- **The L2 baseline** (Figure 2A, p. 4) is the uniform-penalty counterpart, close to L2-SP (L2 penalty toward the starting point) in our method.

## Quotes worth keeping

> "Our approach remembers old tasks by selectively slowing down learning on the weights important for those tasks." (p. 1)

> "This constraint is implemented as a quadratic penalty, and can therefore be imagined as a spring anchoring the parameters to the previous solution, hence the name elastic." (p. 2)

> "When moving to a third task, task C, EWC will try to keep the network parameters close to the learned parameters of both task A and B. This can be enforced either with two separate penalties, or as one by noting that the sum of two quadratic penalties is itself a quadratic penalty." (p. 3)

> "This problem cannot be countered by regularizing the network with a fixed quadratic constraint for each weight (green curves, L2 regularization): here, the performance in task A degrades much less severely, but task B cannot be learned properly as the constraint protects all weights equally, leaving little spare capacity for learning on B." (p. 4)

> "For each task, a penalty is added with anchor point given by the current value of the parameters and with weights given by the Fisher information matrix times a scaling factor λ which was optimized by hyperparameter search." (p. 5)

> "This suggests that we are over-confident about certain parameters being unimportant: it is therefore likely that the chief limitation of the current implementation is that it under-estimates parameter uncertainty." (p. 6)
