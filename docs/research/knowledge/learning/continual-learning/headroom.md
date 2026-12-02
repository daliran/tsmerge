# Headroom

**In one sentence:** headroom is the room left for improvement, the gap between a starting point and an upper reference such as joint training; a strategy is judged by how much of that gap it closes, and when the gap is small, strategies become hard to tell apart.

- **Builds on:** [Comparing results](../../evaluation/comparing-results.md), [Joint training](../joint-training.md), [Transfer matrix](transfer-matrix.md).
- **Used by:** [Co-observation](co-observation.md), the [method](../../../method/README.md).

## Words used here

- **Lower reference:** the score of the simplest option, the one any strategy must beat, e.g. fine-tuning in sequence.
- **Upper reference:** the score of a strong option that a strategy tries to approach, e.g. joint training on all the data.
- **Strategy:** the method being judged, e.g. replay or model merging.

## The idea

A raw score says little on its own. 81% is excellent if the simplest option gets 60% and the best known gets 82%; it is nothing special if the simplest option already gets 80%.

So a strategy is placed between two references:

- **the headroom** is the distance between them: how much there is to gain at all;
- **the strategy's gain** is how far it climbs from the lower reference;
- **the share of the gap it closes** is its gain divided by the headroom.

In continual learning the usual references are the [yardsticks](continual-learning.md#the-yardsticks): fine-tuning in sequence below, [joint training](../joint-training.md) above. The headroom is then what is lost by learning one chunk at a time.

## The measures

With $L$ the lower reference, $U$ the upper reference and $S$ the strategy, all on the same test, run with the same seeds:

| Measure | Formula | Reads as |
|---|---|---|
| **Headroom** | $U - L$ | how much there is to gain |
| **Gain** | $S - L$ | how much the strategy gained, in points |
| **Gap to the reference** | $U - S$ | how much is still missing |
| **Share of the gap closed** | $\dfrac{S - L}{U - L}$ | 0% = no better than the lower reference, 100% = as good as the upper one |
| **Normalized score** | $\dfrac{S}{U}$ | the strategy's score as a fraction of the reference's |

- **The share of the gap closed** puts strategies from different settings on one scale. It is what one says when a method is "closing half the gap" to a reference ([Hess et al., 2026][hess], p. 8).
- **The normalized score** divides by the reference only. One paper divides each task's accuracy by that of a model fine-tuned on that task alone, so that using one fine-tuned model per task scores 1.0 ([ilharco2023editing](../../../literature/ilharco2023editing.md), p. 5).

### A worked example

Lower reference 60%, upper reference 80%, strategy 72%:

- headroom: $80 - 60 = 20$ points;
- gain: $72 - 60 = 12$ points;
- share of the gap closed: $12 / 20 = 60\%$;
- normalized score: $72 / 80 = 90\%$.

The two percentages say different things. The normalized score sounds high because the lower reference is already high; the share of the gap counts only the part a strategy can change.

### A published example

![Horizontal bars, linear-probe accuracy on ImageNet-100 after four chunks. Fine-tuning in sequence (lower reference) 78.27%; joint training (upper reference) 83.68%; headroom 5.41 points. Replay of 3% of each chunk: 79.41%, closes 21% of the gap. Distillation (LwF): 79.93%, 31%. Replay of 15%: 80.55%, 42%. Replay of 30%: 81.27%, 55%](assets/headroom-example.png)

An image dataset split into four chunks, trained one after another ([Hess et al., 2026][hess], Table 2, p. 20):

- **Headroom:** joint training 83.68%, fine-tuning in sequence 78.27%: 5.41 points.
- **Replay** closes more of the gap the more it stores: 21% with 3% of each chunk, 42% with 15%, 55% with 30%.
- **Distillation** (LwF, learning without forgetting) closes 31%.
- **Normalized scores** squeeze all of this together: fine-tuning in sequence already scores 93.5% of joint training, the best replay 97.1%. On that scale, the whole range of strategies fits in under four points.

(Shares computed from the table's means; each mean has a standard error of 0.11 to 0.25 points over 3 seeds.)

## Choosing the references

The share closed depends on both references, so they must be stated.

- **Lower reference:** fine-tuning in sequence is the usual choice in continual learning ([van de Ven and Tolias, 2019][three], p. 6). Other options: the starting model untouched, e.g. a pre-trained model used as it is.
- **Upper reference:** joint training on all the data is the usual one ([van de Ven and Tolias, 2019][three], p. 6). With tasks, one model fine-tuned per task is another; joint training came close to it in one study, 0.994 against 1.0, while merging the per-task models reached 0.912 ([ilharco2023editing](../../../literature/ilharco2023editing.md), p. 25).
- **A finer upper reference:** a model that keeps training on all data seen so far, from its previous state, removes forgetting but keeps the effects of training in steps; it isolates what a single model loses by seeing chunks apart ([Hess et al., 2026][hess], pp. 3–4; [co-observation](co-observation.md)).

**Without an upper reference, the headroom is unknown.** Some continual-merging papers compare only with sequential fine-tuning and with the separate per-task models, not with joint training on all the data ([lin2026unlocking](../../../literature/lin2026unlocking.md), Table 1, p. 6; [tang2025merging](../../../literature/tang2025merging.md), Table 6, p. 36): from their tables, one can tell which method is best, but not how far all of them are from training on everything.

## When the gap is small

The headroom also sets how easy strategies are to tell apart. Every score varies from run to run with the seed ([comparing results](../../evaluation/comparing-results.md#why-one-run-isnt-enough)). That noise is the same whatever the headroom; what changes is its size **relative** to the headroom.

![Two panels, ten seeds each, the share of the gap closed per seed for two strategies whose true shares are 40% and 60%, with the same seed noise (standard deviation 0.5 points). Left, wide headroom from 60 to 80: the seeds cluster tightly, means 41% and 61%, spread 3–4%; the two strategies are clearly apart. Right, narrow headroom from 78.5 to 80: the seeds scatter from below −40% to above 130%, means 22% and 36%, spread 30–50%; the strategies overlap completely](assets/headroom-noise.png)

A simulation: two strategies that truly close 40% and 60% of the gap, with a seed-to-seed standard deviation of 0.5 points on every score (lower reference, upper reference and strategy alike).

- **Wide headroom (20 points):** 0.5 points of noise is 2.5% of the gap. The per-seed shares stay within a few percent of the truth, and B beats A on every seed.
- **Narrow headroom (1.5 points):** the same 0.5 points is a third of the gap. Per seed, a share can fall below 0% or rise above 100%; the means drift far from the truth; A and B can't be told apart with ten seeds.
- **The rule:** before comparing strategies, compare the headroom with the seed-to-seed spread. When the headroom is only a few times the standard deviation, differences between strategies are mostly noise, and many paired seeds are needed ([comparing results](../../evaluation/comparing-results.md#how-many-wins-are-enough)).

(The simulation is illustrative: its numbers come from the chosen noise and gaps, not from any study.)

## Limits

- **The upper reference is not a ceiling.** Joint training can be beaten when tasks conflict ([joint training](../joint-training.md#when-it-isnt-the-best)); a share above 100% then means the strategy beat the reference, not an error.
- **A share hides the scale.** Closing 50% of a 0.5-point gap and 50% of a 20-point gap are very different results; report the headroom next to the share.
- **Averages hide tasks.** The headroom can be large on some tasks and nil on others; the [transfer matrix](transfer-matrix.md) shows where it is.

## Key points

- **Headroom** = upper reference − lower reference: how much there is to gain.
- A strategy is judged by the **share of the gap it closes**, $(S - L) / (U - L)$, reported next to the headroom itself.
- **Normalized scores** ($S / U$) look high whenever the lower reference is high; the share of the gap is more telling.
- **State both references:** usually fine-tuning in sequence below and joint training above; without an upper reference the headroom is unknown.
- **A small headroom** makes strategies hard to tell apart: compare it with the seed-to-seed spread before comparing strategies.

## Sources

- Hess, T., Jha, A., van de Ven, G. M., and Tuytelaars, T. (2026), [Forgetting, Plasticity, and Co-observation: A Third Facet of Continual Learning][hess], CoLLAs 2026; arXiv:2608.18803 (v1): incremental joint training as an upper reference (pp. 3–4), "closing half the gap" (p. 8), the ImageNet-100 results (Table 2, p. 20). Read on 2026-12-02.
- van de Ven, G. M., and Tolias, A. S. (2019), [Three scenarios for continual learning][three], arXiv:1904.07734 (v1): fine-tuning as lower bound, joint training as upper bound (p. 6). Read on 2026-12-02.
- [ilharco2023editing](../../../literature/ilharco2023editing.md): normalized accuracy (p. 5), joint multi-task training against merged task vectors, 0.994 against 0.912 (p. 25).
- [lin2026unlocking](../../../literature/lin2026unlocking.md): a comparison with no joint-training reference (Table 1, p. 6).
- [tang2025merging](../../../literature/tang2025merging.md): a comparison with sequential fine-tuning only (Table 6, p. 36).

[hess]: https://arxiv.org/abs/2608.18803
[three]: https://arxiv.org/abs/1904.07734
