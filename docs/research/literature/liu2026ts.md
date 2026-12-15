# liu2026ts — TS-Merging: Temporal Feature-Aware Dynamic Model Merging for Time Series Forecasting

- **Status:** verified (2026-12-15)
- **Reference:** Liu, Qi, Sun; preprint, 2026; arXiv 2612.12700 ([references.bib](references.bib)). The first page carries an AAAI (Association for the Advancement of Artificial Intelligence) copyright line dated 2027 (p. 1); the paper doesn't name a venue.
- **Version read:** arXiv v2 (9 Dec 2026, p. 1 margin), 9 pages: main text pp. 1–7, references pp. 8–9
- **Read:** everything in the PDF (pp. 1–9). The supplementary material the text refers to (Parts A–E: dataset and model details, implementation details, unnormalized results, per-task-count results, ablation details; pp. 6–7) is not in the PDF, so it was not read.
- **Code:** none given in the paper.

## In one paragraph

TS-Merging merges $K$ experts, each fine-tuned from one time-series foundation model on a different forecasting dataset, into one model whose task-vector coefficients change **per batch of input windows** instead of being fixed once (pp. 1–2, 4–5).

The motivation: windows of one dataset differ a lot in their local dynamics, and windows of different datasets overlap, so the best expert for a window is not determined by its dataset (Figure 2, p. 3).

A small MLP (multilayer perceptron) router reads hand-crafted temporal features of each window and outputs a softmax over the experts. It is trained, with a KL (Kullback-Leibler) loss, to match a target distribution built from each expert's error on 20% of the test windows (p. 5). The coefficients are averaged over a batch of 64 windows, the task vectors are sparsified onto disjoint positions with CABS (Conflict-Aware and Balanced Sparsification), and the model is updated incrementally from one batch to the next (pp. 5–6).

On 8 datasets and three foundation models, Chronos, Moirai and TTM (Tiny Time Mixers), TS-Merging has the lowest normalized error among the merging methods in most cells of Table 1 (p. 6), and on Moirai it beats the per-dataset fine-tuned experts (92.2, 93.1, 89.3 against 100 at prediction length 96, Table 1, p. 6). On TTM and Chronos it stays mostly above them (Table 1, p. 6).

## Problem

**Setting** (p. 4):

- a pretrained forecasting model $\theta_0$;
- $K$ experts $\{\theta_k\}_{k=1}^K$ fine-tuned from it, one per dataset, with task vectors $\tau_k = \theta_k - \theta_0$;
- the goal: one merged model that forecasts well on all target datasets, without the experts' training data. Rolling windows from each dataset's test split are available instead, "following the standard model merging setting where task-specific training data are unavailable" (p. 5).

**Why static merging falls short, according to the authors** (pp. 1–4):

- Static methods (task arithmetic, TIES-Merging, WUDI-Merging) fix the coefficients at the dataset or task level before inference, and apply them to every test window (pp. 1–2).
- Router-based expert selection, such as GraftLLM (a framework that compresses task knowledge into modules, "SkillPacks", and routes between them at inference, p. 3), "usually select[s] only one expert at a time", and so can't combine what several experts know (p. 2).
- **Evidence** (Motivation, p. 3; Figure 2):
  - **Images:** CLIP (Contrastive Language-Image Pre-training) ViT-B/32 (Vision Transformer) features of 8 image datasets from FusionBench (at most 2,000 images per dataset, at most 80 per class), projected with PCA (principal component analysis), form clear per-dataset clusters (Figure 2a). The oracle best expert per image (lowest cross-entropy) is predominantly the expert of the image's own dataset (p. 3): the assignment matrix is clearly diagonal (Figure 2b; **our reading:** 0.67 to 0.98 of the images on the diagonal).
  - **Time series:** up to 1,000 evenly spaced evaluation windows per dataset, each described by the same temporal features the router uses. Windows of one dataset spread widely in feature space, and windows of different datasets overlap (Figure 2c).
  - The oracle best-expert matrix has "a certain diagonal advantage", but experts of other datasets are the best for "a considerable proportion of windows" (Figure 2d, p. 3). **Our reading** of Figure 2d (rows: target dataset; share of windows for which each expert is best): the own expert gets 0.14 to 0.29; for Exchange (own 0.16), Metro (own 0.17), PM2.5 (own 0.18) and Gold-Silver (own 0.14), another expert gets a larger share (Gold-Silver 0.17 for Exchange; Exchange 0.29 and Energy 0.22 for Metro; Exchange 0.19 for PM2.5; PM2.5 0.18 for Gold-Silver). In the Gold-Silver row, Exchange and MHealth tie the own expert at 0.14. With 8 experts, a uniform share would be 0.125.
  - The text doesn't say which error picks the oracle expert for time series (p. 3).

**Three challenges** the method addresses (p. 4):

1. obtaining reliable learning signals for task-vector contributions from a few adaptation windows, without the training data;
2. modeling the link between a window's temporal features and the contributions, while staying lightweight;
3. updating the merged model efficiently as the coefficients change, with less memory and fewer conflicts between task vectors.

## Method

**Static merge** (Eq. 1, p. 4), with $\alpha_k$ "fixed and shared by all test windows":

$$\theta_{\mathrm{static}} = \theta_0 + \sum_{k=1}^K \alpha_k \tau_k$$

**Dynamic merge per window** $w_i$ (Eq. 2, p. 5):

$$\theta_i = \theta_0 + \sum_{k=1}^K \alpha_{i,k} \tau_k$$

**Windows and split** (p. 5):

- For each target dataset, rolling windows $w_i = (x_i, y_i)$ are built **from the test split**; $x_i$ is the context, $y_i$ the horizon.
- They are split into adaptation windows $\mathcal{W}_{\mathrm{adp}}$ and evaluation windows $\mathcal{W}_{\mathrm{eval}}$; "the default adaptation ratio is 20%".
- Adaptation windows are not used to update the experts, only to train the router.
- Figure 3 (p. 4) draws the adaptation windows as $x_1, \dots, x_m$ and the evaluation windows as $x_{m+1}, \dots, x_N$; **our reading:** a chronological split, the first 20% for adaptation. The text doesn't say so explicitly.

**Supervision for the router** (Eqs. 3–4, p. 5). Each expert $k$ predicts every adaptation window; its error is

$$e_{i,k} = \mathcal{L}\big(f_{\theta_k}(x_i), y_i\big)$$

with $\mathcal{L}$ "the window-level normalized MAE" (mean absolute error; the normalization is not defined in the main text). This gives an error matrix $E \in \mathbb{R}^{m \times K}$, $m = |\mathcal{W}_{\mathrm{adp}}|$, turned into a target distribution over experts:

$$q_{i,k} = \frac{\exp(-e_{i,k})}{\sum_{j=1}^K \exp(-e_{i,j})}$$

**Features** (p. 5): $z_i = \psi(x_i)$, computed from the context window only: window scale, mean, standard deviation, trend slope, first-order difference statistics, autocorrelation statistics, dominant period, frequency-domain statistics, moving-average gap, and the normalized last value. The exact statistics are not listed in the main text.

**Router** (Eqs. 5–6, p. 5): an MLP $R_\phi$ with "two hidden layers with hidden dimension 32" (p. 5; p. 6 calls it "a lightweight two-layer MLP with hidden dimension 32"),

$$\alpha_i = \mathrm{softmax}\big(R_\phi(\mathrm{Norm}(z_i))\big), \qquad \sum_{k=1}^K \alpha_{i,k} = 1$$

trained by minimizing

$$\mathcal{L}_{\mathrm{router}} = \frac{1}{m} \sum_{i=1}^m \mathrm{KL}\left(q_i \,\|\, \alpha_i\right)$$

- $\mathrm{Norm}$ is not defined further (p. 5).
- Cost: 7.16 KB of memory, about 0.2 ms per forward pass, training "within 7 seconds" (p. 5).
- Training: 200 epochs, learning rate $1 \times 10^{-3}$ (p. 6).
- **Our reading:** because of the softmax, the coefficients are a convex combination: they are non-negative and sum to 1, so the merge is a weighted average of the experts, never a sum of full task vectors.
- The paper doesn't say whether one router is trained across all datasets or one per dataset. The dataset-level ablation "aggregates them into a single global coefficient vector shared across all datasets" (p. 7), which suggests one router over all datasets (**our reading**).

**Batch-level merging** (Eqs. 7–8, p. 5): to avoid a new model per window, the coefficients of a merge batch $\mathcal{B} \subset \mathcal{W}_{\mathrm{eval}}$ are averaged, relying on the continuity of adjacent windows:

$$\bar\alpha_{\mathcal{B}} = \frac{1}{|\mathcal{B}|} \sum_{i \in \mathcal{B}} \alpha_i, \qquad \theta_{\mathcal{B}} = \theta_0 + \sum_{k=1}^K \bar\alpha_{\mathcal{B},k} \tau_k$$

The default batch size is 64 (p. 6).

**Sparse task vectors with CABS** (Eq. 9, p. 5; CABS is Yang et al. 2025, whose authors include two of this paper's: p. 9, matching names, **our reading**): CABS "places multiple task vectors at disjoint parameter positions within the storage budget of a single dense task vector". With a binary mask $M_k$,

$$\tilde\tau_k = M_k \odot \tau_k, \qquad \theta_{\mathcal{B}} = \theta_0 + \sum_{k=1}^K \bar\alpha_{\mathcal{B},k} \tilde\tau_k$$

The sparsity level is not given in the main text.

**Incremental update** (IU, Eq. 10, p. 5): instead of rebuilding from $\theta_0$ for every batch, which needs the base model kept in GPU (graphics processing unit) memory, one active model is updated by the change of coefficients between consecutive batches, $\Delta\alpha_t = \bar\alpha_t - \bar\alpha_{t-1}$:

$$\theta_t = \theta_{t-1} + \sum_{k=1}^K \Delta\alpha_{t,k} \tilde\tau_k$$

**Our reading:** Eq. 10 is the same model as Eq. 9, up to floating-point error, since the update is linear in the coefficients.

## Experimental setup

**Datasets** (p. 5): 8 datasets, each variable treated as an individual series:

| Dataset | Domain (as described, p. 5) |
|---|---|
| Energy_Building | building energy consumption |
| Exchange_Rate | exchange rates |
| Household_Power | household electricity usage |
| Metro_Traffic | traffic flow |
| MHealth | mobile health sensing |
| Gold_Silver_GPR | commodity and risk indicators |
| PRSA_PM25 | air quality |
| Jena_Climate | climate records |

Further dataset and model details are in Supplementary Part A, not in the PDF (p. 6).

**Models** (pp. 5–6): three time-series foundation models, Chronos (Ansari et al. 2024), Moirai (Woo et al. 2024) and TTM (Ekambaram et al. 2024). Model sizes and how the experts were fine-tuned are not in the main text.

**Settings** (p. 6):

- context length 512; prediction lengths 32, 96 and 192;
- Table 1 merges the experts of all 8 datasets (**our reading**, from "the eight-task merging setting", p. 2, and the caption of Table 1, p. 6);
- Figure 4 merges 4 and 6 tasks (p. 7); which tasks are chosen is not stated in the main text.

**Baselines** (p. 6): task arithmetic, TIES-Merging, WUDI-Merging (Cheng et al. 2025, a data-free method that uses the linear subspace of the task vectors to suppress interference, p. 2) and GraftLLM. "All baselines follow their default hyperparameters unless otherwise specified" (p. 6); the coefficients used for task arithmetic are not given in the main text.

**Metrics** (p. 6): MASE (mean absolute scaled error) and WQL (weighted quantile loss), following Chronos, for point and probabilistic forecasts, plus MAE.

**Normalization** (p. 6): following WUDI-Merging, each method's score on each dataset and metric is divided by the score of that dataset's fine-tuned expert, set to 100, and the results are averaged over the 8 datasets. Lower is better.

## Results

**Main comparison** (Table 1, p. 6). Normalized errors averaged over the 8 datasets (fine-tuned expert = 100). The **Pretrained** rows appear to be raw, unnormalized values, on a different scale from the normalized rows (**our reading**; the paper doesn't say what they are or how they are averaged). Bold and underline in the paper mark the best and second best among the merging methods.

| Method | Moirai MASE | Moirai MAE | Moirai WQL | TTM MASE | TTM MAE | TTM WQL | Chronos MASE | Chronos MAE | Chronos WQL |
|---|---|---|---|---|---|---|---|---|---|
| *Prediction length 32* | | | | | | | | | |
| Pretrained (raw) | 1.930 | 0.544 | 0.165 | 1.298 | 0.558 | 0.200 | 1.158 | 0.528 | 0.139 |
| Fine-tuned | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| Task arithmetic | 107.1 | 104.1 | 109.3 | 105.1 | 102.0 | 105.8 | 112.7 | 113.1 | 113.1 |
| TIES-Merging | 109.1 | 105.6 | 109.8 | 101.3 | 100.0 | 103.7 | 107.0 | 107.1 | 107.7 |
| WUDI-Merging | 123.3 | 118.3 | 126.6 | 116.9 | 109.1 | 115.4 | 213.5 | 195.7 | 205.1 |
| GraftLLM | 107.5 | 105.9 | 107.0 | 103.7 | 102.5 | 104.5 | 103.9 | 105.4 | 116.7 |
| TS-Merging | 100.3 | 95.2 | 95.3 | 99.1 | 99.9 | 103.1 | 103.7 | 105.0 | 107.3 |
| *Prediction length 96* | | | | | | | | | |
| Pretrained (raw) | 2.447 | 0.772 | 0.187 | 1.793 | 0.747 | 0.215 | 1.815 | 0.775 | 0.169 |
| Fine-tuned | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| Task arithmetic | 101.6 | 102.3 | 105.4 | 109.4 | 106.8 | 109.9 | 117.8 | 116.0 | 114.3 |
| TIES-Merging | 101.7 | 102.5 | 104.8 | 108.4 | 106.2 | 109.7 | 108.8 | 107.6 | 104.5 |
| WUDI-Merging | 118.2 | 116.1 | 123.5 | 106.9 | 105.2 | 107.9 | 196.9 | 184.4 | 181.5 |
| GraftLLM | 106.8 | 106.3 | 108.4 | 102.2 | 102.1 | 102.9 | 107.0 | 104.3 | 105.8 |
| TS-Merging | 92.2 | 93.1 | 89.3 | 101.3 | 101.5 | 104.4 | 104.9 | 104.4 | 103.1 |
| *Prediction length 192* | | | | | | | | | |
| Pretrained (raw) | 3.686 | 1.065 | 0.205 | 2.425 | 0.927 | 0.234 | 2.421 | 0.963 | 0.186 |
| Fine-tuned | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| Task arithmetic | 114.0 | 110.2 | 121.2 | 111.4 | 107.8 | 112.0 | 122.2 | 120.4 | 118.4 |
| TIES-Merging | 110.7 | 107.2 | 112.7 | 108.4 | 106.1 | 109.9 | 110.6 | 109.1 | 106.4 |
| WUDI-Merging | 109.8 | 107.8 | 111.7 | 127.0 | 118.9 | 124.8 | 217.9 | 209.9 | 191.6 |
| GraftLLM | 109.1 | 107.3 | 107.8 | 106.4 | 105.3 | 109.1 | 104.6 | 101.2 | 101.7 |
| TS-Merging | 100.5 | 99.1 | 98.3 | 101.8 | 101.8 | 105.3 | 103.9 | 103.7 | 102.8 |

- TS-Merging is best among the merging methods in 23 of the 27 cells; GraftLLM is best in the other 4 (TTM WQL at 96; Chronos MAE at 96; Chronos MAE and WQL at 192), where TS-Merging is second (Table 1, p. 6; **our count** from the bold and underlined entries).
- TS-Merging is below the fine-tuned experts (below 100) in 9 cells: all three Moirai metrics at 96, MAE and WQL of Moirai at 32 and 192, MASE and MAE of TTM at 32. It is above 100 in every Chronos cell (Table 1, p. 6; **our count**).
- The paper's summary: TS-Merging "consistently outperforms the compared methods and even surpasses the finetuned experts in several settings" (p. 6); against GraftLLM on Moirai at 96, it lowers MASE, MAE and WQL by 14.6, 13.2 and 19.1 points, against WUDI-Merging by 26.0, 23.0 and 34.2 (p. 2).
- Plain task arithmetic, with default hyperparameters, stays between 101.6 and 122.2 (Table 1, p. 6).

**Number of merged tasks** (Figure 4, p. 7): Moirai and TTM, prediction lengths 32 and 96, $K = 4$ and $K = 6$. The authors: "TS-Merging consistently achieves the lowest or near-lowest normalized errors across all evaluated configurations, with particularly pronounced advantages on Moirai" (p. 6). Exact values are in Supplementary Part D, not in the PDF. **Our reading** of the bars:

- Moirai: TS-Merging is lowest in every group except MASE at L32-K6, where it is about 105, above task arithmetic (about 104) and below TIES (about 106) and GraftLLM (about 108).
- TTM: TS-Merging is lowest or close to it for MASE and MAE. For WQL, GraftLLM is lower at L96-K4 (about 101 against 102) and L96-K6 (about 101.4 against 102.0), and the two tie at L32-K6 (about 103); TS-Merging is still below task arithmetic, TIES and WUDI there.
- Below 100 for TS-Merging: Moirai MAE in all four groups, Moirai MASE in three (all but L32-K6), Moirai WQL at L96; TTM MASE in three (all but L96-K4), TTM MAE at L32-K4 only; never TTM WQL.

**Routing granularity** (Table 2, p. 7), Moirai, normalized errors and inference time in seconds:

| Method | MASE (L32) | MAE (L32) | WQL (L32) | Time, s (L32) | MASE (L96) | MAE (L96) | WQL (L96) | Time, s (L96) |
|---|---|---|---|---|---|---|---|---|
| Fine-tuned | 100.0 | 100.0 | 100.0 | – | 100.0 | 100.0 | 100.0 | – |
| TS-Merging (batch-level mixed, default) | 100.3 | 95.2 | 95.3 | 305.8 | 92.2 | 93.1 | 89.3 | 139.5 |
| w/o CABS & IU | 94.8 | 94.0 | 95.2 | 623.6 | 92.7 | 93.6 | 91.8 | 413.6 |
| Instance-level mixed | 97.8 | 94.6 | 93.7 | 3006.2 | 91.8 | 93.0 | 87.4 | 2359.0 |
| Instance-level Top-1 | 101.6 | 96.7 | 94.8 | 2424.7 | 98.0 | 97.1 | 91.7 | 1969.7 |
| Dataset-level mixed | 110.0 | 98.0 | 97.9 | 267.6 | 94.8 | 95.2 | 91.8 | 110.4 |

- At 96, per-window mixing gives "only marginal accuracy gains" for 16.9 times the inference time; per-window Top-1 (one expert per window) is 14.1 times slower than the default and "performs consistently worse", which the authors read as mixing exploiting complementary knowledge better than selecting one expert (p. 7).
  - **Our reading:** Top-1 is worse than per-window mixing in all 6 metrics, but not consistently worse than the default: at prediction length 32 its WQL is 94.8, against the default's 95.3 (Table 2, p. 7).
- Dataset-level mixing (one global coefficient vector learned from the temporal features) degrades clearly, but "still clearly outperforms the baselines in Table 1" (p. 7).
- Results on TTM are in Supplementary Part E, not in the PDF (p. 7).

**Memory** (Table 3, p. 7), Moirai at prediction length 32, peak GPU memory:

| Variant | MASE | MAE | WQL | Memory (GB) |
|---|---|---|---|---|
| TS-Merging | 100.3 | 95.2 | 95.3 | 0.90 |
| w/o CABS | 94.7 | 94.0 | 95.0 | 3.21 |
| w/o IU | 100.3 | 95.2 | 95.3 | 1.24 |
| w/o CABS & IU | 94.8 | 94.0 | 95.2 | 3.55 |

- The full design cuts peak GPU memory by 72.0%, 27.4% and 74.6% against removing CABS, IU and both (p. 7).
- "Although CABS incurs a small accuracy loss", it saves memory; IU saves memory and reconstruction time "without affecting forecasting performance" (p. 7).

## Assumptions and limitations

Stated or implied by the paper:

- Forecasting only; the conclusion leaves other modalities to future work (p. 7).
- The router is trained on labeled windows (context and future values) taken from the **test split** of every target dataset, 20% by default (p. 5); the static baselines are run with "their default hyperparameters" (p. 6), so the paper doesn't show them with coefficients tuned on the same adaptation windows.
- Batch-level routing assumes adjacent windows have similar dynamics ("sequential rolling windows often exhibit local continuity", p. 5).
- All experts are fine-tuned from the same base model (p. 4).

**Our reading:**

- The comparison is with each dataset's own fine-tuned expert, not with a model trained jointly on all 8 datasets; no multitask or joint-training baseline appears in Table 1 (p. 6).
- The Pretrained rows are raw values, so the gain of the merges over the zero-shot foundation model can't be read from Table 1.
- Removing CABS improves MASE from 100.3 to 94.7 at prediction length 32 (Table 3, p. 7): the "small accuracy loss" is 5.6 points on MASE, larger than the gap between TS-Merging and the best baseline in many cells of Table 1.
- At prediction length 32, the batch-level default (100.3 MASE) is worse than both per-window mixing (97.8) and the variant without CABS and IU (94.8) (Table 2, p. 7).
- Adaptation and evaluation windows come from the same test period, possibly consecutive; with rolling windows, the last adaptation windows' horizons may overlap the first evaluation windows' contexts. The paper doesn't discuss it.
- No variance over seeds or runs is reported in the main text.
- The CABS sparsity level, the feature definitions, the error normalization in $\mathcal{L}$, and how the experts were fine-tuned are in the supplementary material, which the PDF doesn't include.

## Relevance to this thesis

**Our reading:**

- **A different kind of task.** The paper merges experts fine-tuned on **different datasets** from different domains (p. 5); the thesis merges task vectors fine-tuned on **successive data dumps of one series**, all measured from the same original model ([update methods](../method/update-methods.md)). Its findings on cross-dataset complementarity don't transfer directly; its finding on within-dataset heterogeneity (Figure 2c, p. 3) is closer to ours, since drift within one series is what makes the data dumps differ.
- **Other differences:** pretrained foundation models (Chronos, Moirai, TTM) as the base, where the thesis trains its own original model (a masked autoencoder, and TimesNet as a second architecture); forecasting only, where the thesis also does anomaly detection; the reference is each dataset's own fine-tuned expert (= 100), where the thesis's reference is joint training on all the data seen so far ([scenarios](../method/scenarios.md)).
- **Closest to the specialists-and-router method.** Our router picks one specialist per input from the known operating mode, in the scenario "conditions that come back" ([scenarios](../method/scenarios.md#conditions-that-come-back)). This paper's router is learned from window features and **mixes** the experts; its per-window Top-1 variant, the analog of picking one specialist, was worse than mixing on Moirai (Table 2, p. 7). The scenarios leave a learned router out as "a research problem of its own"; this paper is one such router, to cite if that choice is revisited.
- **Per-window coefficients versus one weight per task vector.** Our standard task arithmetic tunes one weight per task vector on held-out data, applied to every input. TS-Merging tunes them per batch of windows, from a target built from each expert's error on labeled held-out windows (Eq. 4, p. 5). In the thesis, the analog of its adaptation windows would be the held-out part of the current data dump; a per-window weighting would be an extension, not one of our methods.
- **Convex weights.** The softmax makes the coefficients sum to 1 (Eq. 5, p. 5), an average of the experts, on the scale of TIES rather than of summed task arithmetic ([yadav2023ties](yadav2023ties.md)). Any comparison of weights with ours must account for it.
- **Static task arithmetic on forecasting** stays 1.6% to 22.2% above the per-dataset experts in Table 1 (p. 6), with default coefficients and cross-domain experts: a data point on how much merging costs in forecasting, not a prediction for successive data dumps, where task vectors should conflict less.
- **Storage:** CABS stores $K$ sparse task vectors in the space of one dense vector (p. 5). This bears on the scenario "no old data kept", where a replay buffer takes as many bytes as the task vectors; CABS is not among our forms of task arithmetic.
- **The novelty claim** ("the first to systematically study model merging for time series forecasting", p. 2) is useful context for the thesis's own claim: this paper studies cross-dataset merging of foundation models, not merging over time for model updates.

## Quotes worth keeping

> "To the best of our knowledge, we are the first to systematically study model merging for time series forecasting. We find that local windows exhibit intra-dataset heterogeneity and cross-dataset feature overlap, while expert preferences vary across windows, revealing the limitations of using a single fixed merged model in this setting." (p. 2)

> "the basic input unit in time series is a locally continuous temporal window rather than an independent sample" (p. 1)

> "For each target dataset, we construct rolling forecasting windows from the test split, following the standard model merging setting where task-specific training data are unavailable." (p. 5)

> "The adaptation windows are not used to update the task experts, they are only used to construct router supervision and train the lightweight router." (p. 5)

> "Since sequential rolling windows often exhibit local continuity, TS-Merging performs dynamic merging at the batch level by default to balance dynamic adaptability and inference efficiency." (p. 5)

> "instance-level mixed routing provides only marginal accuracy gains but incurs a 16.9× inference-time overhead. Instance-level Top-1 routing is also 14.1× slower than the default and performs consistently worse, confirming that mixed routing more effectively exploits complementary expert knowledge than selecting a single expert." (p. 7)
