# Assets of the model-merging docs

The pictures shown in the model-merging docs of this folder.

- **Plots** are drawn by [make_figures.py](make_figures.py) (how to run it: [the knowledge README](../../../../README.md#figures)). The synthetic ones are illustrative, computed from formulas or tiny models with a fixed seed; the ones with published numbers copy them from the verified [literature notes](../../../../../literature/README.md) or from the paper named in each figure.
- **Diagrams** are rendered from their Mermaid sources with `scripts/render_diagrams.sh` ([how diagrams are made](../../../../../../engineering/assets/README.md)); `rendered.sha256` records each source's hash at its last render.

| Figure | What it shows | Shown in |
|---|---|---|
| weight-space.png | Models as points and updates as arrows on a two-weight plane; cosine similarity of four pairs of arrows | [weight-space-geometry.md](../weight-space-geometry.md) |
| projection.png | An update split into its part along an earlier update and its orthogonal part (2D), and projected away from the plane of two earlier updates (3D) | [weight-space-geometry.md](../weight-space-geometry.md) |
| random-cosines.png | Cosine similarity of random directions as the number of weights grows: the spread shrinks as 1/√d (computed) | [weight-space-geometry.md](../weight-space-geometry.md) |
| landscape-2d.png | A two-weight loss surface with a wide and a narrow basin, and the loss along two straight lines (drawn from a formula) | [loss-landscape.md](../loss-landscape.md) |
| interpolation-toy.png | A small network: the loss along the line between two fine-tunings of one pre-trained network, and between two trainings from random starts (computed) | [loss-landscape.md](../loss-landscape.md) |
| curvature.png | Sharp and flat losses around a trained weight; the importance of two weights of a linear model as the mean squared gradient over four inputs (4.5 and 0.005) | [fisher-information.md](../fisher-information.md) |
| fisher-uses.png | Fisher merging against simple averaging, and a Fisher-weighted penalty against a uniform one, on quadratic losses (computed) | [fisher-information.md](../fisher-information.md) |
| task-vector-operations.png | The worked example of task arithmetic: two task vectors, their sum with λ = 1 and 0.5, a negation | [task-arithmetic.md](../task-arithmetic.md) |
| ta-published.png | Published numbers (ilharco2023editing, ortizjimenez2023task): adding task vectors on 8 image tasks, and from a pre-trained against a random start | [task-arithmetic.md](../task-arithmetic.md) |
| merging-vs-ensemble.mmd, merging-vs-ensemble.png | Three fine-tuned models combined as an ensemble or merged into one | [model-merging.md](../model-merging.md) |
| merging-methods.png | Published numbers (Marczak et al., 2025, Table 1): merging rules on 8, 14 and 20 image tasks | [model-merging.md](../model-merging.md) |
| ties-steps.png | The worked example of TIES: trim, elect sign, disjoint merge, against the plain sum and average | [interference-reduction.md](../interference-reduction.md) |
| dare.png | DARE on random small changes: the output change keeps its mean, its spread grows with the drop rate (computed) | [interference-reduction.md](../interference-reduction.md) |
| spectrum.png | Singular values of a sum of synthetic task matrices, and Iso-C's flat replacement (computed) | [interference-reduction.md](../interference-reduction.md) |
| tsv-example.png | The worked example of TSV: two directions made orthogonal by the closest orthonormal pair | [interference-reduction.md](../interference-reduction.md) |
| continual-loop.mmd, continual-loop.png | The continual merging loop: what is kept, merged and discarded at each arrival | [continual-merging.md](../continual-merging.md) |
| continual-scaling.png | Merging random task vectors one by one: drift of the plain sum, running average and √t rescaling; each task's final weight (computed) | [continual-merging.md](../continual-merging.md) |
| continual-published.png | Published numbers (lin2026unlocking, Table 1): continual merging rules on streams of 8, 14 and 20 image tasks | [continual-merging.md](../continual-merging.md) |
