# karaouli2025foundation — Foundation vs. Specialized Models: Evaluating Catastrophic Forgetting in Continual Time Series Forecasting

- **Status:** verified (2026-12-15)
- **Reference:** Karaouli, Coquenet, Fromont, Mermillod, Reyboz; arXiv preprint, 2025 (v3 2026), no venue stated in the paper or on arXiv; arXiv 2510.00809 ([references.bib](references.bib))
- **Version read:** arXiv v3 (26 Jun 2026, p. 1 margin), 15 pages: main text pp. 1–13, references pp. 14–15, no appendix
- **Read:** everything (pp. 1–15); the result tables (pp. 11–12) also at a higher resolution
- **Code:** none linked in the paper. The household dataset links to a Zenodo record (p. 6, footnote 9)

## In one paragraph

The paper asks whether time-series foundation models (TSFMs) forget less than a small specialized model when they are fine-tuned on a sequence of forecasting datasets, and whether a replay method changes the answer (pp. 1–2).

It compares three pre-trained TSFMs (TimesFM 2.0, 500M parameters; Chronos-2, 120M; Chronos-small, 28M) with SAMformer, a transformer of about 100K parameters trained from scratch with SAM (Sharpness-Aware Minimization) (pp. 4, 8, 13).

Each model goes through two scenarios of four univariate datasets each, one synthetic (sums of sine waves) and one of French energy series (pp. 4–6), under four training protocols, independent, offline (all data at once), cumulative and sequential fine-tuning (pp. 7, 9), plus DER (Dark Experience Replay) (Section 4.3, p. 13; Tables 1–2, pp. 11–12).

Findings (pp. 10–13):

- sequential fine-tuning makes every model forget;
- "larger models exhibit greater inherent robustness" (abstract, p. 1), and TimesFM 2.0 has the best sequential RMSE (root mean square error) and BWT (backward transfer) in both scenarios;
- forgetting is much stronger in the synthetic scenario than in the energy one;
- DER lowers both RMSE and BWT for every model (p. 13), most visibly SAMformer's BWT on the synthetic scenario (2.04 to 0.15); the abstract claims "disproportionate gains to smaller models" (p. 1). On the energy scenario all four models end within 0.04 RMSE of each other (Table 2, p. 12).

It also proposes CST (cross-series transferability), a model-dependent ratio meant to anticipate forgetting between two datasets (p. 8).

## Problem

**The question** (pp. 1–2):

- TSFMs forecast zero-shot, but "often struggle to produce accurate forecasts on specific, unseen datasets", so they need fine-tuning, and fine-tuning may make them forget the datasets learned before (p. 2).
- In language and vision, larger pre-trained models often retain knowledge better (p. 1); the paper checks whether this holds for time series.
- The closest earlier study (their ref. [20], Liu et al., IJCNN 2025) studied only continual fine-tuning, without mitigation methods, and reached "the opposite conclusion regarding the usefulness of TSFM for forecasting in a CL setting"; the authors suppose its datasets did not shift enough (p. 3).

**The setting** (p. 4):

- a continual learning (CL) scenario is a sequence of $N$ datasets $\mathcal{S} = (\mathcal{D}_1, \dots, \mathcal{D}_N)$, trained on one after another;
- each dataset is a univariate time series with $T_i$ samples:

$$\mathcal{D}_i = \{(x_k^{(i)}, y_k^{(i)})\}_{k=1}^{T_i}, \qquad x \in \mathbb{R}^L \text{ (context window)}, \quad y \in \mathbb{R}^H \text{ (forecast horizon)}$$

  (the displayed equation on p. 4 writes $D_i$ in plain italic, and the sentence after it writes the superscripts as $x_i^{(t)}$, $y_i^{(t)}$);
- after each stage the model is evaluated on all datasets seen so far (forgetting) and on the current one (adaptability) (p. 4).
- The authors call it a "task-incremental" scenario "deliberately designed to induce catastrophic forgetting across successive tasks" (p. 2).

## Method

### Training protocols

Given $\mathcal{S} = (\mathcal{D}_1, \dots, \mathcal{D}_N)$ (Section 3.3, p. 7):

| Protocol | Trains on, at stage $t$ | Role in the paper |
|---|---|---|
| Sequential training | $\mathcal{D}_t$ only, continuing from the previous stage; no data kept from one dataset to the next | the naive continual setting |
| Cumulative training | $\{\mathcal{D}_1, \dots, \mathcal{D}_t\}$ | "an infinite memory buffer as a kind of upper bound regarding sequential training" |
| Independent training | one separate training per dataset | non-continual baseline: difficulty of each dataset, cross-dataset effects |
| Offline training | all datasets of the scenario at once, a single training | non-continual baseline: "the best we could reach" |
| DER | sequential, plus a replay buffer (below) | the forgetting-mitigation method |

- The paper doesn't say whether cumulative training at stage $t$ starts from the stage $t-1$ model or from the initial one.
- On p. 13 offline training is called "a naive lower bound", while p. 7 presents it as "the best we could reach".

### Dark Experience Replay

Described in words only, no equation (pp. 2–3):

- a fixed-size buffer of past inputs and the model's predicted outputs, filled by reservoir sampling;
- while training on a new task, a replay loss makes the model reproduce the stored predictions, alongside the usual loss on the current task's true future values;
- for forecasting, "the buffer stores past context sequences and their predicted future horizons" (p. 3).

The method is cited from Buzzega et al. (NeurIPS 2020, their ref. [9]); chosen because it is "intuitive and fast-implemented" and adapts to every base model (p. 2). Buffer size and the weight of the replay loss are not given.

### Metrics

**RMSE** over one forecast window (Eq. 1, p. 8):

$$\mathrm{RMSE}(\hat y, y) = \sqrt{\frac{1}{H}\sum_{t=1}^{H}(\hat y_t - y_t)^2}$$

$\mathrm{RMSE}^{(j \to i)}$ is the RMSE on dataset $\mathcal{D}_i$ after the model was fine-tuned on $\mathcal{D}_j$ (p. 8).

**Backward transfer** for dataset $\mathcal{D}_i$: the final performance on it minus the performance right after training on it (Eq. 2, p. 8):

$$\mathrm{BWT}^{(i)} = \mathrm{RMSE}^{(N \to i)} - \mathrm{RMSE}^{(i \to i)}$$

- The text then says "the more negative the backward transfer, the greater the forgetting" (p. 8). With RMSE (lower is better), the equation gives the opposite: a **positive** BWT is forgetting. The tables follow the equation: they mark BWT with "(↓)", lower is better (Tables 1–2, pp. 11–12), and DER's negative values are read as "the disappearance of forgetting (on average)" and positive interaction between datasets (p. 13).
- The tables report an "Average BWT" per model and protocol; its formula is not given. **Our reading:** recomputed from the tables, every printed average matches the mean of $\mathrm{BWT}^{(i)}$ over the first $N - 1 = 3$ datasets, within the error of averaging cells rounded to two decimals (24 of 24; largest gap 0.007, e.g. TimesFM 2.0, sequential, synthetic: 0.763 recomputed against 0.77 printed).

**CST, cross-series transferability** (Eq. 3, p. 8): how much training on $\mathcal{D}_i$ helps forecasting $\mathcal{D}_j$, compared with the model's initial state $\varnothing$ (random weights for SAMformer, pre-trained weights for TSFMs):

$$\mathrm{CST}^{(i \to j)} = \frac{\mathrm{RMSE}^{(i \to j)}}{\mathrm{RMSE}^{(\varnothing \to j)}}$$

- Asymmetric; below 1 means training on $\mathcal{D}_i$ helps on $\mathcal{D}_j$, above 1 means it hurts (p. 8).
- Motivation: standard similarity measures such as DTW (dynamic time warping) "fail to capture" transferability, which depends on the model's features (p. 8; evidence p. 10, below).

No forward-transfer or plasticity measure is defined; the zero-shot cells of the tables (gray) show how a model does on datasets not yet trained on (Tables 1–2, captions).

## Experimental setup

### Models

| Model | Parameters | Kind | Training | Page |
|---|---|---|---|---|
| SAMformer | about 100K | lightweight transformer with channel-wise attention, trained with SAM; from scratch (random initial state, p. 8) | Adam and SAM | pp. 4, 7, 8, 13 |
| TimesFM 2.0 | 500M | decoder-only transformer for long horizons, pre-trained on real (Google Trends, Wiki Pageviews, M4, Traffic, Electricity, Weather) and synthetic series | fine-tuned with Adam | pp. 4, 7 |
| Chronos-2 ("Chronos-base" in the tables) | 120M | encoder-only transformer with group and time attention, pre-trained on univariate and synthetic multivariate data | fine-tuned with Adam | pp. 4, 7 |
| Chronos-small | 28M | same family as Chronos-2 | fine-tuned with Adam | pp. 4, 7 |

- The TSFMs were chosen by their rank on public forecasting benchmarks and the availability of code and weights (p. 4).
- Naming varies: "two variants of Chronos [3] (Chronos-2 and Chronos-small)" (p. 2), "2 versions of Chronos-2" (p. 4), "Chronos-base" (p. 9 and tables).
- The citations are swapped too: p. 2's "Chronos [3]" cites the Chronos-2 paper, and p. 4's "Chronos-2 [2]" cites the original Chronos paper (references, p. 14).

### Scenarios and datasets

**Synthetic scenario** $\mathcal{S}_{\mathrm{syn}} = (\mathcal{D}_1, \mathcal{D}_2, \mathcal{D}_3, \mathcal{D}_4)$, sums of sine waves, 2,688 time steps each (p. 5; Fig. 1):

- $\mathcal{D}_1$, $\mathcal{D}_2$: 4 and 3 sine waves with harmonically aligned periods, so full cycles are seen;
- $\mathcal{D}_3$, $\mathcal{D}_4$: 10 sine waves with random, non-harmonic periods, so global cycles are longer than the dataset and only partly observed.

**Energy scenario** $\mathcal{S}_{\mathrm{energy}} = (\mathcal{D}_{\mathrm{res}}, \mathcal{D}_{\mathrm{photo}}, \mathcal{D}_{\mathrm{ind}}, \mathcal{D}_{\mathrm{wind}})$, all daily, from Enedis, "the principal national electricity provider in France" (pp. 5–6):

| Dataset | Content | Span |
|---|---|---|
| $\mathcal{D}_{\mathrm{res}}$ | average daily power consumption of low-voltage residential users (W), open data | 5 years, 2021–2025 |
| $\mathcal{D}_{\mathrm{photo}}$ | average daily photovoltaic production (W), open data | 5 years, 2021–2025 |
| $\mathcal{D}_{\mathrm{ind}}$ | one private household's daily consumption, not published by Enedis | 2 years |
| $\mathcal{D}_{\mathrm{wind}}$ | average daily total wind production (W), open data | 5 years, 2021–2025 |

- $\mathcal{D}_{\mathrm{ind}}$ is placed third so that at least one task cannot have been in any TSFM's pre-training data, since "contamination would artificially increase the TSFM performance" (pp. 3, 6).
- The authors argue the four differ in "sampling frequency, seasonality, volatility, and the presence of external drivers", inducing "strong distribution shifts" although the target (a scalar energy quantity) is the same (p. 6). All four are described as daily.
- The two scenarios are independent: no synthetic and real dataset is ever mixed (p. 4).

### Forecasting protocol

Section 3.2 (pp. 6–7):

- sliding windows with stride 1, context $L = 256$, horizon $H = 128$;
- **the windows** are split in time order into training, validation and test, 70% / 15% / 15%;
- **per-window normalization:** each context window is normalized by its own mean and standard deviation, and its horizon by the same statistics;
- batch size 64; learning rate by grid search over $\{10^{-3}, 10^{-4}, 10^{-5}\}$;
- **epoch budget:** for each model and task, the number of epochs is set by early stopping on the validation loss (patience 10, at most 100 epochs), then fixed and reused in every continual experiment, DER included, "to ensure fair comparisons across methods" (p. 7).

Not stated: the number of runs or seeds, any variance, whether RMSE is computed on the normalized or the original scale, the DER buffer size and loss weight, the hardware and training times.

## Results

### Cross-series transferability (SAMformer)

CST matrices, rows = trained on, columns = evaluated on (Fig. 3, p. 9):

| Train \ Eval | $\mathcal{D}_1$ | $\mathcal{D}_2$ | $\mathcal{D}_3$ | $\mathcal{D}_4$ |
|---|---|---|---|---|
| $\mathcal{D}_1$ | 0.22 | 0.79 | 0.85 | 0.87 |
| $\mathcal{D}_2$ | 0.82 | 0.18 | 0.63 | 0.67 |
| $\mathcal{D}_3$ | 0.89 | 1.52 | 0.39 | 0.62 |
| $\mathcal{D}_4$ | 0.99 | 1.61 | 1.12 | 0.36 |

| Train \ Eval | $\mathcal{D}_{\mathrm{res}}$ | $\mathcal{D}_{\mathrm{photo}}$ | $\mathcal{D}_{\mathrm{ind}}$ | $\mathcal{D}_{\mathrm{wind}}$ |
|---|---|---|---|---|
| $\mathcal{D}_{\mathrm{res}}$ | 0.5 | 0.6 | 0.75 | 0.75 |
| $\mathcal{D}_{\mathrm{photo}}$ | 0.62 | 0.51 | 0.64 | 0.64 |
| $\mathcal{D}_{\mathrm{ind}}$ | 0.69 | 0.54 | 0.63 | 0.61 |
| $\mathcal{D}_{\mathrm{wind}}$ | 0.82 | 0.62 | 0.67 | 0.6 |

- In every column the minimum is on the diagonal: a dataset's own training set transfers best to its test set (p. 9).
- Off-diagonal values are "on average" lower for the energy datasets and always below 1 (not every one: synthetic 0.62 and 0.63 are below energy 0.82), which the authors link to less forgetting there (p. 9).
- Values above 1 match the worst forgetting: $\mathrm{CST}^{(3 \to 2)} = 1.52$ goes with an RMSE increase on $\mathcal{D}_2$ "of 2.56 points" from 0.33 to 2.86, and $\mathrm{CST}^{(4 \to 3)} = 1.12$ with an increase of 1.65, from 1.01 to 2.66 (pp. 9–10). (2.86 − 0.33 = 2.53, not 2.56.)
- DTW disagrees with the observed forgetting on $\mathcal{S}_{\mathrm{energy}}$: it finds $\mathcal{D}_{\mathrm{res}}$ and $\mathcal{D}_{\mathrm{ind}}$ highly similar (distance 0.037), and $\mathcal{D}_{\mathrm{photo}}$ closer to $\mathcal{D}_{\mathrm{wind}}$ (0.322) than to $\mathcal{D}_{\mathrm{ind}}$ (0.395), an ordering the forgetting during sequential learning doesn't follow (p. 10).
- CST is shown for SAMformer only.

### Synthetic scenario

RMSE, Table 1 (p. 11). Rows of the continual protocols are the model after each stage; the per-dataset columns of a row in brackets [ ] are zero-shot (gray in the paper: not yet trained on). "Mean" is printed only for the final row.

**SAMformer (100K)** and **TimesFM 2.0 (500M):**

| Protocol, row | S: $\mathcal{D}_1$ | $\mathcal{D}_2$ | $\mathcal{D}_3$ | $\mathcal{D}_4$ | Mean | T: $\mathcal{D}_1$ | $\mathcal{D}_2$ | $\mathcal{D}_3$ | $\mathcal{D}_4$ | Mean |
|---|---|---|---|---|---|---|---|---|---|---|
| Independent | 0.45 | 0.34 | 1.00 | 1.17 | 0.74 | 0.11 | 0.02 | 1.31 | 0.82 | **0.57** |
| Offline | 0.89 | 0.86 | 1.50 | 1.95 | 1.30 | 0.13 | 0.04 | 1.57 | 1.01 | **0.70** |
| Cumulative, $\mathcal{D}_1$ | 0.45 | [1.59] | [2.11] | [2.74] | | 0.11 | [0.99] | [1.39] | [1.75] | |
| Cumulative, $+\mathcal{D}_2$ | 0.56 | 0.50 | [2.22] | [2.44] | | 0.12 | 0.05 | [1.36] | [1.67] | |
| Cumulative, $+\mathcal{D}_3$ | 0.85 | 0.70 | 1.52 | [2.08] | | 0.10 | 0.09 | 1.37 | [1.57] | |
| Cumulative, $+\mathcal{D}_4$ | 0.95 | 0.81 | 1.47 | 1.99 | 1.31 | 0.10 | 0.03 | 1.44 | 0.77 | **0.58** |
| Cumulative, average BWT | 0.25 | | | | | 0.01 | | | | |
| Sequential, after $\mathcal{D}_1$ | 0.45 | [1.59] | [2.11] | [2.74] | | 0.11 | [0.99] | [1.39] | [1.75] | |
| Sequential, after $\mathcal{D}_2$ | 1.65 | 0.33 | [1.60] | [2.08] | | 0.47 | 0.05 | [1.30] | [1.49] | |
| Sequential, after $\mathcal{D}_3$ | 1.86 | 2.86 | 1.01 | [1.88] | | 0.46 | 0.85 | 1.28 | [1.55] | |
| Sequential, after $\mathcal{D}_4$ | 2.04 | 3.22 | 2.66 | 1.20 | 2.28 | 0.68 | 1.46 | 1.59 | 0.77 | **1.13** |
| Sequential, average BWT | 2.04 | | | | | **0.77** | | | | |
| DER, after $\mathcal{D}_1$ | 0.45 | [1.59] | [2.11] | [2.74] | | 0.11 | [0.99] | [1.39] | [1.75] | |
| DER, after $\mathcal{D}_2$ | 0.43 | 0.54 | [2.49] | [2.57] | | 0.13 | 0.05 | [1.34] | [1.64] | |
| DER, after $\mathcal{D}_3$ | 0.66 | 0.60 | 1.63 | [2.28] | | 0.13 | 0.14 | 1.38 | [1.52] | |
| DER, after $\mathcal{D}_4$ | 0.67 | 0.65 | 1.75 | 2.09 | 1.29 | 0.17 | 0.18 | 1.43 | 0.81 | **0.65** |
| DER, average BWT | 0.15 | | | | | 0.08 | | | | |

**Chronos-base (120M)** and **Chronos-small (28M):**

| Protocol, row | B: $\mathcal{D}_1$ | $\mathcal{D}_2$ | $\mathcal{D}_3$ | $\mathcal{D}_4$ | Mean | S: $\mathcal{D}_1$ | $\mathcal{D}_2$ | $\mathcal{D}_3$ | $\mathcal{D}_4$ | Mean |
|---|---|---|---|---|---|---|---|---|---|---|
| Independent | 0.12 | 0.02 | 1.64 | 0.69 | 0.62 | 0.13 | 0.05 | 1.51 | 0.99 | 0.67 |
| Offline | 0.24 | 0.02 | 1.76 | 1.20 | 0.81 | 0.16 | 0.05 | 1.76 | 0.97 | 0.74 |
| Cumulative, $\mathcal{D}_1$ | 0.12 | [0.50] | [1.59] | [1.81] | | 0.13 | [1.12] | [1.61] | [2.00] | |
| Cumulative, $+\mathcal{D}_2$ | 0.19 | 0.03 | [1.75] | [1.93] | | 0.14 | 0.04 | [1.83] | [1.92] | |
| Cumulative, $+\mathcal{D}_3$ | 0.22 | 0.01 | 1.66 | [1.97] | | 0.13 | 0.05 | 1.57 | [1.87] | |
| Cumulative, $+\mathcal{D}_4$ | 0.22 | 0.02 | 1.85 | 1.45 | 0.89 | 0.14 | 0.04 | 1.58 | 0.69 | 0.61 |
| Cumulative, average BWT | 0.09 | | | | | **0.004** | | | | |
| Sequential, after $\mathcal{D}_1$ | 0.12 | [0.50] | [1.59] | [1.81] | | 0.13 | [1.12] | [1.61] | [2.00] | |
| Sequential, after $\mathcal{D}_2$ | 0.99 | 0.02 | [1.61] | [1.83] | | 0.99 | 0.04 | [1.78] | [1.81] | |
| Sequential, after $\mathcal{D}_3$ | 1.48 | 0.74 | 1.59 | [1.93] | | 1.12 | 0.87 | 1.52 | [1.92] | |
| Sequential, after $\mathcal{D}_4$ | 2.55 | 1.89 | 1.91 | 0.71 | 1.77 | 1.57 | 1.17 | 1.74 | 0.65 | 1.28 |
| Sequential, average BWT | 1.54 | | | | | 0.93 | | | | |
| DER, after $\mathcal{D}_1$ | 0.12 | [0.50] | [1.59] | [1.81] | | 0.13 | [1.12] | [1.61] | [2.00] | |
| DER, after $\mathcal{D}_2$ | 0.21 | 0.03 | [1.66] | [1.84] | | 0.16 | 0.10 | [1.91] | [1.86] | |
| DER, after $\mathcal{D}_3$ | 0.26 | 0.04 | 1.62 | [1.95] | | 0.18 | 0.08 | 1.58 | [1.82] | |
| DER, after $\mathcal{D}_4$ | 0.25 | 0.05 | 1.50 | 1.18 | 0.75 | 0.23 | 0.10 | 1.68 | 0.99 | 0.75 |
| DER, average BWT | **0.01** | | | | | 0.07 | | | | |

Bold as printed ("Best performance per setting", caption, p. 11).

### Energy scenario

RMSE, Table 2 (p. 12), same layout; columns $\mathcal{D}_{\mathrm{res}}$, $\mathcal{D}_{\mathrm{photo}}$, $\mathcal{D}_{\mathrm{ind}}$, $\mathcal{D}_{\mathrm{wind}}$.

**SAMformer (100K)** and **TimesFM 2.0 (500M):**

| Protocol, row | S: res | photo | ind | wind | Mean | T: res | photo | ind | wind | Mean |
|---|---|---|---|---|---|---|---|---|---|---|
| Independent | 1.66 | 1.09 | 1.43 | 1.23 | **1.35** | 1.82 | 1.12 | 1.69 | 1.26 | 1.47 |
| Offline | 1.87 | 1.13 | 1.47 | 1.31 | 1.44 | 1.67 | 1.17 | 1.40 | 1.30 | **1.39** |
| Cumulative, res | 1.66 | [1.29] | [1.69] | [1.53] | | 1.82 | [1.22] | [1.72] | [1.36] | |
| Cumulative, + photo | 1.73 | 1.18 | [1.58] | [1.41] | | 1.71 | 1.11 | [1.61] | [1.66] | |
| Cumulative, + ind | 1.80 | 1.14 | 1.51 | [1.36] | | 1.79 | 1.19 | 1.56 | [1.42] | |
| Cumulative, + wind | 1.90 | 1.12 | 1.46 | 1.31 | **1.45** | 1.89 | 1.22 | 1.54 | 1.32 | 1.49 |
| Cumulative, average BWT | 0.04 | | | | | 0.05 | | | | |
| Sequential, after res | 1.66 | [1.29] | [1.69] | [1.53] | | 1.82 | [1.22] | [1.72] | [1.36] | |
| Sequential, after photo | 2.01 | 1.10 | [1.45] | [1.32] | | 1.84 | 1.11 | [1.51] | [1.71] | |
| Sequential, after ind | 2.25 | 1.15 | 1.43 | [1.25] | | 2.07 | 1.34 | 1.66 | [1.42] | |
| Sequential, after wind | 2.69 | 1.33 | 1.52 | 1.23 | 1.69 | 2.47 | 1.33 | 1.55 | 1.25 | **1.65** |
| Sequential, average BWT | 0.45 | | | | | **0.25** | | | | |
| DER, after res | 1.66 | [1.29] | [1.69] | [1.53] | | 1.82 | [1.22] | [1.72] | [1.36] | |
| DER, after photo | 1.70 | 1.22 | [1.60] | [1.45] | | 1.67 | 1.13 | [1.60] | [1.63] | |
| DER, after ind | 1.74 | 1.19 | 1.56 | [1.41] | | 1.98 | 1.25 | 1.55 | [1.52] | |
| DER, after wind | 1.75 | 1.19 | 1.54 | 1.38 | 1.47 | 1.65 | 1.30 | 1.47 | 1.31 | **1.43** |
| DER, average BWT | 0.02 | | | | | −0.03 | | | | |

**Chronos-base (120M)** and **Chronos-small (28M):**

| Protocol, row | B: res | photo | ind | wind | Mean | S: res | photo | ind | wind | Mean |
|---|---|---|---|---|---|---|---|---|---|---|
| Independent | 1.83 | 1.05 | 1.44 | 1.35 | 1.42 | 1.87 | 1.10 | 1.44 | 1.35 | 1.44 |
| Offline | 1.76 | 1.19 | 1.92 | 1.38 | 1.56 | 1.84 | 1.24 | 1.69 | 1.39 | 1.54 |
| Cumulative, res | 1.83 | [1.46] | [1.65] | [1.35] | | 1.87 | [1.52] | [1.93] | [1.34] | |
| Cumulative, + photo | 1.80 | 1.12 | [1.51] | [1.30] | | 1.72 | 1.17 | [1.50] | [1.42] | |
| Cumulative, + ind | 1.84 | 1.16 | 1.58 | [1.57] | | 1.96 | 1.14 | 1.61 | [1.49] | |
| Cumulative, + wind | 1.77 | 1.21 | 1.56 | 1.40 | 1.48 | 1.72 | 1.19 | 1.76 | 1.35 | 1.50 |
| Cumulative, average BWT | **0.00** | | | | | **0.00** | | | | |
| Sequential, after res | 1.83 | [1.46] | [1.65] | [1.32] | | 1.87 | [1.52] | [1.93] | [1.34] | |
| Sequential, after photo | 1.67 | 1.08 | [1.48] | [1.28] | | 1.93 | 1.11 | [1.61] | [1.64] | |
| Sequential, after ind | 2.09 | 1.17 | 1.46 | [1.35] | | 2.12 | 1.16 | 1.46 | [1.34] | |
| Sequential, after wind | 2.48 | 1.27 | 1.60 | 1.27 | 1.66 | 2.82 | 1.38 | 1.82 | 1.34 | 1.83 |
| Sequential, average BWT | 0.33 | | | | | 0.52 | | | | |
| DER, after res | 1.83 | [1.46] | [1.65] | [1.32] | | 1.87 | [1.52] | [1.93] | [1.34] | |
| DER, after photo | 1.96 | 1.32 | [1.58] | [1.27] | | 1.71 | 1.28 | [1.56] | [1.32] | |
| DER, after ind | 2.05 | 1.15 | 1.50 | [1.26] | | 1.82 | 1.16 | 1.50 | [1.30] | |
| DER, after wind | 1.86 | 1.15 | 1.50 | 1.26 | 1.44 | 1.79 | 1.22 | 1.53 | 1.23 | 1.44 |
| DER, average BWT | **−0.05** | | | | | −0.04 | | | | |

### What the authors conclude from the tables

- **Dataset difficulty** under independent training: the order $\mathcal{D}_{\mathrm{photo}}, \mathcal{D}_{\mathrm{wind}}, \mathcal{D}_{\mathrm{ind}}, \mathcal{D}_{\mathrm{res}}$ (increasing RMSE) is the same for all models; on the synthetic scenario the hardest of $\mathcal{D}_3$ and $\mathcal{D}_4$ is $\mathcal{D}_3$ for the TSFMs and $\mathcal{D}_4$ for SAMformer, which the authors attribute to pre-training data or model size (p. 10).
- **Sequential training forgets for every model** (p. 10). SAMformer on $\mathcal{S}_{\mathrm{syn}}$: $\mathcal{D}_1$ from 0.45 to 2.04, $\mathcal{D}_2$ from 0.33 to 3.22, $\mathcal{D}_3$ from 1.01 "up to 2.33" (the table prints 2.66).
- **Who forgets most:** SAMformer on $\mathcal{S}_{\mathrm{syn}}$ (BWT 2.04), Chronos-small on $\mathcal{S}_{\mathrm{energy}}$ (0.52); TimesFM 2.0 has the best sequential mean RMSE and BWT in both: 1.13 and 0.77 (synthetic), 1.65 and 0.25 (energy) (p. 10).
- SAMformer is "not a good option for this naive continual learning setting": worst on $\mathcal{S}_{\mathrm{syn}}$, second worst on $\mathcal{S}_{\mathrm{energy}}$ (p. 10).
- **Forgetting is worse on the synthetic scenario,** which the authors explain by the energy datasets sharing a domain and "partially compatible temporal structures", while the synthetic tasks were "intentionally designed with strongly different spectral compositions" (p. 10).
- **Cumulative beats sequential** in mean RMSE and BWT for every model in both scenarios: "the limitation is not about the model capabilities but the training strategy" (p. 11).
- **Cumulative can beat offline:** TimesFM 2.0 on $\mathcal{S}_{\mathrm{syn}}$, 0.58 against 0.70, read as a curriculum effect (p. 13).
- **DER lowers the mean RMSE in every case,** e.g. Chronos-small on $\mathcal{S}_{\mathrm{energy}}$ from 1.83 to 1.44, and SAMformer on $\mathcal{S}_{\mathrm{syn}}$ "from 2.28 to 1.19" (the table prints 1.29) (p. 13).
- **DER lowers the BWT too:** most for SAMformer on $\mathcal{S}_{\mathrm{syn}}$ (2.04 to 0.15), least for TimesFM 2.0 on $\mathcal{S}_{\mathrm{energy}}$ (0.25 to −0.03) (p. 13).
- **DER can beat joint training:** Chronos-base on $\mathcal{S}_{\mathrm{energy}}$ reaches 1.44 with DER, below cumulative (1.48) and offline (1.56) (p. 13).
- **Conclusion:** TSFMs are "better suited for the complex synthetic scenario", but SAMformer "trained from scratch can be competitive with TSFMs on a real-world scenario with DER strategy" (p. 13).

## Assumptions and limitations

Stated or implied by the paper:

- One replay method only (DER); regularization methods such as EWC (elastic weight consolidation) and LwF (Learning without Forgetting) are discussed only through related work, which found them "often insufficient" in time series (p. 3).
- The scenarios are designed to induce forgetting (p. 2); the authors' explanation of the earlier opposite finding is that its datasets didn't shift enough (p. 3).
- Contamination of TSFM pre-training data is controlled only for $\mathcal{D}_{\mathrm{ind}}$ (p. 6).

**Our reading:**

- **One run per cell:** no seeds, no variance, no significance tests. Many differences between models are 0.01–0.05 RMSE (e.g. the four DER means on $\mathcal{S}_{\mathrm{energy}}$: 1.47, 1.43, 1.44, 1.44), which a single run can't separate.
- **The abstract's claim** that DER lets smaller models "match TSFM performance by the end of the continual learning sequence" holds on $\mathcal{S}_{\mathrm{energy}}$ (SAMformer 1.47 against 1.43–1.44) but not on $\mathcal{S}_{\mathrm{syn}}$ (1.29 against 0.65–0.75) (Tables 1–2); the conclusion restricts it to the real-world scenario (p. 13).
- **Windows split after windowing:** with stride 1 and $L + H = 384$, the last training windows and the first validation windows share most of their points. On $\mathcal{D}_{\mathrm{ind}}$ (two years of daily data, about 730 rows) there are about 347 windows, so about 52 test windows, all within a few months. Not discussed in the paper.
- **A 128-day horizon on daily data:** four months ahead, for $\mathcal{D}_{\mathrm{ind}}$ from about 8 months of context.
- **Scale of RMSE unclear:** with per-window normalization of both context and horizon, RMSE is probably in normalized units; not stated.
- **Models start from different places:** SAMformer from random weights, TSFMs from pre-trained ones; "Independent" and CST are thus measured from different initial states.
- **DER details missing:** buffer size, replay-loss weight and buffer composition are not given, so the DER results can't be reproduced from the paper.
- **Inconsistencies in the paper:**
  - the BWT sign: equation and tables (positive is forgetting) against the sentence on p. 8 (negative is forgetting);
  - $\mathcal{D}_3$ after $\mathcal{D}_4$ for SAMformer, 2.33 in the text (p. 10) against 2.66 in Table 1;
  - SAMformer's DER mean on $\mathcal{S}_{\mathrm{syn}}$, 1.19 in the text (p. 13) against 1.29 in Table 1;
  - the RMSE increase of "2.56 points" from 0.33 to 2.86 (p. 9), which is 2.53;
  - Chronos-base on $\mathcal{S}_{\mathrm{energy}}$: after the first stage, the cumulative row gives 1.35 on $\mathcal{D}_{\mathrm{wind}}$ and the sequential and DER rows 1.32, although after one dataset the three protocols have trained the same thing (Table 2); in the other seven model–scenario blocks the three first rows agree;
  - p. 9 calls 2.04 and 0.45 "the average BWT of the sequential training section" for the two scenarios; they are SAMformer's values, not an average over models;
  - the Chronos model names (p. 2, p. 4, tables).
- **$\mathcal{D}_{\mathrm{ind}}$ is called private** ("Enedis does not disclose publicly", p. 6), but footnote 9 links it to a Zenodo record (p. 6).
- **Size and robustness are not monotone in the tables:** Chronos-base (120M) forgets more than Chronos-small (28M) on $\mathcal{S}_{\mathrm{syn}}$ (sequential BWT 1.54 against 0.93), less on $\mathcal{S}_{\mathrm{energy}}$ (0.33 against 0.52) (Tables 1–2).
- Only forecasting, only univariate series, four tasks per scenario.

## Relevance to this thesis

**Our reading:**

- **A different kind of task.** Their tasks are four different series, chosen to differ ("strong distribution shifts", p. 6), one after another; ours are successive data dumps of the same series, cut in time order ([segmented split](../method/protocol/segmented-split.md)). Their forgetting is thus a stress case; between our data dumps the shift is usually milder, closer to their energy scenario, where forgetting was small (sequential BWT 0.25–0.52) and DER even reached negative BWT.
- **How the data are split.** They window first and then split the windows 70/15/15 inside each dataset (p. 7); we split first and then cut windows, so no training window reaches into a held-out part, with a validation tail and a test tail per segment (layout C) and a final test block ([segmented split](../method/protocol/segmented-split.md#two-rules)). Their test sets are per task, like our test tails; they have no common test block on what comes next.
- **The same matrix, the opposite sign.** Their $\mathrm{RMSE}^{(j \to i)}$ table is a [transfer matrix](../knowledge/learning/continual-learning/transfer-matrix.md) in an error metric, and their BWT is its last-row-minus-diagonal mean over $N - 1$ tasks, but with RMSE positive BWT is forgetting, the reverse of the accuracy convention. Their own text gets the sign wrong (p. 8). A reported BWT on an error metric must state its sign and its divisor. Their zero-shot cells hold what forward transfer would need, but they don't compute it.
- **Protocols map onto our methods:**
  - sequential training = our [sequential fine-tuning](../knowledge/learning/continual-learning/sequential-fine-tuning.md);
  - cumulative training = our [joint training](../knowledge/learning/joint-training.md), retrained on all data seen so far at every update;
  - offline training = joint training once, on everything, at the end;
  - DER = a stronger relative of our [experience replay](../knowledge/learning/continual-learning/replay.md), which also stores and distills the model's past outputs;
  - independent training, for the TSFMs, fine-tunes the same pre-trained model on each task separately: exactly the per-task models whose differences from the pre-trained weights would be task vectors. The paper doesn't merge them; task arithmetic, windowed fine-tuning, EWC and specialists with a router are absent.
- **Joint training is not always the best reference.** Offline training had a higher mean RMSE than independent training in 7 of the 8 model–scenario pairs (all but TimesFM 2.0 on energy), and than cumulative training in 4 of 8; DER beat both cumulative and offline for Chronos-base on energy (Tables 1–2, p. 13). Our protocol treats joint training as a method to compare, not as an upper bound, and this supports doing so, though with single runs only.
- **Fixed epoch budgets** per model and task, chosen once by early stopping and reused by every method (p. 7), is one way to keep compute equal across methods; our protocol chooses settings on each segment's validation tail instead.
- **Per-window normalization** is what they use, as our main runs do ([RD-0006](../decisions/RD-0006-per-window-normalization.md)); they don't study turning it off.
- **CST** is a cheap, model-aware check of how much one segment's training helps another, from models we train anyway (the per-task fine-tuned models of task arithmetic). It could flag the data dumps likely to interfere before merging. Their evidence that DTW does not predict forgetting while CST does is anecdotal (two cells, pp. 9–10).
- **Scale and foundation models** are outside our scope (small models trained by us), but the result that a 100K-parameter model with replay reaches TSFM-level error on real data supports the choice of small models as long as an update method controls forgetting.

## Quotes worth keeping

> "we (i) propose a task-incremental continual learning (CL) scenario for energy forecasting that is deliberately designed to induce catastrophic forgetting across successive tasks" (p. 2)

> "Cumulative training corresponds to a continual setting in which, at stage $t$, the model has access to whole datasets it has seen so far. It simulates an infinite memory buffer as a kind of upper bound regarding sequential training." (p. 7)

> "The selected epoch budgets were then fixed and reused in all continual learning experiments, including DER, following recommendations from the continual learning literature [9], to ensure fair comparisons across methods." (p. 7)

> "In this way, the more negative the backward transfer, the greater the forgetting." (p. 8; contradicted by Eq. 2 and the tables, see above)

> "This discrepancy suggests that catastrophic forgetting depends not only on similarities in the observation space but also on the internal representations learned by the forecasting model." (p. 10)

> "the limitation is not about the model capabilities but the training strategy." (p. 11)

> "we demonstrate that a very small model (Samformer) trained from scratch can be competitive with TSFMs on a real-world scenario with DER strategy." (p. 13)
