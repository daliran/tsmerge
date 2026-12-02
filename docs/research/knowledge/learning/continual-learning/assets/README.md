# Assets of the continual-learning docs

The pictures shown in the continual-learning docs of this folder.

- **Plots** are drawn by [make_figures.py](make_figures.py) (how to run it: [the knowledge README](../../../README.md#figures)). The synthetic ones are illustrative: small toy models or simulations, each with its own fixed seed. The ones with published numbers copy them from the sources named in each figure and in its doc.
- **Diagrams** are rendered from their Mermaid sources with `scripts/render_diagrams.sh` ([how diagrams are made](../../../../../engineering/assets/README.md)); `rendered.sha256` records each source's hash at its last render.
- **To add a figure:** one function in `make_figures.py` with its own seed, called at the bottom of the script, and one line in the table below.

| Figure | What it shows | Shown in |
|---|---|---|
| cl-setting.mmd, cl-setting.png | Chunks arriving one at a time, each update seeing only the new chunk and what the method carries forward (replay, regularization, parameter isolation, model merging); testing after each update fills the transfer matrix | [continual-learning.md](../continual-learning.md) |
| cl-scenarios.png | Published numbers (van de Ven and Tolias, 2019, Table 4): split MNIST in the task-, domain- and class-incremental scenarios, for fine-tuning, EWC, generated replay and joint training | [continual-learning.md](../continual-learning.md) |
| forgetting-toy.png | Toy network learning task A, then the opposite rule B: accuracy on A collapses within about 20 steps of training on B; joint training solves both; the decision regions after each phase | [forgetting.md](../forgetting.md) |
| plasticity-tradeoff.png | Toy linear classifier learning A then B with a pull back to the old weights: sweeping its strength trades accuracy on A against accuracy on B | [plasticity.md](../plasticity.md) |
| plasticity-gap.png | Published numbers (li2025became, Tables 1 and 11): fine-tuning, a stable gradient-projection method and multi-task training on 10-Split CIFAR-100, accuracy and backward transfer | [plasticity.md](../plasticity.md) |
| transfer-matrix.png | A four-task example accuracy matrix (values placed by hand), with the diagonal, the cells used by forward transfer and the last row marked | [transfer-matrix.md](../transfer-matrix.md) |
| transfer-curves.png | The same example matrix read column by column: each task's accuracy over the steps, and the average over the tasks seen so far | [transfer-matrix.md](../transfer-matrix.md) |
| headroom-example.png | Published numbers (Hess et al., 2026, Table 2): replay and distillation on ImageNet-100 as shares of the gap between fine-tuning in sequence and joint training | [headroom.md](../headroom.md) |
| headroom-noise.png | Simulation: two strategies closing 40% and 60% of the gap, with the same seed noise, under a wide and a narrow headroom | [headroom.md](../headroom.md) |
| coobservation-baselines.mmd, coobservation-baselines.png | The four trainings that isolate co-observation: naive, ensemble, incremental joint, joint | [co-observation.md](../co-observation.md) |
| coobservation-gaps.png | Published numbers (Hess et al., 2026, Tables 1–4): the gap from fine-tuning in sequence to joint training split into forgetting, co-observation and plasticity, in four settings | [co-observation.md](../co-observation.md) |
| coobservation-replay.png | Published numbers (Hess et al., 2026, Table 2): replay buffers and distillation against the ensemble and incremental joint training | [co-observation.md](../co-observation.md) |
| seqft-toy.png | Toy network with one output per task, four tasks in sequence: each task's accuracy along training against joint training; the knobs (learning rate, steps, freezing) trading new-task accuracy against forgetting | [sequential-fine-tuning.md](../sequential-fine-tuning.md) |
| seqft-published.png | Published numbers: more passes per task, more forgetting (Lopez-Paz and Ranzato, 2017, Table 3); continual fine-tuning against one model per task as tasks are added (tang2025merging, Table 1) | [sequential-fine-tuning.md](../sequential-fine-tuning.md) |
| replay-buffer.png | What a memory holds after each task when it keeps the most recent points or uses reservoir sampling; the same toy with replay memories of growing size | [replay.md](../replay.md) |
| replay-published.png | Published numbers: accuracy against memory size for GEM and iCaRL (Lopez-Paz and Ranzato, 2017, Table 2); three DeepMind Lab tasks without and with replay (Rolnick et al., 2019, Figure 3) | [replay.md](../replay.md) |
| regularization-ewc.png | Logistic regression with two weights: the paths of fine-tuning, an equal penalty and EWC from task A's solution, and the trade-off curves of the two penalties | [regularization.md](../regularization.md) |
| regularization-toy.png | The toy with fine-tuning, EWC and LwF against joint training, with shared inputs and with each task in its own region | [regularization.md](../regularization.md) |
| isolation-kinds.mmd, isolation-kinds.png | The three ways of isolating parameters (masks, added parts, specialists) and the choice of the task's parameters at test time | [parameter-isolation.md](../parameter-isolation.md) |
| isolation-routing.png | Published numbers: PackNet against separate networks and LwF (Mallya and Lazebnik, 2018, Table 2); toy: two specialists with opposite rules, task given against task guessed by a router | [parameter-isolation.md](../parameter-isolation.md) |
| interference-toy.png | Change of one task's loss after a step on another against the angle of their gradients; 300 random task pairs on a small network; the cost of adding a finished update for two shapes of the loss | [interference.md](../interference.md) |
| interference-published.png | Published numbers: separate, simultaneous and sequential training on three DeepMind Lab tasks (Rolnick et al., 2019, Figure 3); adding 8 task vectors with and without curvature regularization (porrello2026dataless, Table 1) | [interference.md](../interference.md) |
