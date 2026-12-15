# yu2024language — Language Models are Super Mario: Absorbing Abilities from Homologous Models as a Free Lunch

- **Status:** verified (2026-12-15)
- **Reference:** Yu, Yu, Yu, Huang, Li; ICML 2024 (PMLR 235); arXiv 2311.03099 ([references.bib](references.bib))
- **Version read:** arXiv v3, 21 pages: main text pp. 1–9, references pp. 10–13, appendix pp. 14–21
- **Read:** everything except the reference list (pp. 10–13, skimmed)
- **Code:** <https://github.com/yule-BUAA/MergeLM> (p. 2)

## In one paragraph

The paper introduces **DARE (Drop And REscale)**: in the delta parameters of a fine-tuned model (fine-tuned minus pre-trained weights), set each entry to zero with probability $p$ and multiply the rest by $1/(1-p)$ (p. 1, p. 3).

Applied to SFT (supervised fine-tuning) language models (LMs), it removes 90% or even 99% of the delta parameters without much loss; the abstract notes that these deltas are small (typically within 0.002) and highly redundant (p. 1).

Used as a plug-in before an existing merging method (task arithmetic, TIES-Merging and others), it sparsifies each model's deltas to reduce interference, and often keeps or improves the merged model's performance (pp. 4–7).

It fails when the deltas are large: once a model has gone through continued pre-training, its deltas reach around 0.03, and dropping only 10% of them collapses performance (p. 2, pp. 8–9).

## Problem

**Two questions** (pp. 1–2):

- How redundant are the delta parameters that SFT adds to a pre-trained LM, and can most of them be removed with no data, no retraining and no GPU (graphics processing unit)?
- Can several SFT models fine-tuned from the same backbone ("homologous" models) be merged into one model with all their abilities, with less parameter interference?

**Setting** (p. 3):

- pre-trained parameters $\theta_{\mathrm{PRE}} \in \mathbb{R}^d$; for task $t$, SFT parameters $\theta_{\mathrm{SFT}}^t \in \mathbb{R}^d$ obtained by fine-tuning on task-specific data;
- **delta parameters** $\delta^t = \theta_{\mathrm{SFT}}^t - \theta_{\mathrm{PRE}} \in \mathbb{R}^d$;
- **model merging:** given $K$ tasks and their SFT models $\{\theta_{\mathrm{SFT}}^{t_1}, \dots, \theta_{\mathrm{SFT}}^{t_K}\}$, build one model $\theta_{\mathrm{M}}$ that handles all $K$ tasks at once;
- all models to merge are fine-tuned from the **same pre-trained backbone** (p. 3).

## Method

### DARE (Section 3.1, p. 3)

Given $\delta^t = \theta_{\mathrm{SFT}}^t - \theta_{\mathrm{PRE}}$ and a drop rate $p$, Equation (1), p. 3:

$$
\begin{aligned}
m^t &\sim \mathrm{Bernoulli}(p), \\
\tilde{\delta}^t &= (1 - m^t) \odot \delta^t, \\
\hat{\delta}^t &= \tilde{\delta}^t / (1 - p).
\end{aligned}
$$

- $m^t$ is a mask of the same size as $\delta^t$, each entry 1 with probability $p$; an entry with $m = 1$ is **dropped** (set to zero).
- The model used for inference is $\theta_{\mathrm{DARE}}^t = \hat{\delta}^t + \theta_{\mathrm{PRE}}$ (p. 3).
- With $p = 0$ it is the standard SFT model (p. 5).

**Why the rescale** (p. 3, "Theoretical Analysis"). For a linear layer with pre-trained $W \in \mathbb{R}^{m \times n}$, $b \in \mathbb{R}^m$, deltas $\Delta W$, $\Delta b$ and input $x \in \mathbb{R}^n$, the $i$-th output is

$$\mathbb{E}[h_i] = \sum_{j=1}^n w_{ij} x_j + b_i + \sum_{j=1}^n \Delta w_{ij} x_j + \Delta b_i = h_i^{\mathrm{PRE}} + \Delta h_i .$$

If DARE drops with ratio $p$ and rescales by a factor $\gamma$, then

$$\mathbb{E}[\hat{h}_i] = h_i^{\mathrm{PRE}} + (1 - p) \cdot \gamma \cdot \Delta h_i ,$$

so with $\gamma = 1/(1-p)$, $\mathbb{E}[h_i] = \mathbb{E}[\hat{h}_i]$: DARE keeps the original embeddings in expectation (p. 3).

- The authors call this "a rough proof" (p. 3).
- The analysis covers linear transformations, which most LM parameters take part in (feed-forward layers; query, key, value and output projections of self-attention) (p. 3).

**DARE vs Dropout** (p. 4): both drop at random and rescale, but DARE works on delta parameters, not on model outputs, and removes them *permanently*, without training; Dropout removes outputs *temporarily* during training and keeps them all at inference.

### Merging with DARE (Section 3.2, pp. 4–5)

Hypothesis: by setting most deltas to zero, DARE can reduce the interference of parameters between models (p. 4, citing Yadav et al. 2023).

Recipe: apply DARE to each model's deltas separately, then merge the results with an established method (p. 4).

**Task arithmetic**, as written in the paper, Equation (2), p. 4, with $\lambda$ "the scaling term to determine the importance of the models to be merged":

$$\theta_{\mathrm{M}} = \theta_{\mathrm{PRE}} + \lambda \cdot \sum_{k=1}^K \delta^{t_k} = \theta_{\mathrm{PRE}} + \lambda \cdot \sum_{k=1}^K (\theta_{\mathrm{SFT}}^{t_k} - \theta_{\mathrm{PRE}})$$

**Task arithmetic with DARE**, Equation (3), p. 5:

$$
\begin{aligned}
\theta_{\mathrm{DARE}}^{t_k} &= \mathrm{DARE}(\theta_{\mathrm{SFT}}^{t_k}, \theta_{\mathrm{PRE}}, p), \quad 1 \le k \le K, \\
\theta_{\mathrm{M}} &= \theta_{\mathrm{PRE}} + \lambda \cdot \sum_{k=1}^K \hat{\delta}^{t_k} = \theta_{\mathrm{PRE}} + \lambda \cdot \sum_{k=1}^K (\theta_{\mathrm{DARE}}^{t_k} - \theta_{\mathrm{PRE}}).
\end{aligned}
$$

- One drop rate $p$ for all models in the equation (p. 5).
- DARE is "a versatile plug-and-play module" usable with any merging method: Average Merging, Fisher Merging, RegMean (regression mean) and TIES-Merging (p. 5). (TIES stands for TrIm, Elect Sign & merge, from [yadav2023ties](yadav2023ties.md).)

**The merging methods combined with DARE** (A.3, pp. 14–15):

- **Average Merging:** averages the models' parameters (p. 14).
- **Task Arithmetic:** a scaling term controls the contributions of the pre-trained backbone and the models to merge (p. 15).
- **Fisher Merging:** weights the parameters by their importance, from the Fisher information matrix (p. 15).
- **RegMean:** recasts merging as a linear regression with closed-form solutions (p. 15).
- **TIES-Merging:** trims low-magnitude parameters, resolves sign disagreements, merges the parameters with consistent signs (p. 15).

**Why TIES benefits more from DARE** (pp. 6–7): TIES first removes each model's low-magnitude deltas, which may lower performance; after DARE, the dropped deltas are zero, the smallest magnitude, so TIES's trim step removes those DARE already dropped, "avoiding performance reduction in the first step".

## Experimental setup

**Decoder-based LMs** (p. 5; Table 3, p. 14):

| Task | SFT model | Pre-trained backbone |
|---|---|---|
| Instruction-following | WizardLM-7B, -13B, -70B | llama-7b, Llama-2-13b, Llama-2-70b |
| Mathematical reasoning | WizardMath-7B, -13B, -70B | Llama-2-7b, Llama-2-13b, Llama-2-70b |
| Code-generating | WizardCoder-Python-7B, -13B, -34B | CodeLlama-7b-, 13b-, 34b-Python |
| Code-generating | llama-2-13b-code-alpaca | Llama-2-13b |

- Benchmarks: AlpacaEval (win rate), GSM8K and MATH (zero-shot accuracy), HumanEval and MBPP (pass@1) (p. 5).
- Inference with vLLM, temperature 0.0 (greedy decoding), at most 1,024 generated tokens on GSM8K and 2,048 on the others (p. 5).
- **Our reading:** no fine-tuning by the authors for the decoder models: the SFT models are public checkpoints, linked in Table 3 (p. 14).

**Encoder-based LMs** (p. 5):

- bert-base-uncased and roberta-base, fine-tuned by the authors on the 8 GLUE (General Language Understanding Evaluation) datasets: CoLA, SST-2, MRPC, QQP, STS-B, MNLI, QNLI, RTE.
- GLUE test labels aren't public: the original training data is split 90% / 10% into training and validation, and the original validation set is the test set.
- 10 epochs with warm-up, weight decay 0.01, learning rate 1e-5 or 5e-5, the best per model and dataset (Table 4, p. 14).
- Metrics: Matthews correlation (CoLA), accuracy (SST-2, QNLI, RTE), matched accuracy (MNLI), accuracy and F1 (MRPC, QQP), Pearson and Spearman correlation (STS-B) (p. 5).
- GPUs: NVIDIA Tesla V100 and A100 (p. 5).

**Redundancy experiment** (Section 4.2, p. 5): $p \in \{0.0, 0.1, \dots, 0.9, 0.99\}$, DARE applied to a single SFT model.

**Merging, decoder-based** (Section 4.3, p. 6):

- Only Task Arithmetic and TIES-Merging, "for feasible computations".
- Scaling term chosen from $[0.5, 1.0]$; TIES retain ratio of largest-magnitude parameters from $[0.5, 0.7, 0.9]$.
- Merged: WizardLM-13B, WizardMath-13B and llama-2-13b-code-alpaca, all from Llama-2-13b; WizardCoder-Python-13B is excluded since it comes from CodeLlama-13b-Python.
- The drop rate used for Table 1 isn't stated in the paper (**our reading** of pp. 5–6).

**Merging, encoder-based** (Section 4.3, p. 6; A.4, p. 15):

- All five merging methods, with grid search (Table 5, p. 15):

| Method | Searched hyperparameters |
|---|---|
| Task Arithmetic | scaling term $[0.1, 0.3, 0.5, 0.7, 0.9, 1.0]$ |
| Fisher Merging | scaling term $[0.1, 0.3, 0.5, 0.7, 0.9, 1.0]$; examples for the Fisher matrix $[256, 512, 1024, 2048]$ |
| RegMean | scaling term to reduce non-diagonal items $[0.1, 0.3, 0.5, 0.7, 0.9, 1.0]$; examples for the inner-product matrices $[256, 512, 1024, 2048]$ |
| TIES-Merging | scaling term $[0.1, 0.3, 0.5, 0.7, 0.9, 1.0]$; retain ratio $[0.1, 0.2, 0.3]$ |

- DARE drop rate searched in $[0.1, 0.2, \dots, 0.9]$, best setting kept (p. 15).
- A multi-task model, fine-tuned on all tasks together, is reported as the "oracle" (p. 6).

**Baselines for the analysis:**

- **DropOnly:** random drop without rescaling (Section 4.4, p. 7).
- **MP (magnitude-based pruning):** adapted to delta parameters, without retraining; keeps the largest-magnitude deltas (Section 4.5, p. 8).

## Results

### Redundancy of SFT deltas (Section 4.2, pp. 5–6)

- DARE removes 90% of the delta parameters without significantly lowering performance, in some cases 99% (pp. 5–6; Figures 3–4, pp. 5–6).
- **Larger models tolerate higher drop rates:** WizardMath-70B performs well at $p = 0.99$, while WizardMath-7B and -13B fail (p. 6; Figure 3a, p. 5).
- **An exception:** WizardLM-70B drops sharply on AlpacaEval at $p = 0.9$, unlike WizardMath-70B and WizardCoder-Python-34B; the authors' guess is that instruction-following needs more delta parameters and stronger dependencies among them (B.1, p. 16; Figure 12a).

### Merging decoder-based LMs (Table 1, p. 6)

Copied as printed, without the paper's bold and underline marks for the best and second-best (WizardLM-13B = LM, WizardMath-13B = Math, llama-2-13b-code-alpaca = Code; "/" = not evaluated):

| Merging | Models | DARE | AlpacaEval | GSM8K | MATH | HumanEval | MBPP |
|---|---|---|---|---|---|---|---|
| / | LM | No | 67.20 | 2.20 | 0.04 | 36.59 | 34.00 |
| / | Math | No | / | 64.22 | 14.02 | / | / |
| / | Code | No | / | / | / | 23.78 | 27.60 |
| Task Arithmetic | LM & Math | No | 67.04 | 66.34 | 13.40 | 28.66 | 30.60 |
| Task Arithmetic | LM & Math | Yes | 67.45 | 66.26 | 12.86 | 26.83 | 32.40 |
| Task Arithmetic | LM & Code | No | 68.07 | / | / | 31.70 | 32.40 |
| Task Arithmetic | LM & Code | Yes | 67.83 | / | / | 35.98 | 33.00 |
| Task Arithmetic | Math & Code | No | / | 64.67 | 13.98 | 8.54 | 8.60 |
| Task Arithmetic | Math & Code | Yes | / | 65.05 | 13.96 | 10.37 | 9.80 |
| Task Arithmetic | LM & Math & Code | No | 69.03 | 58.45 | 9.88 | 18.29 | 29.80 |
| Task Arithmetic | LM & Math & Code | Yes | 69.28 | 56.48 | 10.16 | 23.17 | 31.60 |
| TIES-Merging | LM & Math | No | 68.63 | 15.77 | 2.04 | 37.80 | 35.60 |
| TIES-Merging | LM & Math | Yes | 68.70 | 36.16 | 4.56 | 36.59 | 37.00 |
| TIES-Merging | LM & Code | No | 63.63 | / | / | 0.0 | 0.0 |
| TIES-Merging | LM & Code | Yes | 67.15 | / | / | 18.29 | 26.40 |
| TIES-Merging | Math & Code | No | / | 63.23 | 13.56 | 9.76 | 22.40 |
| TIES-Merging | Math & Code | Yes | / | 64.82 | 13.88 | 10.37 | 23.60 |
| TIES-Merging | LM & Math & Code | No | 65.91 | 62.55 | 9.54 | 21.95 | 30.40 |
| TIES-Merging | LM & Math & Code | Yes | 72.50 | 58.00 | 9.20 | 29.27 | 31.40 |

The authors' reading (p. 6):

- DARE often helps Task Arithmetic and TIES-Merging, in many cases beyond the source model, by the authors' account (p. 6): with Task Arithmetic, +3.10% for LM & Math & Code vs LM on AlpacaEval, +3.18% for LM & Math vs Math on GSM8K, +19.57% for LM & Code vs Code on MBPP.
  - **Our reading:** these are relative gains over the source model (e.g. $69.28 / 67.20 - 1 = 3.10\%$), not points; and for GSM8K the 66.26 with DARE is slightly below the 66.34 without.
- TIES-Merging benefits more from DARE than Task Arithmetic does.
- llama-2-13b-code-alpaca seems poorly fine-tuned for code (worse than WizardLM-13B), which hurts the merges that include it: "an essential prerequisite for effective model merging is that each source model to be merged should be well fine-tuned" (p. 7).
- **Our reading of the table:** DARE doesn't always help; e.g. TIES-Merging LM & Math & Code falls on GSM8K (62.55 → 58.00), Task Arithmetic LM & Math & Code on GSM8K (58.45 → 56.48).

### Merging encoder-based LMs (Figure 5, p. 7; Figure 13, p. 16)

- DARE "often yields modestly better results": average improvement of 0.58% (Average Merging), 0.36% (Task Arithmetic), 0.37% (Fisher Merging), −0.03% (RegMean), 0.84% (TIES-Merging) (p. 7).
- The merged model "still struggles to surpass the single model in some cases" (p. 7).
- The gains from DARE are larger on decoder-based than on encoder-based LMs; the authors' possible reason is that the larger decoder models can hold more abilities (p. 7).

### Merged 7B models on the Open LLM Leaderboard (Table 2, p. 7; A.5, p. 15)

- supermario_v1: NeuralBeagle14-7B and Turdus (both from Beagle14-7B), DARE $p = 0.3$, Task Arithmetic with scaling term 0.8.
- supermario_v2: WildMarcoroni-Variant1-7B and WestSeverus-7B-DPO-v2 (both from Mistral-7B-v0.1), DARE $p = 0.5$, scaling term 0.5.
- Averages: supermario_v1 74.85 vs 74.74 and 74.76 for its sources (Beagle14-7B reported in place of Turdus); supermario_v2 75.49 vs 75.29 and 75.29 (Table 2, p. 7).
- supermario_v2 ranked first on the leaderboard among 7B models until January 28th, 2024 (p. 7).

### The rescale is essential (Section 4.4, pp. 7–8)

- Layer-by-layer cosine similarity of token embeddings, original model vs DARE or DropOnly (Figure 6, p. 7):
  - DARE keeps similarities above 0.95 even at $p = 0.9$;
  - DropOnly keeps them only at $p = 0.1$; on WizardMath-7B they fall to about 0.85 at $p = 0.5$ and 0.68 at $p = 0.9$ (p. 8).
- Without rescaling, results are usually worse, and the gap grows with $p$ (p. 8; Figure 8, p. 8; Figures 14–15, p. 17).
- Already "dropping 30% or 40% delta parameters without rescaling would noticeably lead to worse results" (p. 2).

### DARE vs magnitude-based pruning (Section 4.5, p. 8)

- DARE beats MP in most cases, more clearly at high drop rates; the authors' explanation is that MP ignores the contribution of small deltas, so it doesn't keep the original embeddings (p. 8; Figure 9, p. 8; Figures 16–17, pp. 17–18).
- Adding the rescale to MP makes it worse: at drop rate 0.7, on 7B models, from 43.85 to 10.61 on AlpacaEval, 46.70 to 0.37 on GSM8K, 21.34 to 3.05 on HumanEval (p. 8).

### When DARE works: the size of the deltas (Section 4.6, pp. 8–9)

- WizardCoder-Python-13B measured against Llama-2-13b instead of its real parent CodeLlama-13b-Python (which had extra training on 500B tokens of code): dropping only 10% of the deltas takes pass@1 on HumanEval/MBPP from 63.41/55.4 to 0.0/0.0 (p. 8).
- The deltas against Llama-2-13b are often greater than 0.01, "several orders of magnitude bigger" than those against CodeLlama-13b-Python, usually within 0.0002 (p. 8; Figure 10, p. 9).
- For the other 13B models fine-tuned from Llama-2-13b, most deltas are below 0.002 (p. 9).
- **Conclusion of the authors:** "DARE can work well when the absolute values of SFT delta parameters are relatively small (e.g., within 0.002). Otherwise, DARE may fail." (p. 9)

Deciles of the delta values for the decoder-based models (Table 6, p. 21, "derived by sorting the entire ranges"; B.5, p. 18, says the decoder ranges come from a random 10% of the delta parameters):

| Model vs backbone | min | 10% | 20% | 30% | 40% | 50% | 60% | 70% | 80% | 90% | max |
|---|---|---|---|---|---|---|---|---|---|---|---|
| WizardLM-13B vs Llama-2-13b | −3.93e-02 | −0.16e-02 | −0.10e-02 | −0.06e-02 | −0.03e-02 | 0.00 | 0.03e-02 | 0.06e-02 | 0.10e-02 | 0.16e-02 | 4.81e-02 |
| WizardMath-13B vs Llama-2-13b | −0.69e-02 | −0.06e-02 | −0.04e-02 | −0.02e-02 | −0.01e-02 | 0.00 | 0.01e-02 | 0.02e-02 | 0.04e-02 | 0.06e-02 | 0.74e-02 |
| llama-2-13b-code-alpaca vs Llama-2-13b | −8.42e-02 | −3.05e-05 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 3.05e-05 | 7.98e-02 |
| WizardCoder-Python-13B vs CodeLlama-13b-Python | −1.86e-03 | −1.81e-04 | −1.07e-04 | −6.87e-05 | −3.34e-05 | 0.00 | 3.34e-05 | 6.87e-05 | 1.07e-04 | 1.81e-04 | 1.82e-03 |
| WizardCoder-Python-13B vs Llama-2-13b | −2.40 | −3.81e-02 | −2.47e-02 | −1.53e-02 | −7.31e-03 | 7.63e-06 | 7.32e-03 | 1.53e-02 | 2.47e-02 | 3.81e-02 | 2.40 |

The same table gives the deciles for bert-base-uncased and roberta-base on each GLUE dataset; their 10% and 90% deciles are of order 3e-04 to 3e-03 in magnitude, with maxima from about 2e-03 to 7.5e-02 (Table 6, p. 21; **our summary**).

### Dropping fine-tuned parameters, not deltas (Section 4.7, p. 9)

- Dropping the fine-tuned parameters (pre-trained plus delta) instead of the deltas, even at drop rate 0.1, makes decoder-based LMs fail: WizardLM-13B on AlpacaEval 67.20 → 8.56; WizardMath-13B on GSM8K/MATH 64.22/14.02 → 0.38/0.16; WizardCoder-Python-13B on HumanEval/MBPP 63.41/55.40 → 0.0/0.20 (p. 9).
- On encoder-based LMs, dropping fine-tuned parameters with DARE or MP also gives worse results (p. 9; Figure 11, p. 9; Figure 21, p. 20).
- The authors read this as: "the knowledge is inherent in pre-trained LMs, and SFT is responsible for unlocking instead of introducing new capabilities" (p. 9).

## Assumptions and limitations

- **Same pre-trained backbone** for all merged models (p. 3, p. 6).
- **Small deltas:** DARE works when the deltas are small, e.g. within 0.002; with larger deltas, e.g. after continued pre-training (around 0.03), it may fail (p. 2, p. 9).
- **The drop rate must be "properly set",** and its tolerance grows with model size; inferring an upper bound on $p$ from model capacity is left as future work (pp. 3–4).
- **The justification is approximate:** an expectation argument for linear layers, called "a rough proof" by the authors (p. 3); it says nothing about the variance of a single draw.
- **Gains are not universal:** in the encoder merges the average gains are below 1% and negative for RegMean (p. 7), and some Table 1 entries get worse with DARE (our reading of Table 1, p. 6).
- **Source models must be well fine-tuned** for merging to work (p. 7).
- **Domain:** language models only, encoder (BERT, Bidirectional Encoder Representations from Transformers; RoBERTa, its robustly optimized variant) and decoder (LLaMA, Llama 2, Code Llama, Mistral) (pp. 5–7).
- **Our reading:**
  - Results come from a single random draw of the mask as far as the paper reports: no seeds or variance across masks are given.
  - The drop rate used in the decoder merges of Table 1 isn't stated.
  - No comparison with the multi-task oracle is shown for the decoder-based LMs; for the encoder-based ones it is only in Figures 5 and 13 (bar charts, no numbers printed).
  - Nothing on regression, forecasting, anomaly detection or small models trained from scratch.

## Relevance to this thesis

**Our reading:**

- **The DARE step we implement:** per task vector, Bernoulli($p$) mask, zero the dropped entries, multiply the rest by $1/(1-p)$; then the usual merge, $\theta_{\mathrm{PRE}} + \lambda \sum_k \hat{\delta}^{t_k}$ for task arithmetic, or TIES on the DARE-processed vectors (Equations 1 and 3, pp. 3, 5).
- **The size condition is the main risk for us:** the paper's evidence is for SFT deltas of large pre-trained LMs, mostly within 0.002. Our time-series models are much smaller and their task vectors may be large relative to the weights (e.g. a new period of a drifting signal), which is the regime where DARE "may fail" (p. 9).
  - Worth measuring before using DARE: the deciles of our task vectors, as in Table 6 (p. 21).
  - The tolerance of $p$ grows with model size (p. 6), so small models may need low drop rates.
- **Hyperparameters to tune:** $p$ on validation data, together with $\lambda$; the paper's grid ($p \in [0.1, \dots, 0.9]$, scaling term $[0.1, \dots, 1.0]$, Table 5, p. 15) is a reasonable starting point.
- **Randomness:** since the mask is random, our runs should report the spread over mask seeds, which the paper doesn't.
- **Cheap:** no data, no gradients, no GPU for the DARE step itself (p. 2, p. 9), which fits the "nearly free" role DARE has in our list of update methods.
- **The rescale matters:** a DropOnly or magnitude-pruning variant is not equivalent (pp. 7–8); our implementation should keep the $1/(1-p)$ factor.

## Quotes worth keeping

> "SFT delta parameter value ranges are typically small (within 0.002) with extreme redundancy, and DARE can effortlessly eliminate 90% or even 99% of them" (p. 1)

> "However, once models undergo continuous pre-training, the delta parameters can rapidly reach around 0.03, making DARE infeasible." (p. 2)

> "By setting γ = 1/(1 − p), we have E[h_i] = E[ĥ_i], concluding that DARE can approximate the original embeddings." (p. 3)

> "In practice, we find that DARE is applicable when the drop rate p is properly set, and the tolerance of p grows with LMs' parameter sizes." (p. 3)

> "It is also worth noticing that DARE is a versatile plug-and-play module and can be applied to any model merging methods" (p. 5)

> "To this end, we conclude that DARE can work well when the absolute values of SFT delta parameters are relatively small (e.g., within 0.002). Otherwise, DARE may fail." (p. 9)
