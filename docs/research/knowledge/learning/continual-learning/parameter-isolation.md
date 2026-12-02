# Parameter isolation

**In one sentence:** parameter isolation gives each task or chunk its own parameters (a masked share of one network, an added module, or a whole model of its own) and freezes them once learned, so later learning cannot overwrite them; it forgets nothing, but the model grows or fills up, and at test time something must say which parameters to use.

- **Builds on:** [Continual learning](continual-learning.md).
- **Used by:** [Model merging](model-merging/model-merging.md).

## Words used here

- **Task identity (task label):** the information saying which task an input belongs to. An **oracle** is a test setting where it is given.
- **Router (gate):** a component that guesses the task, or the right parameters, from the input itself.
- **Specialist (expert):** a model, or part of one, trained for one task only.

## The idea

[Forgetting](forgetting.md) happens because the same weights serve every task, and training on the new task moves them. The most direct cure: don't share. Give each task its own weights and never touch them again.

This family "dedicates different model parameters to each task, to prevent any possible forgetting" ([De Lange et al., 2021][delange], p. 4). The price is paid elsewhere:

- **Size:** separate parameters take room, either by growing the model or by using up a fixed one.
- **Choice:** at test time the model must know which task's parameters to use.

An everyday analogy: a notebook per subject. Nothing written in the chemistry notebook can smudge the history notes, but there are more notebooks to carry, and before answering a question one must pick the right notebook.

## The three ways

![Three ways of giving each task its own parameters. Masks: one network; task 1 uses a set of weights, frozen; task 2 uses task 1's weights plus its own. Added parts: a shared part frozen after task 1, with a part added for task 1 and another for task 2. Specialists: one model per task. A test input goes through a decision, "which task?", told (task identity) or guessed (router), which selects task 1's mask, task 1's added part with the shared part, or task 1's model](assets/isolation-kinds.png)

*Source: [assets/isolation-kinds.mmd](assets/isolation-kinds.mmd)*

The survey distinguishes a **fixed** architecture, where parts of one network are allocated to each task, from **dynamic** architectures that grow, with new branches or a model copy per task ([De Lange et al., 2021][delange], Section 3.3 and Figure 1, pp. 3–4).

| Way | What each task gets | Size as tasks are added | Example |
|---|---|---|---|
| **Masks** | a subset of the weights of one network, chosen by a binary mask | fixed network, plus a small mask; capacity runs out | PackNet, HAT |
| **Added parts** | new modules or columns beside frozen old ones | grows with every task | Progressive Neural Networks; a small module per task ([parameter-efficient fine-tuning](../parameter-efficient-fine-tuning.md)) |
| **Specialists** | a whole model | one full model per task | one fine-tuned model per task; Expert Gate |

### Masks: PackNet

PackNet fits several tasks into one network by pruning: after training a task, it frees the weights that task doesn't need and gives them to the next ([Mallya and Lazebnik, 2018][packnet], Section 3, pp. 3–4):

1. **Train** the network on task 1.
2. **Prune:** in every layer, set the smallest weights (by absolute value, e.g. 50% or 75% of them) to zero, and briefly retrain to recover. The surviving weights belong to task 1 and are frozen from now on.
3. **Train task 2** using only the freed weights; task 2 can also read task 1's frozen weights. Prune again, freeze task 2's survivors.
4. **Repeat** until all tasks are added "or no more free parameters are available".
5. **At test time,** apply the task's mask, so the network computes exactly what it computed for that task.

Since a weight first used by task $K$ is also used by every later task, a mask needs only $\log_2 N$ bits per weight for $N$ tasks, not one bit per task ([Mallya and Lazebnik, 2018][packnet], p. 3).

**A worked example**, with the paper's numbers: weights stored with 32 bits each, 4 tasks in total.

- Mask cost per weight: $\log_2 4 = 2$ bits, so the masks add $2 / 32 = 1/16$ of the network's size.
- For the paper's image network of 537 MB, adding one and three tasks cost "only ∼17 MB and ∼34 MB" ([Mallya and Lazebnik, 2018][packnet], p. 3).
- Four separate networks would cost four times the size.

HAT (Hard Attention to the Task) learns masks over units instead of pruning weights, in a single training phase ([De Lange et al., 2021][delange], p. 6).

### Added parts: Progressive Neural Networks

A progressive network starts with one network, a **column**, for task 1. For each new task it freezes all existing columns and adds a new one, which receives the old columns' features through **lateral connections**: it can "reuse, modify or ignore previously learned features" ([Rusu et al., 2016][pnn], pp. 2–3).

- **No forgetting by construction:** old columns are frozen and new features don't flow back into them, "hence no catastrophic forgetting" ([Rusu et al., 2016][pnn], p. 3).
- **Transfer is kept:** the new column starts from everything learned so far, through the lateral connections.
- **Growth:** the number of hidden units grows linearly with the number of columns and, with all the lateral connections, "the number of parameters grows quadratically" ([Rusu et al., 2016][pnn], Appendix B, p. 10).

Adding a small module per task to a frozen pre-trained model is the same idea at a smaller scale: each task's adapter or low-rank update is its own isolated parameters ([parameter-efficient fine-tuning](../parameter-efficient-fine-tuning.md)).

### Specialists

The simplest form: fine-tune a separate copy of the model for each task ("dedicate a model copy to each task", [De Lange et al., 2021][delange], p. 4). It is also the usual upper reference for one task at a time: "Individual Networks ... achieving the highest possible accuracies by dedicating all the resources of the network for that single task" ([Mallya and Lazebnik, 2018][packnet], p. 4).

Its costs are the clearest of the three: one full model per task to store, and "linearly increasing test time as new tasks are added" if several must be run ([Li and Hoiem, 2017][lwf], p. 1).

## Choosing among them

Every isolation method must decide, at test time, which parameters to use. Most of them "require a task oracle, activating corresponding masks or task branch during prediction", which limits them to settings with one output per task; they are "incapable to cope with a shared head between tasks" ([De Lange et al., 2021][delange], p. 4). That is the easy, task-incremental [scenario](continual-learning.md#the-scenarios); when the task must be inferred, something has to infer it.

| Way to choose | How | Example |
|---|---|---|
| **Told** | the task identity comes with the input | a system that knows which sensor or which customer the data come from |
| **Routed by input similarity** | each task keeps a small model of its own inputs; a test input goes to the task whose inputs it most resembles | Expert Gate |
| **Learned gate, per input** | a small network weighs the specialists for each input and combines their outputs | mixture of experts |

**Expert Gate** trains one small autoencoder per task on that task's inputs. At test time each autoencoder tries to reconstruct the input; "the autoencoder with the lowest reconstruction error is used like a switch, selecting the corresponding expert model" ([Aljundi et al., 2017][gate], p. 2). On its image tasks the gate picked the right expert for 99.2% of test images, and the results matched those of separate models that were given the task label ([Aljundi et al., 2017][gate], p. 6).

A **mixture of experts** combines specialists inside one model: a gating network $G$ gives each expert $E_i$ a weight for each input $x$, and the output is the weighted sum ([Shazeer et al., 2017][moe], Eq. 1, p. 3):

$$y = \sum_i G(x)_i \, E_i(x)$$

- **Inputs:** the input $x$, the experts, and the gate. **Output:** one prediction.
- With a sparse gate, most weights $G(x)_i$ are zero and those experts aren't run, so capacity can grow without the cost of running every expert.
- It is a general architecture, not a continual method in itself; a known pitfall is that the gate "tends to converge to a state where it always produces large weights for the same few experts" ([Shazeer et al., 2017][moe], p. 5).

## A computed example and published results

![Left: top-1 errors (%) of three fine-grained image tasks added to one ImageNet-trained network. Only a new last layer per task (1 model, 562 MB): CUBS 37, Stanford Cars 56, Flowers 20. Learning without forgetting, LwF (1 model, 562 MB): 30, 23, 15. PackNet (1 model with masks, 595 MB): 25, 16, 10. One network per task (4 models, 2,173 MB): 23, 14, 9. Right: toy with two specialists whose rules are opposite, test accuracy on both tasks against the distance between the two tasks' input bands. With the task given, accuracy stays at 99–100%. With the task guessed by a router, it is 50% at distance 0, 83% at 1, 97% at 2 and 99% from 2.5 on](assets/isolation-routing.png)

- **Left, masks against separate models** ([Mallya and Lazebnik, 2018][packnet], Table 2, p. 5): PackNet stays within about 1 to 2.4 points of one network per task (24.95% against 22.57% error on birds), at about a quarter of the storage (595 MB against 2,173 MB), and well ahead of training only a new last layer or of LwF ([regularization](regularization.md#learning-without-forgetting-lwf)). The tasks: CUBS (bird species), Stanford Cars (car models) and Oxford Flowers (flower species).
- **Right, the cost of not knowing the task** (computed for this doc): two specialists, each perfect on its own task, whose rules are opposite. Told the task, they score 99–100% at any distance. With a router that guesses the task from where the input lies, accuracy depends on how distinct the tasks' inputs are: 50% when they overlap completely (every wrong guess is a wrong answer), 83% at a distance of twice the spread, 97% at four times.

The survey's comparison shows the same strengths and weakness ([De Lange et al., 2021][delange], p. 8):

- **Best final accuracy:** "With 49.13% average accuracy, PackNet shows highest overall performance after training all tasks", on ten Tiny ImageNet tasks where fine-tuning reaches 21.30% and joint training 55.70%.
- **No forgetting:** masking "allows complete knowledge retention until the end of the task sequence".
- **Less room for new tasks:** "due to compression PackNet only has a fraction of the total model capacity available. Therefore, it typically performs worse on new tasks compared to other methods."

## Trade-offs

| | Gains | Costs |
|---|---|---|
| **Forgetting** | none: old parameters are frozen or masked | |
| **Learning new tasks** | each task can be fitted on its own | with masks, each new task gets a smaller share; with separate models, nothing learned later improves old tasks (no positive backward transfer) |
| **Size** | masks are cheap: $\log_2 N$ bits per weight | growing models grow linearly (specialists) or faster (progressive networks); a fixed network "inherently limits the total number of tasks" ([De Lange et al., 2021][delange], p. 6) |
| **At test time** | one task's parameters are as fast as one model | the task must be told or guessed; a wrong guess means a wrong model |

These costs are what [model merging](model-merging/model-merging.md) addresses from the other side: it starts from specialists, one fine-tuned model per task, and combines them into a single model, which removes the need to store and choose, at the price of bringing back [interference](interference.md) between the tasks.

## Key points

- **Parameter isolation** gives each task its own parameters and freezes them, so later tasks can't overwrite them: no forgetting.
- **Three ways:** masks over one fixed network (PackNet), added parts beside frozen ones (progressive networks, per-task modules), or one model per task (specialists).
- **The costs:** the model grows or its capacity runs out, and new tasks may get less room.
- **Choosing the parameters** needs the task identity, or a router that guesses it from the input (Expert Gate) or weighs experts per input (mixture of experts); when tasks' inputs overlap, routing errors become prediction errors.
- **Merging specialists** into one model is the opposite trade: no routing and one model, but the tasks share weights again.

## Sources

- De Lange, M., et al. (2021), [A continual learning survey: Defying forgetting in classification tasks][delange], arXiv:1909.08383 (v3): the family, fixed and dynamic architectures, the task oracle, Expert Gate (Section 3.3 and Figure 1, pp. 3–4), PackNet's limit on tasks and HAT (Section 5.3, p. 6), results on Tiny ImageNet (Section 6.2.1, p. 8). Read on 2026-12-02.
- Mallya, A., and Lazebnik, S. (2018), [PackNet: Adding Multiple Tasks to a Single Network by Iterative Pruning][packnet], CVPR 2018; arXiv:1711.05769 (v2): the procedure and mask storage (Section 3, pp. 3–4), individual networks as reference (p. 4), errors and sizes on three fine-grained tasks (Table 2, p. 5). Read on 2026-12-02.
- Rusu, A. A., et al. (2016), [Progressive Neural Networks][pnn], arXiv:1606.04671 (v4): columns, lateral connections and no forgetting (Section 2, pp. 2–3), growth and the task label (Limitations, p. 3), quadratic growth of parameters (Appendix B, p. 10). Read on 2026-12-02.
- Aljundi, R., Chakravarty, P., and Tuytelaars, T. (2017), [Expert Gate: Lifelong Learning with a Network of Experts][gate], CVPR 2017; arXiv:1611.06194: autoencoder gates (p. 2), routing accuracy and comparison with task-labeled models (p. 6). Read on 2026-12-02.
- Shazeer, N., et al. (2017), [Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer][moe], arXiv:1701.06538: the mixture-of-experts layer (Section 2, Eq. 1, p. 3), imbalance of the gate (Section 4, p. 5). Read on 2026-12-02.
- Li, Z., and Hoiem, D. (2017), [Learning without Forgetting][lwf], arXiv:1606.09282 (v3): the test-time cost of one network per task (p. 1). Read on 2026-12-02.
- The routing toy (right panel of the second figure) is computed for this doc (small networks on synthetic data, fixed seed); it is an illustration, not a published result.

[delange]: https://arxiv.org/abs/1909.08383
[packnet]: https://arxiv.org/abs/1711.05769
[pnn]: https://arxiv.org/abs/1606.04671
[gate]: https://arxiv.org/abs/1611.06194
[moe]: https://arxiv.org/abs/1701.06538
[lwf]: https://arxiv.org/abs/1606.09282
