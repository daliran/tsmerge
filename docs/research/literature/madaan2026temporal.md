# madaan2026temporal — Temporal Generalization: A Reality Check

- **Status:** verified (2026-12-15)
- **Reference:** Madaan, Chopra, Cho; ICLR 2026 (poster); arXiv 2509.23487 ([references.bib](references.bib))
- **Version read:** arXiv v1 (27 Sep 2025, p. 1 margin; the only version on arXiv on 2026-12-15), 30 pages: main text pp. 1–10, references pp. 10–14, appendix pp. 15–30
- **Read:** main text in full (pp. 1–10); appendix A–F in full (pp. 15–22) and the figures of pp. 23–26. Only the captions of pp. 27–30 (more projections of the same trajectories). Not read: the reference list (pp. 10–14; only pp. 10–11 opened)
- **Code:** <https://github.com/divyam3897/TG> (p. 3)

## In one paragraph

Models trained on past data degrade on data collected later (p. 1). The paper asks whether a model that generalizes to the future can be built from past model checkpoints alone, with no access to future data (pp. 1–2).

It compares two families of methods (p. 2):

- **parameter interpolation,** a convex combination of past checkpoints: averaging, the most recent model, and **downscaling** the most recent model toward zero;
- **parameter extrapolation,** a first-order Taylor step beyond the latest checkpoint, along the difference of the last two (p. 2; p. 5).

On language modeling and news summarization (NewsRoom, T5 models) and on four WILDS-Time classification datasets (Yearbook, HuffPost, arXiv, FMoW, Functional Map of the World), "none of the evaluated methods consistently outperforms the simple baseline of using the latest available model parameters in all scenarios" (p. 1).

- **Averaging past checkpoints is worse than the recent model** in every main-text comparison: e.g. language-modeling perplexity 34.04 against 32.51 (Figure 2, p. 7), and accuracy on arXiv 41.10 against 47.34 (Table 3, p. 20).
- **Taylor extrapolation underperforms,** consistently below the recent model (p. 8), and is often the worst method.
- **Downscaling** is "the only one that consistently avoided performance degradation across datasets" (p. 3): it improves perplexity slightly, and on WILDS-Time it matches the recent model to within 0.1 points (Table 3, p. 20). **Our reading:** it is not strictly without degradation: on T5-large worst-case ROUGE-L, Downscaling scores 60.13 against Recent's 60.27 (Figure 11, p. 21).

The conclusion: the key is "not to design new algorithms, but to identify the reasonable assumptions about how the data generating process evolves over time" (p. 10).

## Problem

**Setting** (pp. 2–3):

- a sequence of $T$ datasets $\{\mathcal{D}_t\}_{t=1}^T$, where $\mathcal{D}_t = \{(x_i^t, y_i^t)\}_{i=1}^{N_t}$ holds the $N_t$ data points collected at time $t$ (p. 3);
- at time $t$, the model parameters $\theta_t$ are obtained by training on the current segment $\mathcal{D}_t$; the sequence of past checkpoints $\{\theta_1, \dots, \theta_t\}$ is available (p. 3);
- **the goal:** from these checkpoints, estimate parameters $\widetilde\theta_{t+\delta}$ that perform well on unseen future data $\mathcal{D}_{t+\delta}$, with $\delta > 0$ (p. 3);
- **the streaming setting:** "Retraining on all historical data is computationally infeasible", and $\widetilde\theta_{t+\delta}$ is estimated "without any access to future or past data" (p. 3).

**Temporal generalization** (or temporal domain generalization) is "the ability of ML models to maintain performance over time", a special case of domain generalization (DG) where each timestamp is an ordered domain (p. 3).

**Why not learn the trajectory with a sequence model** (an RNN, recurrent neural network, over checkpoints, or an autoencoder over parameters) (p. 3; Appendix B, p. 17):

- the cost grows linearly with the number of parameters, intractable e.g. for a language model's output layer;
- it needs fine-grained temporal data, while public datasets are coarse ("yearly snapshots with ten samples for ten-year data");
- such methods were shown only on small models, "such as a 10-layer LSTM on toy datasets" (LSTM, long short-term memory).

**Difference from online learning** (Appendix B, p. 17): online learning adapts in a predict-observe-update loop and minimizes cumulative regret; here, the parameters at time $t$ are evaluated on future data "without any adaptation during this future deployment".

**Difference from classic continual learning** (Appendix C, p. 18): the focus is forward transfer to future, unseen time horizons, not forgetting of past tasks.

## Method

### Training the checkpoints: sequential fine-tuning

Models trained independently at different times may land in different basins of the loss surface, and interpolation or extrapolation between them may cross regions of high loss (Section 4.1, p. 6). To keep consecutive checkpoints close, every checkpoint is fine-tuned from the previous one (p. 6):

$$\theta_t = \arg\min_{\theta_t} \sum_{(x_i^t, y_i^t) \in \mathcal{D}_t} \mathrm{CE}\big(f(x_i^t; \theta_t), y_i^t\big) \quad \text{with } \theta_t \text{ initialized from } \theta_{t-1} \tag{5}$$

where CE is the cross-entropy loss. The paper calls this continual learning (CL) (p. 6).

### Parameter interpolation

**Model merging** (Section 3.1, p. 4): the future parameters are a convex combination of past checkpoints,

$$\widetilde\theta_{t+\delta} = \sum_{i=0}^{t} \alpha_i \theta_i, \qquad \alpha_i \geq 0, \quad \sum_{i=0}^{t} \alpha_i = 1 \tag{1}$$

- $\theta_i$ for $i \geq 1$ is the model trained on $\mathcal{D}_i$; $\theta_0 = \mathbf{0}$, the zero vector, "for notational convenience" (p. 4).
- The weights $\alpha_i$ "may be uniform (leading to simple averaging) or exponentially decaying (EMA)" (EMA, exponential moving average), to favor recent checkpoints (p. 4).
- Typically $\alpha_0 = 0$, which limits the merge to the convex hull of $\{\theta_1, \dots, \theta_t\}$ (p. 4).
- Only the uniform average (**Average**) appears in the results (Figures 2, 3, 6, 11, 12; Table 3); **our reading:** the paper doesn't say whether it averages all past checkpoints or a window of them, and no EMA result is reported.

**The recent model** (p. 4): deploy $\theta_t$, i.e. $\alpha_t = 1$ and $\alpha_i = 0$ for $i < t$ in Equation (1). Prior studies show that relying on recency can fail over time, some models "collapsing to nearly random performance beyond their training cutoff", but "$\theta_t$, despite its simplicity, is often surprisingly competitive" (p. 4).

**Parameter downscaling** (p. 5): shrink the recent model toward the origin $\theta_0 = \mathbf{0}$ with one scalar,

$$\widetilde\theta_{t+\delta} = \alpha\, \theta_t \quad \text{with} \quad \alpha \in [0, 1] \tag{2}$$

- a special case of Equation (1): weight $\alpha$ on $\theta_t$, $1 - \alpha$ on $\theta_0$, 0 on the others (p. 5);
- it reduces the norm $\|\theta_t\|$ (if $\alpha < 1$) and keeps its direction (if $\alpha > 0$) (p. 5);
- **motivation:** parameter norms grow during training, and larger norms correlate with sharper minima and worse generalization; a larger norm "reflects the model's strong reliance on the current data" (p. 5).

### Parameter extrapolation

**Taylor expansion of the prediction** (Section 3.2, p. 5): treating the parameters as a differentiable function of time $\theta(t')$, with $\theta_{t+\delta} \approx \theta_t + \delta \cdot \theta'_t$ and $\theta'_t = d\theta(t')/dt'|_{t'=t}$,

$$f(x_{t+\delta}, \widetilde\theta_{t+\delta}) \approx f(x_{t+\delta}, \theta_t) + \delta \cdot \big(\nabla_\theta f(x_{t+\delta}, \theta_t) \cdot \theta'_t\big) + \text{higher-order terms} \tag{3}$$

This needs a gradient for every future input, "computationally prohibitive", so the parameters are extrapolated instead (p. 5).

**Taylor extrapolation of the parameters** (p. 5), with the derivative approximated by a finite difference of the last two checkpoints:

$$\widetilde\theta_{t+\delta} \approx \theta_t + \alpha \cdot \theta'_t + \text{higher-order terms} \approx \theta_t + \alpha \frac{\theta_t - \theta_{t-\Delta t}}{\Delta t} \tag{4}$$

- $\Delta t > 0$ is the time between the two checkpoints; $\alpha$ is a step size, distinct from the horizon $\delta$ (p. 5).
- $\alpha = \Delta t$ is a linear extrapolation by one past interval; $0 < \alpha < \Delta t$ is a more conservative step (p. 5).
- **Our reading:** the paper doesn't state the $\Delta t$ used in the experiments.

**Two learned variants** (Section 6, pp. 9–10), as "a promising first step":

- **(a) learning the change,** one offset $\theta^\Delta$ (p. 9):

  $$\min_{\theta^\Delta} \sum_t \sum_{\delta=0}^{\tau} \big\|\theta_t - (\theta_{t-\Delta t} + \theta^\Delta)\big\|_2 + \lambda \big\|\theta^\Delta\big\|_2 \tag{7}$$

- **(b) learning the coefficient,** a time-varying scale (p. 10):

  $$\min_{\theta^\Delta, \alpha, \beta} \sum_t \sum_{\delta=0}^{\tau} \big\|\theta_t - (\theta_{t-\Delta t} + \mathrm{softplus}(\alpha\delta + \beta)\, \theta^\Delta)\big\|_2 + \lambda \big\|\theta^\Delta\big\|_2 \tag{8}$$

- **Our reading:** $\tau$ is not defined in the paper.

### Choosing the hyperparameters with past data only

Any use of future data to tune is "methodologically unsound" (Section 4.2, p. 6). At each time $t$, the method simulates the choice it would have made at the previous step: it builds candidate parameters $\widetilde\theta_t(\alpha)$ from past checkpoints and scores them on a validation subset of the current data, $\mathcal{D}_t^{\mathrm{val}}$ (pp. 6–7):

$$\alpha^* = \arg\min_{\alpha \in \mathcal{S}} \mathcal{L}\big(f(\cdot; \widetilde\theta_t(\alpha)), \mathcal{D}_t^{\mathrm{val}}\big) \tag{6}$$

- $\mathcal{S}$ is the method's search space: $[0, 1]$ for downscaling, $\mathbb{R}$ for extrapolation (p. 7).
- $\alpha^*$ is then applied with the current $\theta_t$ to build $\widetilde\theta_{t+\delta}$, and the process repeats as data arrive (p. 7).

**Values used** (Appendix E.2, p. 20):

- downscaling: $\alpha = 0.956892$ for T5-small ("for all timestamps" in both NewsRoom tasks) and $\alpha = 0.988181$ for T5-large, from a random grid search over $[0.9, 1.0]$;
- Taylor: a random grid search with 30 values from $[-1, 1]$;
- WILDS-Time: "we found $\alpha = 1.0$ to be consistently optimal for the simulated future".

## Experimental setup

### Datasets and tasks (Appendix D, p. 18; Table 2, p. 19)

| Dataset | Task | Data | Time unit | Horizon $\delta$ |
|---|---|---|---|---|
| NewsRoom | language modeling | English WMT (Conference on Machine Translation) news, 2012–2016; about 7.1 million training tokens and 700k–720k test tokens per month | month | 12 months |
| NewsRoom | news summarization (NewsSum) | NewsRoom articles and summaries; NewsRoom offers about 60 months of continuous data, 2012–2016 (p. 18) | month | 12 months |
| Yearbook | gender prediction | 37k grayscale portraits from U.S. high-school yearbooks, 1930–2013 | year | 10 years |
| HuffPost | headline topic classification | news headlines, 2012–2018 | year | 3 years |
| arXiv | paper subject prediction | paper titles, 2007–2022 (2M examples) | year | 6 years |
| FMoW | land-use image classification | about 119,000 satellite images, 2002–2017 | year | 6 years |

- NewsRoom holds about 9 million news articles published between 2009 and 2016, partitioned by month and year (p. 18).
- WMT training and test splits for August 2012 and May 2016 were unavailable (p. 18).
- A primary constraint is "the lack of public datasets with fine-grained temporal resolution": most benchmarks offer only a few coarse time points (p. 7).

### Models and training (Table 2 and Appendix E.1, p. 19)

| Dataset | Model | Optimizer | Learning rate | Batch size | Training per timestamp |
|---|---|---|---|---|---|
| NewsRoom, language modeling | T5 | AdamW | $8 \times 10^{-4}$ | 16 | 1 epoch |
| NewsRoom, summarization | T5 | AdamW | $8 \times 10^{-4}$ | 16 | 3 epochs |
| Yearbook | 4-layer CNN (convolutional neural network) | Adam | $1 \times 10^{-3}$ | 32 | 300 iterations |
| HuffPost | DistilBERT | AdamW | $2 \times 10^{-5}$ | 32 | 1000 iterations |
| arXiv | DistilBERT | AdamW | $2 \times 10^{-5}$ | 64 | 1000 iterations |
| FMoW | DenseNet-121 | Adam | $1 \times 10^{-4}$ | 64 | 500 iterations |

- T5-small (70 million parameters) and T5-large (770 million) (p. 19); T5 is the Text-to-Text Transfer Transformer.
- NewsRoom: batch 2 with 8 gradient-accumulation steps (effective 16); the language-modeling objective is the LM adaptation objective (p. 19).
- T5-large is fine-tuned with LoRA (Low-Rank Adaptation), $r = 8$, $\alpha = 32$, dropout 0.1, on the query and value attention modules (p. 19).
- HuffPost and arXiv: an uncased DistilBERT with a fully connected classification layer (p. 19).
- FMoW: a DenseNet-121 pre-trained on ImageNet, with no L2 regularization (p. 19).
- The NewsRoom setup largely follows the Time Vectors paper (Nylund et al., 2024); the WILDS-Time setups follow the WILDS-Time benchmark paper (Yao et al., 2022a) (p. 18).
- Each experiment was run five times; mean and standard deviation are reported (p. 20).

### Baselines on WILDS-Time (Figure 3, p. 8; Appendix E.2, pp. 19–20)

- **ERM** (empirical risk minimization): in the sequential setting, the model at time $t$ is trained "on the cumulative union of all data observed from the start up to time $t$" (p. 19).
- **Domain generalization:** IRM (invariant risk minimization), penalty 1.0 (p. 19); GroupDRO (group distributionally robust optimization) (p. 20); DeepCORAL (deep correlation alignment), penalty 0.9 (p. 20).
- **Continual learning:** A-GEM (averaged gradient episodic memory), buffer of 1000 (p. 20); EWC (elastic weight consolidation), strength 0.5 (p. 20).

### Evaluation: forward transfer (Appendix C, pp. 17–18)

Performance is measured with $\delta$-forward transfer (FWT) (p. 7, p. 17). With $T_{\mathrm{train}} = \{t \mid 1 \leq t \leq T - \delta\}$ and $\mathcal{M}_{t,j}$ the performance (e.g. accuracy) of the model of time $t$ on data from a future time $j$ (p. 17):

$$\mathrm{Avg}_{\mathrm{FWT}} = \frac{1}{N_{\mathrm{eval}}} \sum_{t \in T_{\mathrm{train}}} \sum_{k=1}^{\delta} \mathcal{M}_{t,t+k} \tag{14}$$

$$\mathrm{Worst}_{\mathrm{FWT}} = \frac{1}{|T_{\mathrm{train}}|} \sum_{t \in T_{\mathrm{train}}} \min_{k \in \{1, \dots, \delta\}} \mathcal{M}_{t,t+k} \tag{15}$$

- $N_{\mathrm{eval}}$ is the number of valid $(t, t+k)$ pairs; $|T_{\mathrm{train}}| \cdot \delta$ when all are available (p. 17).
- Missing future steps are skipped; for an error metric (lower is better) the min becomes a max (p. 18).
- Metrics: perplexity and ROUGE-L for NewsRoom (Figures 2, 11, 12); accuracy for WILDS-Time (Table 3).

## Results

### NewsRoom, T5-small, average perplexity (Figure 2, p. 7)

Averaged over 12 future months; lower is better. Legend values, mean ± standard deviation:

| Method | Language modeling | News summarization |
|---|---|---|
| Oracle | 30.02 ± 0.02 | 5.53 ± 0.06 |
| Recent | 32.51 ± 0.02 | 6.05 ± 0.07 |
| Average | 34.04 ± 0.02 | 6.37 ± 0.04 |
| Downscaling | 32.37 ± 0.02 | 5.82 ± 0.05 |
| Taylor | 35.69 ± 0.05 | 6.42 ± 0.12 |

- "Downscaling is the only method that did not lead to a decrease in performance" (Figure 2 caption, p. 7).
- **Our reading:** "Oracle" is not defined in the text; its curve improves with time on language modeling, which suggests a model with access to the evaluated period.

### NewsRoom, T5-small, worst case and ROUGE-L (Figure 12, p. 22)

| Method | Worst-case perplexity, language modeling | Worst-case perplexity, summarization | ROUGE-L, panel (b) left | ROUGE-L, panel (b) right |
|---|---|---|---|---|
| Oracle | 33.32 ± 0.03 | 11.15 ± 0.08 | 40.24 ± 0.95 | 59.73 ± 0.76 |
| Recent | 38.32 ± 0.03 | 13.06 ± 0.17 | 38.95 ± 0.90 | 59.73 ± 0.79 |
| Average | 38.25 ± 0.02 | 13.16 ± 0.05 | 37.21 ± 0.51 | 60.05 ± 0.77 |
| Downscaling | 38.14 ± 0.02 | 12.41 ± 0.10 | 38.45 ± 0.93 | 60.13 ± 0.67 |
| Taylor | 42.37 ± 0.07 | 14.02 ± 0.21 | 37.51 ± 1.33 | 57.85 ± 1.13 |

- Panel (b) caption: "Average and Worse-case ROUGE-L"; it says the left panel is language modeling and the right one news summarization, but both panels are titled "News summarization" (p. 22). **Our reading:** left is the average, right the worst case, both on summarization.
- **Our reading:** in the worst case, Average is slightly better than Recent on language-modeling perplexity (38.25 vs 38.32) and on worst-case ROUGE-L (60.05 vs 59.73); in every average-case comparison it is worse.

### NewsRoom, T5-large (Figure 11, p. 21)

News summarization; left panels average case, right panels worst case:

| Method | Perplexity, average | Perplexity, worst | ROUGE-L, average | ROUGE-L, worst |
|---|---|---|---|---|
| Oracle | 3.45 ± 0.02 | 5.87 ± 0.05 | 41.92 ± 0.86 | 61.77 ± 0.55 |
| Recent | 3.67 ± 0.03 | 6.42 ± 0.06 | 40.50 ± 0.86 | 60.27 ± 0.69 |
| Average | 3.78 ± 0.02 | 6.45 ± 0.04 | 38.02 ± 0.60 | 59.33 ± 0.48 |
| Downscaling | 3.64 ± 0.02 | 6.35 ± 0.05 | 40.51 ± 0.90 | 60.13 ± 0.77 |
| Taylor | 3.78 ± 0.04 | 6.63 ± 0.09 | 39.59 ± 1.21 | 59.67 ± 1.21 |

- "Downscaling is the onlt [sic] method that does not consistently lead to performance decay across both evaluation metrics compared to the recent model" (Figure 11 caption, p. 21).
- The authors argue ROUGE-L is limited for temporal generalization, being sensitive to lexical variation rather than semantic shift (pp. 20–21).

### NewsRoom, yearly, T5-small (Appendix F, p. 21)

Summarization over two future years, average perplexity: Taylor $9.274 \pm 0.060$, recent $7.582 \pm 0.019$, downscaling $7.562 \pm 0.006$. For the second future year: downscaling $7.589 \pm 0.006$, recent $7.661 \pm 0.022$ (p. 21).

### WILDS-Time (Table 3, p. 20)

Accuracy (%), average / worst-case forward transfer, mean with standard deviation in parentheses (subscripts in the paper):

| Method | Yearbook | HuffPost | arXiv | FMoW |
|---|---|---|---|---|
| ERM | 92.10 (0.93) / 86.67 (1.64) | 69.37 (0.75) / 66.46 (0.93) | 42.81 (0.33) / 38.05 (0.48) | 32.76 (0.37) / 27.76 (0.60) |
| GroupDRO | 86.37 (1.20) / 79.76 (1.71) | 67.55 (0.64) / 64.61 (0.81) | 40.58 (0.35) / 35.44 (0.48) | 30.77 (0.41) / 26.11 (0.60) |
| IRM | 90.24 (1.24) / 84.56 (1.89) | 68.31 (0.60) / 65.25 (0.70) | 39.37 (0.37) / 34.54 (0.47) | 30.49 (0.47) / 25.97 (0.59) |
| DeepCoral | 88.59 (1.18) / 82.37 (1.76) | 68.69 (0.64) / 65.62 (0.73) | 41.73 (0.01) / 36.88 (0.03) | 31.84 (0.38) / 26.97 (0.52) |
| AGEM | 90.24 (1.24) / 84.56 (1.89) | 70.34 (0.68) / 67.41 (0.96) | 39.37 (0.37) / 34.54 (0.47) | 31.98 (0.30) / 27.50 (0.40) |
| EWC | 92.82 (0.47) / 87.07 (1.20) | 70.07 (0.77) / 67.12 (0.98) | 43.19 (0.87) / 39.75 (1.02) | 18.03 (2.68) / 15.14 (2.31) |
| Average | 87.34 (0.63) / 80.65 (1.08) | 68.84 (0.70) / 66.15 (0.93) | 41.10 (0.16) / 36.19 (0.25) | 28.57 (0.52) / 25.33 (0.62) |
| Recent | 92.64 (0.51) / 86.86 (1.15) | 70.59 (0.81) / 67.73 (1.07) | 47.34 (0.30) / 42.97 (0.32) | 32.27 (0.46) / 27.96 (0.60) |
| Downscaling | 92.62 (0.54) / 86.84 (1.17) | 70.60 (0.81) / 67.73 (1.07) | 47.34 (0.30) / 42.97 (0.32) | 32.27 (0.49) / 28.05 (0.59) |
| Taylor | 81.83 (0.67) / 75.32 (0.85) | 66.27 (1.80) / 63.07 (2.22) | 40.72 (0.91) / 36.85 (0.10) | 12.51 (3.75) / 14.70 (4.64) |

- Caption: "Best results are in green" (the Downscaling row is highlighted); "Recent model and downscaling consistently performs better compared to baselines for all datasets" (p. 20).
- Figure 3 (p. 8) shows the same comparison as bars: "No method consistently outperforms others across datasets".

**Average against Recent, in accuracy points** (**our arithmetic** from Table 3, average / worst):

| Dataset | Average − Recent |
|---|---|
| Yearbook | −5.30 / −6.21 |
| HuffPost | −1.75 / −1.58 |
| arXiv | −6.24 / −6.78 |
| FMoW | −3.70 / −2.63 |

**Our reading** of Table 3:

- Averaging past checkpoints is worse than the recent model on all four datasets, by 1.6 to 6.8 points.
- ERM (training on the union of all data so far) is close to Recent on Yearbook (92.10 vs 92.64) and FMoW (32.76 vs 32.27), and below it on arXiv (42.81 vs 47.34).
- EWC is higher than the highlighted Downscaling row on Yearbook (92.82 / 87.07 vs 92.62 / 86.84), so the green highlight is not the best entry in every column; likewise ERM is higher on FMoW average (32.76 vs 32.27).
- The AGEM row repeats the IRM row exactly on Yearbook and arXiv, a possible copy error in the table.
- With $\alpha = 1.0$ reported as optimal on WILDS-Time (p. 20), Downscaling should equal Recent; the small differences (e.g. FMoW worst 28.05 vs 27.96) are not explained.

### Continual learning against independent fine-tuning (Figure 6, p. 9)

Language modeling, average perplexity; solid: checkpoints fine-tuned sequentially (CL); dashed: each checkpoint fine-tuned independently from the pre-trained T5-small (Pre) (p. 8; Figure 6 caption, p. 9):

| Method | CL | Pre |
|---|---|---|
| Average | 34.0 | 39.5 |
| Downscaling | 32.5 | 40.6 |
| Taylor | 35.7 | 52.0 |

- "CL improves forward transfer for both interpolation and extrapolation methods significantly" (p. 8).
- "sequential fine-tuning is necessary for any extrapolation method to work" (p. 8).
- Close checkpoints are "not a sufficient condition" (p. 8): under CL, the parameter norm grows over time, from about 1002.32 to about 1003.07 (**our reading** of Figure 4, p. 9, news summarization), while it stays flat with pre-trained initialization; downscaling reduces it.
- **Our reading:** Recent is not shown for the Pre setting, so Figure 6 doesn't say how averaging independent fine-tunings compares with the latest independent fine-tuning. Downscaling (CL) is 32.5 here and 32.37 in Figure 2; the paper doesn't explain the difference.

### Other findings

- **Extrapolation step tuned with future data** (Figure 5, p. 9): even when $\alpha$ in Equation (4) is tuned on future validation data, on news summarization, the optimal $\alpha$ fluctuates over time and "were frequently less than one or negative" (p. 8); **our reading** of the plot: between about −0.7 and 0.3, mostly negative.
- **Learned extrapolation** (Table 1, p. 9; news summarization, 12 future months): 6.05 / 13.06 without (a) or (b), 6.09 / 13.07 with (a), 6.07 / 13.07 with (a) and (b); "we underperform the most recent model" (p. 10). **Our reading:** the two numbers match the average and worst-case perplexity of Recent for T5-small (Figures 2 and 12a), so the first row is likely the recent model; the table doesn't label it.
- **Trajectories:** under CL, PCA (principal component analysis) of T5-small weights draws smooth, U-shaped paths over time (Figures 14, 16, pp. 24, 26); with independent fine-tuning from the pre-trained model, the points form disjoint, noisy clusters (Figure 15, p. 25). **Our reading** of Figure 13 (p. 23): in PCA, Yearbook, arXiv and FMoW lie on U-shaped paths ordered by year; HuffPost (6 points) shows no clear path; the t-SNE (t-distributed stochastic neighbor embedding) projections of HuffPost and FMoW are scattered.
- "We find a one-dimensional structure corresponding to time, but the interaction of this dimension with the full parameter space remains an open problem" (p. 9).
- **Synthetic check** (Appendix A, pp. 15–16): with true parameters $\theta_t^* = \mathbf{a} + \mathbf{b}t + \mathbf{c}t^2 + \mathbf{d}t^3$ and targets $y_t = \mathbf{x}_t^\top \theta_t^* + \epsilon_t$, a linear regression recovers $\theta_t^*$ and second-order Taylor extrapolation tracks it (Figure 8, p. 16); an MLP (multi-layer perceptron) is not identifiable, its extrapolated norms diverge (Figure 9) and its extrapolation error is orders of magnitude higher (Figure 10, p. 16).

## Assumptions and limitations

Stated by the authors:

- **No free lunch** (Section 6, pp. 8–9): "Without strong and empirically validated assumptions regarding the nature of temporal distribution shifts, no algorithm can universally guarantee optimal future performance against arbitrary changes."
- **Coarse data** (p. 7): most public temporal benchmarks have only a few time points, "insufficient for meaningful extrapolation".
- **Non-identifiability** (Section 4.1, p. 6; Appendix A, p. 15): different parameters can give the same function, so a parameter trajectory "can contain unknown noise or discontinuities".
- **Sequential fine-tuning** is needed for interpolation and extrapolation to work, but it also grows the parameter norm (p. 8).
- **ROUGE-L** may be misleading for temporal generalization (pp. 20–21).
- **Future work:** model the non-linear evolution of parameters with explicit assumptions about how the data-generating process evolves (p. 9).

Other points from the paper:

- "Oracle" appears in Figures 2, 11 and 12 without a definition.
- On downscaling for WILDS-Time, the main text says it "gives sub-par performance on Wilds-Time datasets" (p. 7), while Table 3's caption says recent model and downscaling "consistently performs better compared to baselines for all datasets" (p. 20).
- The EMA weighting of Equation (1) is described (p. 4) but not evaluated.
- No time-series forecasting or anomaly-detection dataset is used: the domains are text and images (Appendix D, p. 18).
- Figure 6 compares CL and Pre for Average, Downscaling and Taylor only, on language modeling only (p. 9).
- The arXiv v1 read here predates the ICLR 2026 version; differences between them were not checked.

## Relevance to this thesis

**Our reading:**

- **The recency baseline is strong.** The paper's main finding is that "the most recent model" is hard to beat when the model must work on future data. The thesis's newest-task-vector-alone form of task arithmetic ([update methods](../method/update-methods.md#task-arithmetic)) is the analogue, and the paper supports keeping it in every scenario where judging on the data that arrives next matters, above all [only recent data kept](../method/scenarios.md#only-recent-data-kept).
- **But the paper's "Recent" and "Average" are not our task vectors.** Its checkpoints are fine-tuned sequentially, each from the previous one (Equation 5, p. 6), and merged as absolute weights with $\theta_0 = \mathbf{0}$ (p. 4). In the thesis, each task vector is fine-tuned from the same original model. Their Recent is therefore our [sequential fine-tuning](../knowledge/learning/continual-learning/sequential-fine-tuning.md); their Average of sequential checkpoints has no counterpart among our methods.
- **The closest match to our setting is their "Pre" initialization** (Figure 6, p. 9): independent fine-tunings from one pre-trained model. Averaging those is task arithmetic with equal weights $1/t$. There, Average was much worse than under CL (39.5 vs 34.0 perplexity), but Recent was not reported, so the paper doesn't answer our question: does averaging independent task vectors beat the newest one? The thesis measures it directly.
- **Why averaging lost, in the paper's words:** "older parameters introducing noise as a result of distributional shifts over time" (p. 7). For us, this predicts that task arithmetic with equal weights is at risk on the datasets that drift most (ETTh2, Weather, Exchange rate), and that weights tuned per task vector should down-weight old data dumps there.
- **Judged on what?** The paper judges only forward transfer (future data). Most of our scenarios are judged on all the data seen so far, where averaging keeps old behavior that the recent model forgets. The two findings can both hold: the thesis should report results on the next data dump and on all data so far, side by side.
- **Tuning with past data only** (Equation 6, p. 7) is the rule our scenarios already follow: weights tuned on the held-out part of the current data dump, never on the future.
- **Downscaling is a cheap form to keep in mind.** In our task-vector setting, the analogue is the weight on the newest task vector below 1, $\theta_{\mathrm{orig}} + \lambda \tau_t$ with $\lambda < 1$, i.e. shrinking toward the original model, not toward zero. The paper's gains were small (e.g. 32.37 vs 32.51 perplexity, Figure 2) and null on WILDS-Time; whether it helps our models is not shown.
- **Extrapolating along the last task vectors** (Taylor) failed everywhere in the paper; it is not worth adding as a form of task arithmetic.
- **Continual learning keeps parameters on a smooth path** (Figures 14–15): a fact for the knowledge base on [weight-space geometry](../knowledge/learning/continual-learning/model-merging/weight-space-geometry.md), and a reason why sequential fine-tuning may combine poorly with merging measured from the original model.

## Quotes worth keeping

> "none of the evaluated methods consistently outperforms the simple baseline of using the latest available model parameters in all scenarios." (p. 1)

> "Among the evaluated methods, the only one that consistently avoided performance degradation across datasets was the downscaling of recent model parameters." (p. 3)

> "We observe that θt, despite its simplicity, is often surprisingly competitive in time-evolving real-world settings." (p. 4)

> "Any use of future data, which is reserved for evaluation is methodologically unsound." (p. 6)

> "The performance decline with model averaging is likely due to older parameters introducing noise as a result of distributional shifts over time." (p. 7)

> "We highlight that Figure 6 shows that sequential fine-tuning is necessary for any extrapolation method to work." (p. 8)

> "Our findings highlight that the key to temporal generalization is thus not to design new algorithms, but to identify the reasonable assumptions about how the data generating process evolves over time." (p. 10)
