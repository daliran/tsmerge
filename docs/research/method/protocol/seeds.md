# Seeds and repeatability

**In one sentence:** the seeds are 0 to 4, fixed before any run; every random draw has its own generator, so two compared methods get the same data-side randomness; and whether a run must repeat exactly is decided by a measurement on the first real runs.

- **Status:** chosen for the protocol.
- **Builds on:** [when a difference is real](comparing.md), [training](training.md), [what a run records](../../../engineering/runs.md#configjson-what-the-run-computed-with).

## Which seeds

| Where | Seeds |
|---|---|
| Every comparison with one cut, and anomaly detection | 0, 1, 2, 3, 4 |
| Final forecasting comparisons, at each of the 3 cuts | 0, 1, 2 |
| Tuning the original model | 0 |

**Why they are named in advance:** at the 100% cut, runs with 5 seeds exist before the final comparisons, which use 3. Three picked afterwards, out of ten possible choices, could turn "no clear difference" into a win.

## What each seed controls

A run has a **training seed** $s$, one of the above, and an **evaluation seed,** $s + 1$ by default. Each draw below has a generator of its own, made from the seed, the name of the draw and, where it applies, the number of the data dump. Adding a draw in one place so never changes another.

| Draw | Made from | Shared by |
|---|---|---|
| Starting weights of the original model | training seed | every method: they all start from the same original model |
| Starting weights of joint training | training seed | the same weights as the original model's |
| Order of the batches, dropout, hidden patches in training | training seed, data dump | not shared: each method trains on its own batches |
| Position of the replay buffer's stretches, and the windows drawn from them | training seed, data dump | the stretches: every variant of replay |
| Windows used to measure the Fisher information | training seed, data dump | EWC (elastic weight consolidation) and BECAME (Bayesian continual learning with adaptive model merging) |
| Changes dropped by DARE (Drop And REscale) | training seed, data dump | every merge that uses that task vector |
| Injected faults: noise values, positions and signs of anomalies | training seed, data dump | **every method:** they all meet the same faulty data |
| Hidden patches in the validation error and in scoring | evaluation seed | **every model:** scores differ by the model, not by the masks |
| Random scores, the baseline of anomaly detection | evaluation seed | — |

**Why it matters for a comparison:** methods are compared pair by pair on the same seed ([comparing](comparing.md)). If the faults or the scoring masks came from the same generator as the training, two methods with the same seed would meet different faults, and the pair would no longer be a pair.

## Must the same seed give exactly the same result?

Not by itself: some GPU (graphics processing unit) operations add numbers in an order that changes from run to run, and different GPU models round differently. A pair that is very close could so flip when repeated. PyTorch can force exact repetition on one GPU model, at a cost in speed that isn't known until it is measured.

**The rule,** applied once, on the first real runs of ETTh1 (Base, 100% cut, seed 0):

1. Run it twice with exact repetition on, and twice with it off, on the same GPU model.
2. If it costs less than 20% more time, every run uses it.
3. Otherwise it stays off, and the difference between the two repeated runs is reported next to the spread over the seeds, so a reader can see how small a difference means nothing.
4. Either way, one run is repeated on a second GPU model, and the difference is reported. Exact repetition holds only on the same GPU model, and cluster runs may land on several.

`config.json` records the setting of every run, and `run.json` the GPU.
