# Literature

One distillation note per paper.

**The notes are the source of truth for what a paper says:** the PDFs stay local and uncommitted, so a note must hold everything this project needs from its paper, checked against it ([RD-0001](../decisions/RD-0001-literature.md)).

## Rules

- **One file per paper:** `<bibkey>.md`, with the paper's entry in [references.bib](references.bib) and its PDF in the git-ignored `papers/<bibkey>.pdf` here, beside the notes.
  - Each entry's `title` names the paper, so a PDF is identified by its file name alone.
- **Everything is traceable:** every equation, number and claim carries the page it comes from (`p. 4`, `Table 2, p. 7`).
  - What isn't in the paper isn't in the note.
  - Our own comments are marked as such (**Our reading:**).
- **Pages are the PDF's own pages,** counted from 1 (the `pNN.png` of `render_pages.sh`), which may differ from the number printed on the page.
- **Equations in LaTeX, numbers exactly as printed:** results we may compare against are copied as tables, with their units and settings.
  - Use only macros GitHub's math renderer allows: `\mathrm{dist}`, not `\operatorname{dist}`, which GitHub shows as an error box.
- **Read from the page images,** not from extracted text, so equations and tables come through correctly: `scripts/render_pages.sh <bibkey>` writes one PNG per page to `outputs/pages/<bibkey>/`.
  - The default resolution (scale 2.2) keeps subscripts and small table cells legible.
  - For a page that is still hard to read, render again with `--scale 3` into another folder.
- **Verified before done:** after the note is written, an independent agent reads the paper and the note and lists every claim it can't find in the paper, or finds stated differently.
  - The note is fixed, and only then marked `verified`, with the date.
- **A paper's own code link** (from the paper itself) belongs in its note's header: it's part of the bibliographic record, not a link to another project of ours.
- **Public code can be a reference too** (e.g. a benchmark library): a `@software` entry pinned to a commit, and a note that lists what to check in the code, with where each question came from.
  - Items are checked, with `file:line`, when an experiment needs them.
- **Statuses:** `draft` → `verified`; a code reference has the status `reference`. A note is updated when we read further (e.g. an appendix), and checked again.
- **A newer version of a paper** (e.g. arXiv v3 after we read v2) is noted in its entry; the note says which version it describes.

## Template

```markdown
# <bibkey> — <title>

- **Status:** draft | verified (YYYY-MM-DD)
- **Reference:** authors, venue, year; arXiv id or DOI ([references.bib](references.bib))
- **Version read:** e.g. arXiv v3 (31 pages: main text pp. 1–10, appendix pp. 11–31)
- **Read:** which parts (e.g. main text and appendices A–C)

## In one paragraph

What the paper does, why, and what it finds.

## Problem

The question it addresses, and the setting.

## Method

Definitions and equations (LaTeX), with pages. Enough to reimplement what we need.

## Experimental setup

Models, datasets, training and evaluation details, hyperparameters.

## Results

The numbers that matter for this project, as tables, with pages.

## Assumptions and limitations

What the paper assumes, what it doesn't show, and what it says itself about its limits.

## Relevance to this thesis

**Our reading:** what we reuse, what we test, which open questions it informs.

## Quotes worth keeping

> Exact quotes, each with its page.
```

## Index

| Paper | Topic | Status |
|---|---|---|
| [ilharco2023editing](ilharco2023editing.md) | model merging: task arithmetic, the founding paper | verified |
| [ortizjimenez2023task](ortizjimenez2023task.md) | model merging: weight disentanglement, fine-tuning in the tangent space | verified |
| [yadav2023ties](yadav2023ties.md) | model merging: TIES (TrIm, Elect Sign & merge), trimming and sign election against interference | verified |
| [gargiulo2025task](gargiulo2025task.md) | model merging: TSV (Task Singular Vectors), per-layer SVD (singular value decomposition) of task matrices, low-rank compression (TSV-C) and orthogonalized merging (TSV-M) | verified |
| [porrello2026dataless](porrello2026dataless.md) | model merging: curvature (KFAC, Kronecker-factored approximate curvature) regularization against interference, without other tasks' data | verified |
| [tang2025merging](tang2025merging.md) | continual model merging: orthogonal projection (OPCM, Orthogonal Projection-based Continual Merging) | verified |
| [lin2026unlocking](lin2026unlocking.md) | continual model merging: an ODE (ordinary differential equation) view (ODE-M) | verified |
| [wang2026revitalizing](wang2026revitalizing.md) | continual model merging without storing past models (TRM, Trajectory Regularized Merging) | verified |
| [yu2024language](yu2024language.md) | model merging: DARE (Drop And REscale), random dropping and rescaling of task vectors before merging, and when it fails (large deltas) | verified |
| [liu2026ts](liu2026ts.md) | model merging for time-series forecasting: TS-Merging, a router that sets task-vector coefficients per batch of windows, across experts fine-tuned on different datasets | verified |
| [dziadzio2025how](dziadzio2025how.md) | continual model merging: merging over time, the TIME (Temporal Integration of Model Expertise) framework of initialization, deployment and merging technique | verified |
| [madaan2026temporal](madaan2026temporal.md) | temporal generalization: interpolating or extrapolating past checkpoints against the most recent model, judged on future data | verified |
| [anon2026quasi](anon2026quasi.md) | continual model merging: quasi-orthogonal projection (QOMM, Quasi-Orthogonal Model Merging); under review | verified |
| [li2025became](li2025became.md) | continual learning: BECAME (Bayesian continual learning with adaptive model merging) | verified |
| [lopezpaz2017gradient](lopezpaz2017gradient.md) | continual learning: GEM (Gradient Episodic Memory), the transfer matrix and the ACC, BWT and FWT measures (average accuracy, backward and forward transfer) | verified |
| [hess2026forgetting](hess2026forgetting.md) | continual learning: the gap to joint training split into forgetting, co-observation and plasticity | verified |
| [karaouli2025foundation](karaouli2025foundation.md) | continual forecasting: forgetting in time-series foundation models against a small specialized model, with replay (DER, Dark Experience Replay), cumulative and offline baselines | verified |
| [kirkpatrick2017overcoming](kirkpatrick2017overcoming.md) | continual learning: EWC (elastic weight consolidation), a quadratic penalty toward the old weights weighted by the diagonal Fisher information | verified |
| [pang2021deep](pang2021deep.md) | anomaly detection: survey of deep methods (taxonomy, challenges, datasets) | verified |
| [he2022masked](he2022masked.md) | self-supervised pre-training: masked autoencoders | verified |
| [wang2026deep](wang2026deep.md) | time series: survey of deep models, and the TSLib (Time-Series-Library) benchmark | verified |
| [wu2023timesnet](wu2023timesnet.md) | time series: TimesNet, one backbone for five tasks including anomaly detection | verified |
| [cao2023anomaly](cao2023anomaly.md) | anomaly detection under distribution shift | verified |
| [kim2022towards](kim2022towards.md) | time-series anomaly detection: how point adjustment inflates F1, and a random-score baseline | verified |
| [paparrizos2022volume](paparrizos2022volume.md) | time-series anomaly detection: range-AUC and VUS (volume under the surface) | verified |
| [mathur2016swat](mathur2016swat.md) | dataset: the SWaT (Secure Water Treatment) testbed (no released-dataset details) | verified |
| [su2019robust](su2019robust.md) | dataset and anomaly detection: introduces SMD (Server Machine Dataset); OmniAnomaly, a stochastic recurrent VAE (variational autoencoder) with POT (Peaks-Over-Threshold) thresholding | verified |
| [anon2026when](anon2026when.md) | anomaly detection: limits of foundation models, one-line baselines, VUS-PR (volume under the surface, precision-recall version), flawed labels; under review | verified |
| [anon2026tackling](anon2026tackling.md) | distribution shift in forecasting: temporal shift vs concept drift; under review | verified |
| [lu2018learning](lu2018learning.md) | concept drift: definition, sources, types, detection and adaptation (review) | verified |
| [zhou2021informer](zhou2021informer.md) | dataset and forecasting: introduces ETT (Electricity Transformer Temperature); Informer, efficient attention for long horizons | verified |
| [wu2021autoformer](wu2021autoformer.md) | dataset and forecasting: the long-horizon benchmark (ETT, Electricity, Traffic, Weather, Exchange, ILI (influenza-like illness)) and its Weather data; Autoformer | verified |
| [lai2018modeling](lai2018modeling.md) | dataset and forecasting: releases Traffic, Exchange-Rate, Solar-Energy and Electricity; LSTNet (Long- and Short-term Time-series network) | verified |
| [thuml2026time](thuml2026time.md) | code: the Time-Series-Library (TSLib), benchmark code of wang2026deep; a checklist of protocol details to check | reference |

The entries of [references.bib](references.bib) without a note are distilled only when a knowledge doc or the method needs them.
