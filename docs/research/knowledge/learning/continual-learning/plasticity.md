# Plasticity

**In one sentence:** plasticity is a model's ability to keep learning from new data; protecting old knowledge tends to cost some of it (the stability–plasticity trade-off), and long sequences of training can wear it away on their own (loss of plasticity).

- **Builds on:** [Continual learning](continual-learning.md), [Forgetting](forgetting.md).
- **Used by:** [Co-observation](co-observation.md), the [method](../../../method/README.md).

## The idea

A continual learner must do two things at once:

- **Stability:** keep what it has learned. Its failure is [forgetting](forgetting.md).
- **Plasticity:** keep learning new things. One survey defines it as "the ability of integrating new knowledge", against stability, "retaining previous knowledge while encoding it" ([De Lange et al., 2021][delange], p. 1).

The two extremes show why both matter ([Catastrophic interference][wiki]):

- **A lookup table** is perfectly stable: new entries never disturb old ones. But it cannot generalize to anything it hasn't stored.
- **A neural network** generalizes, but is "sensitive to new information", hence prone to forgetting.

The goal is a network that is "sensitive to, but not disrupted by, new information" ([Catastrophic interference][wiki]). The tension between the two is the **stability–plasticity dilemma** ([De Lange et al., 2021][delange], p. 1).

"Plasticity" is used in two senses, covered in turn below:

| Sense | The question | Where it shows |
|---|---|---|
| **The trade-off** | at one step, how much does protecting the old hold back the new? | a method that forgets little but learns each new task less well |
| **Loss of plasticity** | after many steps, can the model still learn at all? | a plain network that, after hundreds of tasks, learns each new one worse than at the start |

## The stability–plasticity trade-off

Every continual method has some knob that sets how much the old is protected: how many old examples to replay, how strongly to penalize changing important weights, how much weight to give the old model when merging. Turning the knob towards stability turns it away from plasticity.

### A toy trade-off

A linear classifier, too simple to solve two conflicting tasks at once, learns task A (the answer is the sign of the first input), then task B (the sign of the second input). While learning B, a penalty pulls the weights back towards where they were after A; its strength is the knob:

![Left: accuracy after learning B against the strength of the pull back to the old weights, from 0 to 100 on a log scale. With no pull, old task A falls to 50% (chance) and new task B reaches 99.9%; as the pull grows, A rises and B falls, crossing near 75% at a strength of about 0.03; with a strong pull, A stays at 99.7% and B stays at 50%. Right: the same results as a curve of accuracy on A against accuracy on B, from (B 99.9%, A 50%) to (B 50%, A 99.7%); joint training on A and B, a star, sits on the curve at A 73%, B 76%](assets/plasticity-tradeoff.png)

- **No pull (all plasticity):** B reaches 99.9%, A falls to 50.4%, chance: complete forgetting.
- **Strong pull (all stability):** A stays at 99.7%, B stays at 50.3%: the model can't learn anything new.
- **In between,** each gain on one side is paid on the other. At a strength of 0.03, both are near 75% (A 75.4%, B 73.2%).
- **Joint training** (A 73.0%, B 76.0%) lands on the same curve: this model is too small to do both, so even seeing all the data only picks a point on the trade-off.

In real networks the curve is not this rigid: a larger network can often find weights that serve both tasks, as in the [forgetting](forgetting.md#a-toy-example) toy, and good methods aim for those. But the knob, and the trade-off it controls, is present in every family of methods: these methods "involve extra hyperparameters to balance the stability-plasticity trade-off" ([De Lange et al., 2021][delange], p. 4).

### Measuring plasticity: what was never learned

Forgetting measures what is lost **after** a task is learned. Plasticity is about how well the task was learned **in the first place**. One paper measures its lack with the **intransigence measure** (IM): for each task $i$, the gap between a reference model trained from scratch on all the data up to task $i$ and the continual model just after learning task $i$ ([li2025became](../../../literature/li2025became.md), Eq. 29, p. 15):

$$\mathrm{IM}_i = A_i^{*} - A_{i,i}$$

Lower is better. Together with forgetting, it splits the final score of each task in two ([li2025became](../../../literature/li2025became.md), Eq. 27, p. 8):

$$A_{T,i} = A_i^{*} - \mathrm{IM}_i + \mathrm{BWT}_i$$

where $A_{T,i}$ is the final accuracy on task $i$ and $\mathrm{BWT}_i = A_{T,i} - A_{i,i}$ its backward transfer.

**A worked example.** The reference reaches 80% on task 2. The continual model reaches 74% just after learning it, and 70% at the end:

- $\mathrm{IM}_2 = 80 - 74 = 6$ points never learned (plasticity);
- $\mathrm{BWT}_2 = 70 - 74 = -4$ points learned, then lost (stability);
- check: $80 - 6 + (-4) = 70$.

The same final score can come from very different stories: a plastic method that learns everything and forgets a lot, or a stable one that forgets nothing but learns less.

### What it looks like in published results

![Two bar charts on 10-Split CIFAR-100. Left, final average accuracy: fine-tuning in sequence 57.98%, a stable gradient-projection method 71.81%, multi-task training (upper bound) 79.52%; 7.71 points separate the stable method from the upper bound. Right, backward transfer: fine-tuning −20.19 points, the stable method −0.11](assets/plasticity-gap.png)

On ten image tasks from CIFAR-100 (an image dataset named after the Canadian Institute For Advanced Research) ([li2025became](../../../literature/li2025became.md), Tables 1 and 11, pp. 6, 17):

- **Fine-tuning in sequence** is fully plastic and forgets a lot: BWT −20.19, final accuracy 57.98%.
- **A gradient-projection method** (GPM, Gradient Projection Memory), which keeps updates away from what earlier tasks need, forgets almost nothing: BWT −0.11. That paper describes such a model as stable, with little forgetting but limited plasticity ([li2025became](../../../literature/li2025became.md), pp. 2, 5–7).
- **It still ends 7.71 points below** multi-task training (71.81% against 79.52%). With almost no forgetting, the gap isn't forgetting: in that paper's terms, it is what was never learned. That paper's own method raises the score mainly by lowering intransigence, while keeping a good BWT ([li2025became](../../../literature/li2025became.md), p. 8).

(Part of such a gap may also come from never seeing the tasks together, see [co-observation](co-observation.md).)

## Loss of plasticity

The trade-off is about one step. A different, slower problem appears over long sequences: a network that simply keeps training, with no protection of the past at all, can gradually lose the ability to learn.

Deep-learning systems "may also lose their ability to learn on new examples, a phenomenon called loss of plasticity" ([Dohare et al., 2024][dohare], p. 1). It is "different but complementary" to forgetting ([Dohare et al., 2024][dohare], p. 2).

**The evidence:** a network trained on a long sequence of two-class ImageNet tasks, each new pair of classes learned from the state the previous one left. Accuracy "dropped from 89% accuracy on an early task down to 77%, about the level of a linear network, on the 2000th task" ([Dohare et al., 2024][dohare], p. 1). The pattern was common: "performance first improves, then falls substantially, ending near or below the linear baseline", across many architectures, settings and optimizers ([Dohare et al., 2024][dohare], p. 7).

**What goes wrong inside**, measured on a long sequence of digit tasks ([Dohare et al., 2024][dohare], pp. 11–13):

- **Dead units:** more and more hidden units stop responding to any input; up to 25% after 800 tasks for one setting.
- **Growing weights:** the average size of the weights rises steadily, which is linked to unstable learning.
- **Collapsing diversity:** the internal representation uses fewer and fewer effective dimensions (its **effective rank** falls), so each new task starts from a narrower set of features.

Each of these "partially explains" the loss ([Dohare et al., 2024][dohare], p. 13).

**What helps:** keeping the weights small (L2 regularization), particularly combined with small random perturbations of the weights, and **continual backpropagation**, which reinitializes "a small fraction of less-used units" as training goes on ([Dohare et al., 2024][dohare], p. 1).

**Related effects:**

- **Warm-starting:** training first on part of a dataset, then on all of it, "can lead to much lower final performance compared to the case in which the network is trained once on the entire dataset" ([Dohare et al., 2024][dohare], p. 3, citing earlier work).
- **After merging:** models obtained by merging can end up in flat regions where they adapt poorly to the next task, which one paper calls "kinetic dormancy" ([wang2026revitalizing](../../../literature/wang2026revitalizing.md), p. 4).
- **Even with all the data:** a model that keeps training on all chunks seen so far, from its previous state, ends below one trained once from scratch on everything: by 0.93 points in one supervised image setting, and by 6.71 in one self-supervised setting ([Hess et al., 2026][hess], Tables 2 and 4, pp. 20–21). That study attributes this gap to loss of plasticity ([Hess et al., 2026][hess], p. 4).

## Key points

- **Plasticity** is the ability to keep learning new things; **stability** is the ability to keep the old. A continual learner needs both.
- **The trade-off:** every method has a knob between protecting the old and learning the new; turning it one way costs the other.
- **Measured** by what was never learned (intransigence: a reference model minus the score just after learning), next to what was learned and lost (backward transfer).
- **A method that forgets nothing can still fall short** of joint training, because it learned each task less well.
- **Loss of plasticity:** over long sequences, plain networks can lose the ability to learn, with dead units, growing weights and collapsing representations; keeping weights small and reinitializing unused units help.

## Sources

- De Lange, M., et al. (2021), [A continual learning survey: Defying forgetting in classification tasks][delange], arXiv:1909.08383 (v3): definitions of plasticity and stability, the dilemma (p. 1), hyperparameters that balance the trade-off (Section 4, p. 4). Read on 2026-12-02.
- [Catastrophic interference (Wikipedia)][wiki]: lookup tables against networks on the stability–plasticity spectrum, "sensitive to, but not disrupted by". Read on 2026-12-02.
- Dohare, S., Hernandez-Garcia, J. F., Rahman, P., Mahmood, A. R., and Sutton, R. S., [Maintaining Plasticity in Deep Continual Learning][dohare], arXiv:2306.13812 (v3, 2024), published in Nature (2024) as "Loss of plasticity in deep continual learning": definition and evidence of loss of plasticity, its remedies (p. 1), its relation to forgetting (p. 2), warm-starting (p. 3), the ImageNet sequence (Section 2, pp. 5–7), dead units, weight growth and effective rank (Section 4, pp. 11–13). Read on 2026-12-02.
- Hess, T., Jha, A., van de Ven, G. M., and Tuytelaars, T. (2026), [Forgetting, Plasticity, and Co-observation: A Third Facet of Continual Learning][hess], CoLLAs 2026; arXiv:2608.18803 (v1): the gap between incremental and offline joint training, attributed to loss of plasticity (p. 4; Tables 2 and 4, pp. 20–21). Read on 2026-12-02.
- [li2025became](../../../literature/li2025became.md): stable and plastic models (pp. 2, 5–7), intransigence and the split of final accuracy (Eqs. 27 and 29, pp. 8, 15), results on 10-Split CIFAR-100 (Tables 1 and 11, pp. 6, 17), gains from plasticity (p. 8).
- [wang2026revitalizing](../../../literature/wang2026revitalizing.md): loss of plasticity after merging (p. 4).
- Saha, G., Garg, I., and Roy, K. (2021), [Gradient Projection Memory for Continual Learning][gpm], arXiv:2103.09762: the name behind GPM (title only). Read on 2026-12-02.

[delange]: https://arxiv.org/abs/1909.08383
[wiki]: https://en.wikipedia.org/wiki/Catastrophic_interference
[dohare]: https://arxiv.org/abs/2306.13812
[hess]: https://arxiv.org/abs/2608.18803
[gpm]: https://arxiv.org/abs/2103.09762
