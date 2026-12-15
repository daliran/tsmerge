# Continual merging

**In one sentence:** continual merging folds fine-tuned models into one merged model as they arrive, one at a time, keeping only the merged model and the pre-trained one, never the earlier models or their data; its methods differ in how they scale, project or steer each new model so that earlier tasks aren't drowned out.

- **Builds on:**
  - [Continual learning](../continual-learning.md)
  - [Weight-space geometry](weight-space-geometry.md)
  - [Loss landscape](loss-landscape.md)
  - [Fisher information](fisher-information.md)
  - [Task arithmetic](task-arithmetic.md)
  - [Model merging](model-merging.md)
  - [Interference reduction](interference-reduction.md)
- **Used by:** [Continual learning in time series](../../../time-series/learning/continual-learning-in-time-series.md), the [method](../../../../method/README.md).

## Words used here

- **Stream:** the sequence of tasks, or of fine-tuned models, in order of arrival.
- **ACC** (average accuracy): the final merged model's accuracy, averaged over all tasks of the stream.
- **BWT** (backward transfer): how much the accuracy on earlier tasks changed between just after they were merged and the end; negative means forgetting ([tang2025merging](../../../../literature/tang2025merging.md), p. 32). The [transfer matrix](../transfer-matrix.md) defines both.

## The idea

[Model merging](model-merging.md) usually assumes all fine-tuned models are available at once, and merges them in one step. In many settings they are not: models arrive over time, and keeping every one of them costs memory that grows with their number ([tang2025merging](../../../../literature/tang2025merging.md), pp. 1–2, p. 4).

**Continual merging** updates the merged model each time a new one arrives ([tang2025merging](../../../../literature/tang2025merging.md), Eq. 2, p. 3):

$$\theta^{(t)}_{\text{merged}} = \mathrm{ContinualMerge}\big(\theta^{(t-1)}_{\text{merged}};\ \theta^{(0)},\ \theta^{(t)}\big)$$

with $\theta^{(0)}$ the pre-trained model and $\theta^{(t)}$ the model fine-tuned on task $t$. At each step only three models are held: the merged one, the new one and the pre-trained one, so memory doesn't grow with the number of tasks ([tang2025merging](../../../../literature/tang2025merging.md), p. 4).

![Diagram: the kept pre-trained model θ₀ is fine-tuned on the new task t, giving the new model θ_t and its task vector θ_t − θ₀. A continual merging rule takes the new model, the kept merged model after t − 1 tasks, and θ₀, and produces the merged model after t tasks, which is kept for the next arrival. The new model is discarded after merging, with its training data](assets/continual-loop.png)

*Source: [assets/continual-loop.mmd](assets/continual-loop.mmd)*

- **What is kept:** two models, whatever the length of the stream.
- **What is lost:** each specialist and its data, once merged; a mistake in one merge can't be undone later by re-merging the originals.

It sits between two neighbors:

- unlike [sequential fine-tuning](../sequential-fine-tuning.md), each task can be trained from the pre-trained model, independently, and combined afterwards;
- unlike [joint training](../../joint-training.md), it never needs the data of all tasks together.

## What makes it hard

- **Order matters.** Merging all models at once is the same whatever their order; merging them one by one "may not" be, so the final model depends on the order of arrival ([tang2025merging](../../../../literature/tang2025merging.md), Eqs. 3–4, p. 4).
- **Early tasks fade.** "As earlier parameter information is gradually diminished throughout the sequential process, the final model might not completely encapsulate the knowledge from all individual tasks" ([tang2025merging](../../../../literature/tang2025merging.md), p. 4).
- **The merged model drifts.** Adding task vectors one after another moves the merged model ever further from the pre-trained one, out of the region where the sum works ([tang2025merging](../../../../literature/tang2025merging.md), pp. 4–5; [anon2026quasi](../../../../literature/anon2026quasi.md), p. 6).
- **Merges can't see the past.** Rules that reduce interference by looking at all task vectors together ([interference reduction](interference-reduction.md)) only see two at a time: under this constraint, merging methods lost up to about 6 points on one image benchmark ([wang2026revitalizing](../../../../literature/wang2026revitalizing.md), Table 8, p. 11).

## The simple rules and their scaling

Three baselines show what the scaling does ([tang2025merging](../../../../literature/tang2025merging.md), pp. 32–33; [lin2026unlocking](../../../../literature/lin2026unlocking.md), Eqs. 45–49, pp. 17–18):

| Rule | Update when model $t$ arrives | Each task's weight at the end |
|---|---|---|
| **Continual task arithmetic** | add $\lambda (\theta^{(t)} - \theta^{(0)})$ to the merged model | $\lambda$ each |
| **Running average** | $\frac{t-1}{t}$ of the merged model plus $\frac{1}{t}$ of the new one | $1/T$ each |
| **Fixed share** | $(1 - \eta)$ of the merged model plus $\eta$ of the new one | recent tasks weigh more |

**A worked example of the running average,** with three models: after the second, $\frac{1}{2}\theta^{(1)} + \frac{1}{2}\theta^{(2)}$; after the third, $\frac{2}{3}$ of that plus $\frac{1}{3}\theta^{(3)}$, i.e. $\frac{1}{3}$ of each. The running average gives the same result as averaging all models at once, without keeping them.

![Left: distance of the merged model from the pre-trained one, in units of one task vector, as 20 random, nearly orthogonal task vectors of equal length are merged: adding each with λ = 1 grows as √t, to about 4.5 after 20; the running average shrinks as 1/√t, to about 0.22; the sum divided by √t stays at 1. Right: the weight of each of 10 tasks in the final model: 0.1 each with the running average; with a fixed share of 0.3 for each newcomer, 0.30 for the last task, 0.21 for the ninth, 0.15 for the eighth, down to 0.017 for the second and 0.040 for the first](assets/continual-scaling.png)

- **Left:** with nearly orthogonal task vectors, the plain sum drifts away as $\sqrt{t}$, while the average shrinks every task's contribution; dividing the sum by $\sqrt{t}$ keeps the distance constant. This is why the projection methods below rescale by about $\sqrt{t}$.
- **Right:** a fixed share forgets the early tasks geometrically (the first task keeps a little more than the second only because it was the starting point); the running average weighs all tasks equally.
- This figure is a computation made for this doc with random vectors, not a published result.

## Projection methods: OPCM and QOMM

**OPCM** (Orthogonal Projection-based Continual Merging) keeps each new task vector only in directions the merged model hasn't used yet, then rescales ([tang2025merging](../../../../literature/tang2025merging.md), pp. 4–6, Algorithm 1):

1. **Per layer:** take the merged model's task matrix (merged minus pre-trained weights) and its SVD (singular value decomposition).
2. **Find its main directions:** the fewest singular directions that hold a share $\alpha$ of its strength; $\alpha = 0.5$ in every experiment.
3. **Project** the new task matrix onto the part orthogonal to them ([weight-space geometry](weight-space-geometry.md#subspaces-projecting-away-from-several-earlier-updates)); only linear layers are projected, other weights are averaged.
4. **Add and rescale:** add the projected update to the merged one, and divide by a factor $\lambda^{(t)}$ chosen to keep the distance from the pre-trained model stable; in practice it "closely follow[s]" $\sqrt{t}$.

The authors prove that the projected update is orthogonal to the merged one, and that with $\lambda^{(t)} = \sqrt{t}$ the merged model stays no further from the pre-trained one than the largest single task vector ([tang2025merging](../../../../literature/tang2025merging.md), Theorems 5.1–5.2, pp. 6–7). A new model that mostly repeats the merged one contributes only its new part ([tang2025merging](../../../../literature/tang2025merging.md), Corollary A.2, p. 26).

**QOMM** (Quasi-Orthogonal Model Merging) uses the same scheme with a rescaling of exactly $\sqrt{i}$, and adds a training choice: only the attention matrices of the transformer are fine-tuned, which the authors hypothesize makes task vectors more orthogonal ([anon2026quasi](../../../../literature/anon2026quasi.md), pp. 4–6). The training choice matters: on 50 image tasks, the projection alone reached 52.60%, and with attention-only fine-tuning 77.84% ([anon2026quasi](../../../../literature/anon2026quasi.md), Table 3, p. 9). Unlike OPCM, each task is fine-tuned from the previous task's fine-tuned model, not from the pre-trained one ([anon2026quasi](../../../../literature/anon2026quasi.md), p. 5).

## Methods that search or steer: TRM and ODE-M

These use some data at merge time to choose the merged model, instead of a fixed formula.

**TRM** (Trajectory Regularized Merging) works under a strict storage rule, keeping only the pre-trained model, the previous merged model and the new fine-tuned one, and fine-tunes each task from the previous merged model ([wang2026revitalizing](../../../../literature/wang2026revitalizing.md), pp. 1–4):

- it searches the merged task vector on a small plane: the line between the previous and the new task vector, plus one random direction orthogonal to their difference, i.e. two coefficients ([wang2026revitalizing](../../../../literature/wang2026revitalizing.md), Eqs. 4–6, p. 4);
- the two coefficients minimize, on the new task's data, the new task's loss, a term that keeps hidden representations close to those of both models, and a term that keeps gradients large, so the next task can still be learned ([wang2026revitalizing](../../../../literature/wang2026revitalizing.md), Eqs. 7–12, pp. 4–5).

**ODE-M** sees each merge as a path from the current merged model to the new one, and walks along it ([lin2026unlocking](../../../../literature/lin2026unlocking.md), pp. 4–5, Algorithm 1):

- the walk heads toward the new model, but the part of each step that would raise the loss on a small **calibration set** of past tasks' samples is damped, to avoid crossing a barrier of the [loss landscape](loss-landscape.md);
- it stops at time $t_k = 1/k$ for the $k$-th model; without damping, this is exactly the running average ([lin2026unlocking](../../../../literature/lin2026unlocking.md), Eq. 18, p. 5, and Eq. 45, p. 17).

## A Bayesian coefficient: BECAME

**BECAME** (Bayesian continual learning with adaptive model merging) merges a stable model and a plastic one along the line between them, with a coefficient computed in closed form from [Fisher information](fisher-information.md#use-3-choosing-a-merging-coefficient) ([li2025became](../../../../literature/li2025became.md), pp. 4–7):

- **Two models per task:** one trained with gradient projection, a method that limits changes to what earlier tasks need, so it forgets little but learns less; one trained further without constraints, so it learns more but forgets ([li2025became](../../../../literature/li2025became.md), pp. 5–6).
- **A better point exists in between:** the authors prove that somewhere on the line between the old model and the new one, the total loss over all tasks is no higher than at either end ([li2025became](../../../../literature/li2025became.md), Lemma 3.1, p. 4).
- **The coefficient** weighs the new task's curvature against the accumulated curvature of all earlier tasks; the only extra storage is that accumulated diagonal Fisher, about the size of the model ([li2025became](../../../../literature/li2025became.md), p. 17).
- The coefficients it found fall with the task index, close to $1/t$: 0.54, 0.33, 0.23 and 0.17 for tasks 2 to 5 in one experiment ([li2025became](../../../../literature/li2025became.md), Figure 13, p. 21).

## Fine-tuning from the running merge: Best-in-TIME

A study of merging models over time compares, for each new task, which model to fine-tune from and which model to deploy ([dziadzio2025how](../../../../literature/dziadzio2025how.md), pp. 3–5):

- **Start from the running merge:** each new task is fine-tuned from an exponential moving average (EMA) of the models trained so far, not from the original model.
- **Deploy the running merge:** after each task, the new model is merged into the average, and the average is what is used.

This combination, called Best-in-TIME, "stands out consistently" among the choices tested, and which merging rule is used then matters little ([dziadzio2025how](../../../../literature/dziadzio2025how.md), p. 7). It keeps only the running average and the latest model.

**Our reading:** it is both a chain, since each task starts from what came before, and a merge, since the deployed model is an average; so its models don't all start from the same original model, as task arithmetic's task vectors do.

## How they compare

| Method | Kept between tasks | Data at merge time | Main idea | Coefficient |
|---|---|---|---|---|
| Continual task arithmetic | pre-trained, merged | none (validation for λ) | add each task vector | fixed λ |
| Running average | merged | none | average | $1/t$ |
| OPCM | pre-trained, merged | none | project onto unused directions, rescale | about $1/\sqrt{t}$ |
| QOMM | pre-trained, merged | none | as OPCM, attention-only fine-tuning | $1/\sqrt{t}$ |
| TRM | pre-trained, merged | the new task's data | search a small plane with three losses | learned |
| ODE-M | pre-trained, merged | a calibration set from past tasks | damp loss-raising steps along the path | $1/t$ stopping time |
| BECAME | merged, accumulated Fisher | the new task's data | Bayesian line search in closed form | from curvature |

Published results, on streams of image tasks with a CLIP (Contrastive Language-Image Pre-training) image model with a ViT-B/32 (Vision Transformer) encoder ([lin2026unlocking](../../../../literature/lin2026unlocking.md), Table 1, p. 6):

![Average accuracy at the end of streams of 8, 14 and 20 image tasks. One fine-tuned model per task: 90.4, 89.3, 89.8. ODE-M, which uses 1,024 past samples: 79.6, 74.1, 67.1. Sequential fine-tuning, one run: 79.8, 67.4, 62.6. OPCM: 75.5, 71.9, 65.7. Continual task arithmetic: 67.5, 66.5, 60.6. Running average: 66.3, 65.4, 61.1. Continual TIES: 49.0, 66.2, 59.9](assets/continual-published.png)

- **All methods lose accuracy as the stream grows,** and all stay far below one model per task: at 20 tasks, 67.1% at best against 89.8%.
- **OPCM beats the simple rules** by 4.6 to 8 points over the strongest baseline in each setting, with no data at merge time ([tang2025merging](../../../../literature/tang2025merging.md), Table 1, p. 7).
- **ODE-M is highest,** but it uses past data, and its forgetting (BWT) is often worse, especially on long streams ([lin2026unlocking](../../../../literature/lin2026unlocking.md), Table 1, p. 6).
- **Merging one at a time costs accuracy:** OPCM reaches 75.5% on 8 tasks, while the best rule merging all 8 at once reaches 83.1% ([tang2025merging](../../../../literature/tang2025merging.md), Table 7, p. 38).

**Against joint training,** in the papers that report it: on 14 image class-incremental settings, QOMM averages 77.49% against 87.38% for one model trained on all the data ([anon2026quasi](../../../../literature/anon2026quasi.md), Table 1, p. 8); on ImageNet-R with 10 tasks, TRM reaches 83.2% against 86.5% ([wang2026revitalizing](../../../../literature/wang2026revitalizing.md), Table 1, p. 6).

**Cost:** OPCM takes about 9 seconds per model, against 20 to 30 minutes per task for sequential fine-tuning ([tang2025merging](../../../../literature/tang2025merging.md), p. 27, p. 37); ODE-M takes about 2 to 4 minutes per merge ([lin2026unlocking](../../../../literature/lin2026unlocking.md), Table 5, p. 8).

## Limits

- **Still far from joint training and from separate models,** and the gap grows with the stream.
- **Order dependence:** results are averaged over random task orders (10 in OPCM's and ODE-M's experiments), because the order changes them ([tang2025merging](../../../../literature/tang2025merging.md), p. 8).
- **Data:** the projection methods need none at merge time; TRM, ODE-M and BECAME use the new task's or past tasks' data, which must be stated when comparing them.
- **Assumptions:** projection assumes new tasks bring new directions; when a new task vector mostly repeats the merged one, most of it is discarded.
- **Evidence:** all these results come from image classification, mostly with CLIP image models.

## Key points

- **Continual merging** folds each new fine-tuned model into one merged model and then drops it, keeping only the merged and the pre-trained models: memory stays constant.
- Its difficulties: the **order** of arrival matters, **early tasks fade**, the merged model **drifts**, and each merge sees only two models.
- **Scaling** decides who counts: a plain sum drifts as $\sqrt{t}$, a running average weighs all tasks equally, a fixed share favors recent tasks.
- **Best-in-TIME** fine-tunes each new task from the running merge and deploys the running merge; it stands out in a study of merging over time.
- **OPCM** and **QOMM** project each new task vector away from the merged model's main directions and rescale by about $\sqrt{t}$; **TRM** and **ODE-M** use data to search or steer the merge; **BECAME** sets the coefficient from Fisher information.
- On image streams, the best of them stay **below merging all models at once, and below joint training**.

## Sources

- [tang2025merging](../../../../literature/tang2025merging.md): the setting and its challenges (pp. 1–5), OPCM and its theory (pp. 4–7, 26), the baselines (pp. 32–33), results, costs and the comparison with merging at once (Tables 1, 2, 7; pp. 7–8, 27, 37–38).
- [anon2026quasi](../../../../literature/anon2026quasi.md): QOMM, the √i rescaling and attention-only fine-tuning (pp. 4–6), results (Tables 1 and 3, pp. 8–9).
- [wang2026revitalizing](../../../../literature/wang2026revitalizing.md): the strict storage constraint and its cost (p. 1, Table 8, p. 11), TRM (pp. 4–5), results (Table 1, p. 6).
- [lin2026unlocking](../../../../literature/lin2026unlocking.md): ODE-M (pp. 4–5, Eq. 18, Algorithm 1), the continual baselines (Eqs. 45–49, pp. 17–18), results and cost (Tables 1 and 5, pp. 6, 8).
- [dziadzio2025how](../../../../literature/dziadzio2025how.md): initialization and deployment over time, Best-in-TIME (pp. 3–8).
- [li2025became](../../../../literature/li2025became.md): BECAME, its lemma and coefficient (pp. 4–7), storage (p. 17), the coefficients found (Figure 13, p. 21).
- The scaling figure is a computation made for this doc with random vectors, not a published result.
