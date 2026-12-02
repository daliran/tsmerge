# Weight-space geometry

**In one sentence:** a model's weights are a list of numbers, so a model is a point in a space with one axis per weight, and a training update is an arrow between two points; lengths, angles and projections of these arrows describe how updates relate, and whether adding one disturbs another.

- **Builds on:** nothing: a starting point.
- **Used by:**
  - [Loss landscape](loss-landscape.md)
  - [Task arithmetic](task-arithmetic.md)
  - [Interference](../interference.md)
  - [Interference reduction](interference-reduction.md)
  - [Continual merging](continual-merging.md)

## Words used here

- **Weight (parameter):** one number the model learns. A layer's weights form a matrix; all of a model's weights, read one after the other, form one long list.
- **Vector:** a list of numbers, drawn as an arrow from the origin to the point with those coordinates.
- **Dimension:** how many numbers the list holds. A model with $d$ weights lives in a space of dimension $d$.
- **Weight space:** the space of all possible weight lists of one architecture: each point is one model.

## The idea

Take a tiny model with only two weights, $w_1$ and $w_2$. Every choice of the two numbers is a different model, and every model is a point on a plane: $(1, 1)$ is one model, $(3, 1.5)$ another.

Training moves the point. Fine-tuning a pre-trained model at $(1, 1)$ on a task A might end at $(3, 1.5)$: the move is the arrow $(3, 1.5) - (1, 1) = (2, 0.5)$. That arrow is the **update**; when it is the change made by fine-tuning on a task, it is called a **task vector** ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 2).

A real model has millions of weights, so its space has millions of axes. It can't be drawn, but the arithmetic is the same as on the plane: the pictures below are faithful in two or three dimensions, and the formulas carry over unchanged.

![Left: a plane with axes weight 1 and weight 2. The pre-trained model is the point (1, 1); fine-tuning on A moves it to (3, 1.5) with update (2, 0.5), fine-tuning on B moves it to (0.5, 3) with update (−0.5, 2); both updates have length 2.06 and meet at 90 degrees; adding both to the pre-trained point gives (2.5, 3.5). Right: four pairs of arrows and their cosine similarity: same direction 1.00, 45 degrees apart 0.71, orthogonal 0.00, opposite −1.00](assets/weight-space.png)

- **Left:** each dot is a whole model; each arrow is what one fine-tuning changed. The two updates start from the same pre-trained point, so they can be compared and added: following both arrows lands on $(2.5, 3.5)$.
- **Right:** the angle between two arrows says how alike two updates are, whatever their lengths.

## Length: the norm

The **norm** of a vector is its length, the distance from the origin; for a list of numbers it is the square root of the sum of their squares, the Euclidean norm ([Norm][wiki-norm]):

$$\|v\| = \sqrt{v_1^2 + v_2^2 + \dots + v_d^2}$$

- The update $(2, 0.5)$ has length $\sqrt{4 + 0.25} = 2.06$.
- The **distance between two models** is the norm of their difference: how far fine-tuning moved the model is the norm of its task vector.

For a weight matrix, the same sum of squares over all its entries is called the Frobenius norm; it is the norm of the matrix read as one long list.

## Angle: dot product and cosine similarity

The **dot product** multiplies two vectors entry by entry and adds the results: $u \cdot v = u_1 v_1 + \dots + u_d v_d$.

Dividing it by the two lengths gives the **cosine similarity**, the cosine of the angle between the vectors ([Cosine similarity][wiki-cos]):

$$\cos(u, v) = \frac{u \cdot v}{\|u\| \, \|v\|}$$

- It "does not depend on the magnitudes of the vectors, but only on their angle" ([Cosine similarity][wiki-cos]).
- It goes from $+1$ (same direction) through $0$ (orthogonal) to $-1$ (opposite directions) ([Cosine similarity][wiki-cos]).

**A worked example**, with the two updates of the figure, $a = (2, 0.5)$ and $b = (-0.5, 2)$:

- $a \cdot b = 2 \times (-0.5) + 0.5 \times 2 = -1 + 1 = 0$, so $\cos(a, b) = 0$: the updates are orthogonal.
- With $c = (4, 1) = 2a$: $a \cdot c = 8 + 0.5 = 8.5$, and $\cos(a, c) = 8.5 / (2.06 \times 4.12) = 1$: twice as long, same direction.
- With $e = (1, 1)$: $a \cdot e = 2.5$, $\cos(a, e) = 2.5 / (2.06 \times 1.41) = 0.86$, an angle of about 31°.

## Orthogonality

Two vectors are **orthogonal** when their dot product is zero: the generalization of "perpendicular" to any number of dimensions ([Orthogonality][wiki-orth]).

Why it matters for updates: when $a$ and $b$ are orthogonal, adding $b$ doesn't change how far the model has moved along $a$. The amount of movement along $a$ is measured by the dot product with $a$'s direction, and $(a + b) \cdot a = a \cdot a + b \cdot a = a \cdot a$, since $b \cdot a = 0$.

In the example: after adding both updates, the model has moved $(1.5, 2.5)$ from the pre-trained point; its movement along $a$ is $(1.5, 2.5) \cdot a / \|a\| = (3 + 1.25) / 2.06 = 2.06$, exactly the length of $a$ alone.

This is why near-orthogonal task vectors are **expected** to interfere less when they are added: each one keeps its own movement intact along its own direction. Two cautions:

- **It concerns the weights, not the outputs.** Orthogonal updates can still change the same outputs, because a network is not a linear function of its weights. The authors who measured near-orthogonal task vectors only "speculate" that this enables addition "with minimal interference" ([ilharco2023editing](../../../../literature/ilharco2023editing.md), p. 7). Later work gives the intuition that the part of a new update parallel to earlier ones "is thus more likely to cause interference", and treats the link as a hypothesis ([anon2026quasi](../../../../literature/anon2026quasi.md), p. 4, p. 6).
- **It isn't the whole story.** Across 8 image tasks, the cosine similarity between each task vector and their sum did not track how much each task gained from the merge; the authors found "no clear correlation" ([Marczak et al., 2025][iso], Section 3.2, Figure 2b).

## In many dimensions, random directions are nearly orthogonal

Measured task vectors are close to orthogonal: for 9 image tasks with CLIP (Contrastive Language-Image Pre-training) models, cosine similarities were mostly 0.01 to 0.06, the largest 0.18, between two digit-recognition tasks ([ilharco2023editing](../../../../literature/ilharco2023editing.md), Figure 5, p. 7). Another study found most values in 0.01–0.05, higher between related tasks ([tang2025merging](../../../../literature/tang2025merging.md), p. 28).

Part of this is a property of high dimensions, which a small computation shows:

![Left: histograms of the cosine similarity of 1,000 pairs of random directions: with 3 weights spread over the whole range from −1 to 1, with 100 weights concentrated within about ±0.25, with 10,000 weights a narrow spike at 0. Right: on log-log axes, the standard deviation of the cosine similarity against the number of weights, from 3 to 1,000,000: the points follow the line 1 over the square root of the number of weights, ±0.095 at 100 weights and ±0.001 at a million](assets/random-cosines.png)

- **Left:** with 3 weights, two random directions can have any angle; with 10,000, almost every pair is within a few hundredths of orthogonal.
- **Right:** in this computation the spread of the cosine shrinks as $1/\sqrt{d}$: ±0.001 for a million weights.
- **So a small cosine alone is weak evidence:** two unrelated random updates of a large model are nearly orthogonal too. What is informative is a cosine clearly above the random spread, as for related tasks.

## Projection: the part along, and the part orthogonal

Any vector $u$ splits into two pieces relative to another vector $e$: the part **along** $e$, and the part **orthogonal** to it. The first is the projection of $u$ onto $e$; the second, $u$ minus that projection, is called the vector rejection ([Vector projection][wiki-proj]):

$$u_{\parallel} = \frac{u \cdot e}{e \cdot e} \, e, \qquad u_{\perp} = u - u_{\parallel}$$

**A worked example:** an earlier update $e = (3, 4)$ and a new one $u = (4, 2)$.

1. $u \cdot e = 12 + 8 = 20$, and $e \cdot e = 25$.
2. Part along $e$: $\frac{20}{25} e = 0.8 \times (3, 4) = (2.4, 3.2)$.
3. Part orthogonal to $e$: $(4, 2) - (2.4, 3.2) = (1.6, -1.2)$.
4. Check: $(1.6, -1.2) \cdot (3, 4) = 4.8 - 4.8 = 0$.

![Left: the new update u = (4, 2) split into its part along the earlier update e = (3, 4), which is 0.8 e = (2.4, 3.2), and the part orthogonal to e, (1.6, −1.2), with a right angle between them. Right: in three dimensions, two earlier updates along the first two axes span a horizontal plane; the new update (1, 2, 2) splits into (1, 2, 0) inside the plane and (0, 0, 2) orthogonal to it](assets/projection.png)

- **Left:** the two pieces add back to $u$, and meet at a right angle.
- **Right:** the same split against several earlier updates at once, as described next.

## Subspaces: projecting away from several earlier updates

The earlier updates $e_1, \dots, e_k$ span a **subspace**: every point reachable by combining them, a line for one update, a plane for two ([Orthogonality][wiki-orth]).

To keep only what a new update adds beyond the earlier ones, remove from it the part that lies in that subspace:

1. Turn the earlier updates into directions $q_1, \dots, q_k$ of length 1, each orthogonal to the others, that cover the same subspace.
2. Remove the part of $u$ along each: $u_{\perp} = u - \sum_j (u \cdot q_j) \, q_j$.

In the figure's three-dimensional example, the earlier updates lie along the first two axes, so $q_1 = (1, 0, 0)$ and $q_2 = (0, 1, 0)$. The new update $u = (1, 2, 2)$ loses $1 \cdot q_1$ and $2 \cdot q_2$, leaving $(0, 0, 2)$: only the movement no earlier update made.

The trade-off is built in: whatever part of the new update lay inside the earlier subspace is dropped. If the new update mostly repeats the earlier ones, little of it survives.

## Matrices: singular directions

Most weights live in matrices, one per layer. A matrix can be read as one long vector, and everything above applies: the dot product of two matrices read this way is the Frobenius inner product.

A matrix also has its own main directions, given by the **SVD** (singular value decomposition) ([Singular value decomposition][wiki-svd]):

- it lists the directions the matrix acts along, each with a **singular value** saying how strongly, from strongest to weakest;
- keeping only the $k$ strongest directions gives the closest matrix that uses only $k$ directions (the best rank-$k$ approximation).

So the top singular directions of a layer's update are "the directions this update mostly uses". Merging methods project new updates away from them, or rebalance them ([continual merging](continual-merging.md), [interference reduction](interference-reduction.md)).

## Where these tools are used

| Tool | Used for | Example |
|---|---|---|
| Norm | how far a model moved; keeping a merged model from drifting | [continual merging](continual-merging.md) rescales the sum of updates |
| Cosine similarity | how alike two task vectors are | [task arithmetic](task-arithmetic.md): near-orthogonal task vectors |
| Projection away from earlier updates | keeping only the new part of an update | OPCM (Orthogonal Projection-based Continual Merging) ([tang2025merging](../../../../literature/tang2025merging.md), pp. 5–6) |
| Singular directions | the main directions of a layer's update | Iso-C and TSV ([interference reduction](interference-reduction.md)) |

## Key points

- A model is a **point** in weight space, one axis per weight; an update, such as a **task vector**, is an **arrow** between two points.
- The **norm** is an arrow's length; the **cosine similarity** is the cosine of the angle between two arrows, from −1 to 1, whatever their lengths.
- **Orthogonal** updates (cosine 0) don't change each other's movement along their own directions, which is why they are expected, not guaranteed, to interfere less.
- In many dimensions, **random directions are nearly orthogonal** (spread about $1/\sqrt{d}$), so a small cosine is weak evidence on its own.
- **Projection** splits an update into the part along earlier updates and the part orthogonal to them; keeping only the orthogonal part keeps what is new and drops what repeats.
- For weight matrices, the **SVD** gives each layer's main directions, used to project or rebalance updates.

## Sources

- [Norm (mathematics) (Wikipedia)][wiki-norm]: the Euclidean norm. Read on 2026-12-02.
- [Cosine similarity (Wikipedia)][wiki-cos]: definition, independence from magnitudes, range from −1 to 1. Read on 2026-12-02.
- [Orthogonality (mathematics) (Wikipedia)][wiki-orth]: orthogonal vectors (inner product zero), subspaces. Read on 2026-12-02.
- [Vector projection (Wikipedia)][wiki-proj]: projection and rejection. Read on 2026-12-02.
- [Singular value decomposition (Wikipedia)][wiki-svd]: singular directions and values, the best low-rank approximation. Read on 2026-12-02.
- Marczak, D., et al. (2025), [No Task Left Behind: Isotropic Model Merging with Common and Task-Specific Subspaces][iso], arXiv:2502.04959 (v3): no clear correlation between cosine similarity and the gain from merging (Section 3.2, Figure 2b). Read on 2026-12-02.
- [ilharco2023editing](../../../../literature/ilharco2023editing.md): task vectors (p. 2), their near-orthogonality and the speculation that it limits interference (Figure 5, p. 7).
- [tang2025merging](../../../../literature/tang2025merging.md): cosine similarities of task vectors (p. 28), orthogonal projection in OPCM (pp. 5–6).
- [anon2026quasi](../../../../literature/anon2026quasi.md): the parallel part of an update as the likely source of interference, as a hypothesis (pp. 4, 6).
- The random-direction figure is a computation made for this doc (random Gaussian vectors, fixed seed), not a published result.

[wiki-norm]: https://en.wikipedia.org/wiki/Norm_(mathematics)
[wiki-cos]: https://en.wikipedia.org/wiki/Cosine_similarity
[wiki-orth]: https://en.wikipedia.org/wiki/Orthogonality_(mathematics)
[wiki-proj]: https://en.wikipedia.org/wiki/Vector_projection
[wiki-svd]: https://en.wikipedia.org/wiki/Singular_value_decomposition
[iso]: https://arxiv.org/abs/2502.04959
