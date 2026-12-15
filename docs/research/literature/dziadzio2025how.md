# dziadzio2025how — How to Merge Your Multimodal Models Over Time?

- **Status:** verified (2026-12-15)
- **Reference:** Dziadzio, Udandarao, Roth, Prabhu, Akata, Albanie, Bethge; CVPR (Conference on Computer Vision and Pattern Recognition) 2025; arXiv 2412.06712 ([references.bib](references.bib))
- **Version read:** arXiv v1 (9 Dec 2024, p. 1 margin; the only arXiv version), labeled "Technical Report" on arXiv; 18 pages: main text pp. 1–9, references pp. 9–13, supplementary appendices A–F pp. 14–18. The CVPR camera-ready was not read.
- **Read:** main text in full (pp. 1–9); appendices A–F in full (pp. 14–18). Of the references, only pp. 12–13 opened (to identify [68], [76], [84], [89], [95])
- **Code:** <https://github.com/ExplainableML/fomo_in_flux> (arXiv comment field; the paper itself links it as "here", p. 1)

## In one paragraph

Standard model merging assumes all expert models, fine-tuned from one base model, are available at once and merged in one step; in practice new tasks arrive over time, and experts have to be merged as they come: the paper calls this **temporal model merging** (p. 1).

It proposes **TIME** (Temporal Integration of Model Expertise), a framework that splits the design space into three axes (pp. 2–3):

1. **initialization:** which weights each new expert starts training from;
2. **deployment:** which weights are put into use after each task;
3. **merging technique:** how weights are combined, at both points.

On the FoMo-in-Flux continual pretraining benchmark with CLIP (Contrastive Language-Image Pre-training) models, 20 tasks by default (p. 5), the four key insights are (p. 2):

- **[A]** standard "offline" merging (every expert from the base model, all experts merged) does not generalize to the temporal setting: it barely accumulates new knowledge, and falls below a simple replay baseline (Sec. 4.2, pp. 5–6; Figure 3, p. 5);
- **[B]** sophisticated merging techniques give at best marginal gains over weight averaging (Sec. 4.5, Figure 6, p. 7);
- **[C]** initialization and deployment matter most: an exponential moving average (EMA) of the experts, used both to initialize the next expert and as the deployed model, is the best combination, called **Best-in-TIME** (Sec. 4.4, Figure 5, p. 7);
- **[D]** temporal merging scales well with model size and compute (Sec. 4.6, p. 8).

## Problem

**Standard vs temporal merging** (pp. 1, 3):

- standard merging fine-tunes a fixed base model independently on $k$ tasks and merges the $k$ independent experts simultaneously, offline, after all have converged (pp. 1, 3);
- in continual pretraining, merging is done sequentially from past checkpoints (p. 3, citing [68], [76]);
- both are "specific instances" of temporal merging (p. 3).

**Questions asked** (p. 1):

1. Is temporal model merging significantly influenced by the choice of initialization for expert training?
2. Over time, which merging techniques are most suitable?
3. Should merging strategies differ between initialization and deployment?

**Notation** (p. 2):

- $t$: the task at time $t$; $\theta_t$: model weights at task $t$;
- $\theta_t^I$, $\theta_t^S$, $\theta_t^O$: the weights used for **initialization**, the **saved** checkpoint (the trained expert) and the **output** (deployed) weights at task $t$;
- standard merging treats weights as a fixed set $\{\theta_k\}_{k=1}^K$; temporal merging orders them along time (p. 2);
- $M_t$: the number of models to merge at step $t$ (with $t = 0$ and $M_t = M$ for standard model merging, p. 4);
- $\mathcal{F}$: the merging hyperparameters (p. 3); $\mathcal{S}$: the storage of expert weights (p. 4);
- $\theta_0$: the base (zero-shot) weights (p. 3). Figure 2's checkpoint buffer holds $\theta_{zs}$ and, as a separate entry, $\theta_0^s$ (p. 3); **our reading:** $\theta_{zs}$ is the base model $\theta_0$ of the text, and the paper doesn't say what $\theta_0^s$ is.

## Method

### Axis 1: initialization (p. 3)

The number of possible starting points grows exponentially over time (p. 3). Three protocols:

- $\mathrm{init}_{ZS}$: always start from the base zero-shot weights $\theta_0$;
- $\mathrm{init}_{FT}$: start from the latest fine-tuned weights $\theta_{t-1}^S$;
- $\mathrm{init}_{EMA}$: start from an unrolled exponential moving average of all previous experts $\{\theta_{t'}^S\}_{1,\dots,t-1}$, computed by repeated merging (Eq. 1, p. 3):

$$\theta_{t'}^{\mathrm{EMA}} = f_{\mathrm{merge}}\left(\theta_{t'-1}^{\mathrm{EMA}}, \theta_{t'-1}^S, \mathcal{F}\right), \qquad \theta_t^I = \theta_t^{\mathrm{EMA}}$$

### Axis 2: deployment (p. 3)

Continual pretraining deploys the trained model $\theta_t^S$ directly; standard merging applies $f_{\mathrm{merge}}$ to a fixed set of $k$ experts; temporal merging must handle a growing number of experts and balance recent updates against past knowledge (p. 3). Three protocols:

- $\mathrm{deploy}_{FT}$: deploy the latest fine-tuned expert, printed as $\theta_s^O = \theta_t^S$;
- $\mathrm{deploy}_{EMA}$: deploy the unrolled EMA merge over all experts, $\theta_t^O = \theta_{t+1}^{\mathrm{EMA}}$, following Eq. 1;
- $\mathrm{deploy}_{ALL}$: apply $f_{\mathrm{merge}}$ to all previous experts, printed as $\{\theta_{t'}^S\}_1^{t-1}$.

**Our reading:** the subscripts as printed look like slips: $\theta_s^O$ should be $\theta_t^O$, and $\theta_{t+1}^{\mathrm{EMA}}$ is the EMA after including $\theta_t^S$; for $\mathrm{deploy}_{ALL}$ the upper index $t-1$ would exclude the expert just trained, which the pipeline's step 4 (deploy over the storage $\mathcal{S}$, after appending $\theta_t^S$, p. 4) includes.

### Axis 3: merging techniques (pp. 3–4)

Nine techniques, compared in Table 1 (p. 4):

| Method | Sparsification | Consensus | Scaling |
|---|---|---|---|
| Weight averaging | ✗ | Linear Int. | Weight coeff. |
| SLERP | ✗ | Spherical Int. | Weight coeff. |
| Task Arithmetic | ✗ | Linear Int. | Scaling factor |
| MagMax | ✗ | Max. Magnitude | Scaling factor |
| TIES | Top-k | Sign Agreement | Scaling factor |
| DARE-TIES | Random | Sign Agreement | Scaling factor |
| Breadcrumbs-TIES | Top/Bottom-k | Sign Agreement | Scaling factor |
| Model Stock | ✗ | Geometric | Adaptive ratio |
| LiNeS | ✗ | ✗ | Layer weights |

Definitions, with $M_t$ models $\theta_{t,i}$ to merge at step $t$ and task vectors $\delta_{t,i} = \theta_{t,i} - \theta_{t-1}$ measured from base weights $\theta_{t-1}$ (p. 4):

- **Weight averaging** (Eq. 2): $\theta_t = \frac{1}{M_t} \sum_i \theta_{t,i}$.
- **SLERP** (spherical linear interpolation; Eq. 3), for two models with interpolation weight $\lambda$ and $\Omega_{1,2}$ the angle between $\delta_{t,1}$ and $\delta_{t,2}$:

  $$\theta_t = \theta_{t-1} + \frac{\sin (1-\lambda)\Omega_{1,2}}{\sin \Omega_{1,2}} \cdot \delta_{t,1} + \frac{\sin \lambda \Omega_{1,2}}{\sin \Omega_{1,2}} \cdot \delta_{t,2}$$

- **Task arithmetic** (Eq. 4), with a scale $\lambda$:

  $$\theta_t = \theta_{t-1} + \lambda \frac{1}{M_t} \sum_i \delta_{t,i}$$

- **TIES** (TrIm, Elect Sign & merge; name from [89], see [yadav2023ties](yadav2023ties.md)): prunes low-magnitude task-vector entries, sets each parameter's sign to that of the highest total magnitude across candidates, and applies task arithmetic only to entries with matching signs (p. 4).
- **DARE** (Drop And REscale; name from [95], see [yu2024language](yu2024language.md); Eq. 5): zeroes entries with a random mask $Z_i \sim \mathrm{Bernoulli}(p)$, then rescales: $\delta_{t,i}^{\mathrm{DARE}} = \frac{(1 - Z_i)\,\delta_{t,i}}{1 - p}$. In the experiments it is applied over TIES (p. 5).
- **Model Stock** (Eq. 6, as printed), for two fine-tuned models:

  $$\theta_t = \frac{2 \cdot \cos \Omega_{1,2}}{1 + \Omega_{1,2}} \cdot (\theta_{t,2} - \theta_{t,1}) + \left(1 - \frac{2 \cdot \cos \Omega_{1,2}}{1 + \cos \Omega_{1,2}}\right)$$

  **Our reading:** the printed equation is garbled (the first denominator lacks a $\cos$, and the second term multiplies nothing); the text says it incorporates the base weights $\theta_{t-1}$ (p. 4). Model Stock appears in no experiment figure.
- **Breadcrumbs:** zeroes the extreme left and right tails of each task vector's magnitude distribution (thresholds $\beta$, $\gamma$), then applies task arithmetic (p. 4).
- **MagMax:** for each entry, copies the largest-magnitude value across all task vectors $\{\delta_{t,i}\}$ (p. 4).
- **LiNeS** (Layer-increasing Network Scaling; Eq. 7): scales each layer's task vector by a weight that grows with depth, $\lambda^l = \alpha + \beta \frac{l-1}{L-1}$, $l \in [1, \dots, L]$, so early layers stay close to the pretrained weights (p. 4).

### The pipeline (pp. 4–5; Figure 2, p. 3)

At each task $t$:

1. **Init:** choose $\mathrm{init}_{ZS}$, $\mathrm{init}_{FT}$ or $\mathrm{init}_{EMA}$, giving $\theta_t^I$;
2. **Train:** train $\theta_t^I$ on the task data $\mathcal{D}_t$ within a set compute budget, giving the expert $\theta_t^S$;
3. **Store:** append $\theta_t^S$ to the storage $\mathcal{S}$;
4. **Deploy:** choose $\mathrm{deploy}_{FT}$, $\mathrm{deploy}_{EMA}$ or $\mathrm{deploy}_{ALL}$, giving $\theta_t^O = \mathrm{deploy}(\mathcal{S})$;
5. **Eval:** evaluate $\theta_t^O$.

Known approaches as special cases (p. 5):

- $(\mathrm{init}_{ZS}, \mathrm{deploy}_{FT}, f_{\mathrm{merge}}^{WA})$ "simply recovers offline merging through weight averaging over experts models derived from original base weights $\theta_0$" (as printed; **our reading:** with $\mathrm{deploy}_{FT}$ nothing is merged, so $\mathrm{deploy}_{ALL}$ was probably meant, as in Sec. 4.2, p. 5);
- $(\mathrm{init}_{FT}, \mathrm{deploy}_{EMA}, f_{\mathrm{merge}}^{WA})$ recovers the exponential moving average approaches of [68], [76].

**Offline merging** in the experiments is $(\mathrm{init}_{ZS}, \mathrm{deploy}_{ALL}, f_{\mathrm{merge}})$, which always fine-tunes $\theta_0$ (p. 5).

**Checkpoint storage** (p. 5): every expert $\theta_t^S$ is stored; merged initializations and deployed models are not, since they can be recovered from the experts.

### Recency-biased weighting (Sec. 4.3, p. 6; Appendix D, pp. 15–17)

To adapt offline merging to time, the experts are weighted non-uniformly, larger weights for recent ones (p. 6). Appendix D lists 8 schemes (p. 16; the main text names logarithmic, quadratic, exponential and cubic, p. 6). With $n$ checkpoints, the weight of checkpoint $i$ is $g(i) / \sum_j g(j)$ (Listing 1, p. 16), where $g(i)$ is:

| Scheme | $g(i)$, $i = 1, \dots, n$ |
|---|---|
| linear | `np.linspace(1, n, n)` |
| sqrt | $\sqrt{i}$ |
| quadratic | $i^2$ |
| cubic | $i^3$ |
| fifth power | $i^5$ |
| tenth power | $i^{10}$ |
| exponential (base 2) | $2^{i}$, for $i = 0, \dots, n-1$ |
| logarithmic | $\log(i + 1)$ |

The reversed schemes (larger weights for older checkpoints) are also tried (Appendix D.2, p. 17).

### Best-in-TIME (pp. 7–8)

Best-in-TIME is $\mathrm{init}_{EMA}$ with $\mathrm{deploy}_{EMA}$, with weight averaging as the merge (p. 7). Its only hyperparameter is the interpolation weight $w$; "Higher values of $w$ put greater emphasis on accumulation" (p. 8). Figure 2's pseudo-code shows `'type': 'interpolation'` with `'weight_coeffs': [0.5] * t` (p. 3).

**Our reading:** with two inputs, Eq. 1 with weight averaging is $\theta_{t'}^{\mathrm{EMA}} = (1 - w)\,\theta_{t'-1}^{\mathrm{EMA}} + w\,\theta_{t'-1}^S$, $w$ on the new expert; the paper doesn't write this formula, nor the $w$ values used.

## Experimental setup

**Benchmark: FoMo-in-Flux,** a continual multimodal pretraining benchmark (the paper does not expand the name; p. 5, from Roth et al. [68], "A practitioner's guide to continual multimodal pretraining", arXiv 2408.14471):

- 63 datasets: 41 adaptation datasets and 22 separate evaluation datasets, with visual and semantic distribution shifts and compute constraints per task (pp. 2, 5);
- **main text:** the *random* data stream, which mixes concepts from different datasets into a coherent set of tasks (p. 14);
- **Appendix B:** the *dataset-incremental* stream, one dataset per task, closer to the standard merging literature (p. 14);
- $T = 20$ tasks by default; also $T \in \{50, 100\}$ (p. 5).

**Model and training** (p. 5):

- ViT-B/16 (Vision Transformer) CLIP, pretrained on LAION-2B (an open web-scale image-text dataset released by the non-profit LAION; cited as [70], the LAION-5B paper), fine-tuned with the standard CLIP objective;
- a fixed number of training steps per task, from the DataComp-Small budget of $1.8 \times 10^9$ GFLOPS (billions of floating-point operations), split equally across the 20 tasks;
- unrestricted access at each step to a pretraining data pool $\mathcal{P}$: a 2M random subset of LAION-400M;
- cosine-decay learning-rate schedule with 10% linear warmup, AdamW (Adam with decoupled weight decay), batch size 512, gradient norm clipping at 1;
- the learning-rate value is not stated in the paper.

**Compute** (p. 5): PyTorch, a cluster of NVIDIA A100/H100 GPUs (graphics processing units). Training times are not reported.

**Metrics** (p. 5, following [68]):

- **Knowledge accumulation** $\mathcal{A}_{KA}$: average accuracy (or recall@5 for retrieval) across all 41 adaptation datasets;
- **Zero-shot retention** $\mathcal{A}_{ZS}$: zero-shot accuracy or recall@5 on the 22 held-out evaluation datasets;
- their geometric mean $\sqrt{\mathcal{A}_{ZS} \times \mathcal{A}_{KA}}$ as the combined measure (p. 14).

**Reference points** (pp. 6, 14):

- **replay:** a continual fine-tuning baseline that "replays on both pretraining and previous task data" (p. 6), training the base model sequentially (Figure 3 caption, p. 5);
- **zero-shot** $\theta_0$: the lower bound (gray star in the plots);
- **multitask:** joint training on all tasks at once, the upper bound (orange star).

**Hyperparameter sweeps** (Appendix F, p. 18), for each technique, in Figures 3, 4 and 6:

| Technique | Swept |
|---|---|
| Weight averaging | coefficient fixed at $1/N$ ($N$ checkpoints) for offline merging |
| SLERP | weight $\in \{0.1, 0.3, 0.5, 0.7, 0.9\}$ (merges only two checkpoints at a time) |
| Task arithmetic | scaling factor $\in \{0.1, 0.2, \dots, 1.0\}$ |
| TIES, DARE-TIES, Breadcrumbs-TIES | scaling factor $\in \{0.1, \dots, 1.0\}$ and pruning fraction $\in \{0.1, \dots, 1.0\}$ |
| MagMax | scaling factor $\in \{0.2, 0.4, 0.8, 1.0\}$ |
| LiNeS-TIES | $\alpha = 0.5$; $\beta \in \{0.2, 0.5, 0.8\}$, pruning fraction $\in \{0.2, 0.5, 0.8\}$ |

The plots draw the best setting in dark colors and the suboptimal ones in lighter colors (p. 14). The paper doesn't say on which data the best setting is chosen.

## Results

### Offline merging fails over time (Sec. 4.2, p. 5–6; Figure 3, p. 5)

- With $(\mathrm{init}_{ZS}, \mathrm{deploy}_{ALL})$, all techniques trace similar trajectories and reach similar final performance; none acquires new knowledge consistently, and all fall below replay (p. 6).
- Plain task arithmetic "starts to deviate after a few update steps", which TIES, DARE or LiNeS fix (p. 6).
- **Our reading** of Figure 3 at task 20: $\mathcal{A}_{KA}$ about 41 for the best offline methods, about 54 for replay, about 6 for task arithmetic, against about 39 zero-shot and about 60 multitask; $\mathcal{A}_{ZS}$ about 70 for the best offline methods, about 10 for task arithmetic, about 65 for replay.
- The same holds on the dataset-incremental stream (Figure 8, p. 14).

### Replay and recency weighting help offline merging (Sec. 4.3, p. 6; Figure 4)

Final values as printed, called "overall performance" (p. 6; **our reading:** they match the geometric-mean panel, right of Figure 4, at task 20):

| Method | Value (%) |
|---|---|
| best offline merge | 54.6 |
| best offline merge + replay | 58.2 |
| best offline merge + replay + recency weighting | 58.9 |
| replay (continual fine-tuning) | 59.1 |

- Reversed weighting (older checkpoints weigh more) is worse than recency weighting, but still better than offline merging without replay (Appendix D.2, p. 17); Figure 12's caption adds that "it performs worse than the offline merging with replay methods" (p. 17).

### Initialization and deployment (Sec. 4.4, p. 7; Figure 5)

- All valid combinations of the three initialization and three deployment protocols were tried; incompatible pairs were discarded, "such as $\mathrm{init}_{ZS}$ with $\mathrm{deploy}_{FT}$", leaving eight variants, all with weight averaging (p. 7).
- Initialization and deployment "largely" determine performance; $\mathrm{init}_{EMA}$ with $\mathrm{deploy}_{EMA}$ stands out consistently (p. 7).
- Figure 5's legend has nine combinations besides replay (ft-all, all-ft, ema-ft, ft-ema, ema-all, all-ema, all-all, zs-ema, best-in-time), using an "all" initialization that the text doesn't define; **our reading:** the first label is the initialization, the second the deployment.
- **Our reading** of Figure 5 at task 20: geometric mean about 61 for Best-in-TIME, about 62.5 for multitask, about 58–60.5 for the others; $\mathcal{A}_{ZS}$ highest for zs-ema (about 71.5) and lowest for replay (about 64.5).

### The merging technique matters little (Sec. 4.5, pp. 7–8; Figure 6)

- With Best-in-TIME's initialization and deployment, the techniques "perform very similarly"; their $\mathcal{A}_{KA}$ lies within one standard deviation across runs (p. 7). Retention shows higher variance (p. 8).
- The text says 7 techniques were tested (p. 7); Figure 6's legend lists 8 (SLERP, averaging, task arithmetic, MagMax, TIES, DARE-TIES, Breadcrumbs-TIES, LiNeS-TIES).
- **Variance** (Appendix E, p. 18; Figure 13): three runs of Best-in-TIME; the standard deviation of the geometric mean at the last task is 0.96, and the best results of the different techniques fall within it.

### Scaling (Sec. 4.6, p. 8; Figure 7)

- **Model size:** ViT-S/16 (62.3M parameters), B/16 (149.6M), L/14 (427.6M), g/14 (1.37B), comparing sequential fine-tuning (circles) with Best-in-TIME (squares) (p. 8).
  - Best-in-TIME scales well with model size, and its advantage over sequential fine-tuning grows with scale (p. 8);
  - for ViT-g/14, Best-in-TIME "vastly outperforms or matches sequential fine-tuning and the multitask target in knowledge retention and positive backward transfer" (p. 8).
- **Compute** (ViT-B/16): with more update steps per task, Best-in-TIME approaches the multitask upper bound (p. 8).
  - For each budget there is a clear optimal $w$; higher $w$ reaches good trade-offs at lower budgets, while larger budgets favor less aggressive merging (p. 8).
- **Number of tasks:** at $T = 50$ and $100$, other combinations are "initially competitive" but drop near the end, while Best-in-TIME improves monotonically (p. 8).

### Longer sequences, in the appendix (Appendix C, p. 15; Figures 10–11, pp. 15–16)

- $T = 50$: Best-in-TIME still gives the best balance, but zs-ema has a large initial advantage (p. 15).
- $T = 100$: this advantage is maintained, "establishing the zero-shot initialization approach as the best-performing method"; the double-EMA variant beats it in accumulation but falls to third place on the combined measure (p. 15).
- The $w$ tuned for 20 tasks is reused, "which may no longer be ideal for longer horizons" (p. 15).
- **Discrepancy in the paper:** Figure 11's caption (p. 16) and Sec. 4.6 (p. 8) say Best-in-TIME remains the best at 100 tasks; the text of Appendix C (p. 15) says the zero-shot initialization is the best-performing. **Our reading** of Figure 11's right panel: the best-in-time curve ends highest (about 59.5), zs-ema just below (about 58).

## Assumptions and limitations

From the paper:

- All experiments use CLIP models on one benchmark (FoMo-in-Flux), image classification and retrieval (pp. 5, 14).
- Every expert is stored, so all strategies can be computed at every step (p. 5).
- Replay and every training step have unrestricted access to a 2M-sample pretraining pool (p. 5).
- The interpolation weight $w$ of Best-in-TIME is tuned per compute budget (p. 8) and reused across horizons without retuning (p. 15).
- The paper names no limitations section.

**Our reading:**

- **Variance is reported only for Best-in-TIME** (three runs, p. 18); the run count of the other configurations is not stated, so differences between combinations below about 1 point of geometric mean (the standard deviation of 0.96) can't be told from noise.
- **No compute or memory costs** of the methods are reported: neither training time nor the storage of all experts.
- **The selection of the best hyperparameters** (dark curves) is not described: if chosen on the evaluation metrics themselves, the offline methods' best curves are optimistic.
- **Task arithmetic is defined with a mean** ($\lambda / M_t$ times the sum, Eq. 4), not the sum of the original task arithmetic; its scaling factor is swept only up to 1.0 (p. 18).
- **$\mathcal{A}_{KA}$ averages over all 41 adaptation datasets** at every step (p. 5), including those not yet trained on; so it measures accumulation, not accuracy on the tasks seen so far.
- **Insight [D]** says temporal merging "even outperform[s] the multitask model" (p. 2), while Sec. 4.6 claims it only for ViT-g/14 and "outperforms or matches" (p. 8), and the compute experiment shows it approaching, not exceeding, the multitask bound (p. 8).
- Nothing on regression, forecasting, anomaly detection or time series.

## Relevance to this thesis

**Our reading:**

- **The three axes map onto the thesis's update methods** ([update methods](../method/update-methods.md)):

  | TIME choice | Thesis counterpart |
  |---|---|
  | $\mathrm{init}_{ZS}$ | task arithmetic: every task vector is measured from the original model |
  | $\mathrm{init}_{FT}$ | sequential fine-tuning (and experience replay) |
  | $\mathrm{init}_{EMA}$ | none: the thesis never fine-tunes from a merge |
  | $\mathrm{deploy}_{ALL}$ | standard task arithmetic over all task vectors, or the running merge |
  | $\mathrm{deploy}_{FT}$ | with $\mathrm{init}_{FT}$: sequential fine-tuning; with $\mathrm{init}_{ZS}$: the newest task vector alone |
  | $\mathrm{deploy}_{EMA}$ | a recency-weighted merge; closest to weighting recent task vectors more in [only recent data kept](../method/scenarios.md#only-recent-data-kept) |
  | merging technique | the forms of task arithmetic: TIES, DARE, TSV (Task Singular Vectors), OPCM (Orthogonal Projection-based Continual Merging), the coefficient of BECAME (Bayesian continual learning with adaptive model merging) |
  | replay baseline | experience replay |
  | multitask | joint training |

- **The thesis's standard task arithmetic is the paper's offline merging** $(\mathrm{init}_{ZS}, \mathrm{deploy}_{ALL})$, which fails to accumulate knowledge in their setting (Figure 3, p. 5). It is the main warning for the thesis's main method, with two differences:
  - their tasks are different concepts or datasets; ours are successive data dumps of the same signals, closer to repeated fine-tuning on one task;
  - the thesis tunes one weight per task vector on held-out data; the paper sweeps one scaling factor for all.
- **Recency weighting** (Sec. 4.3, Appendix D) is a cheap form the thesis can try without new machinery: the weights $g(i) / \sum_j g(j)$ of Listing 1 (p. 16) as fixed task-vector weights, against the tuned ones. Not in the current forms list.
- **$\mathrm{init}_{ZS}$ with $\mathrm{deploy}_{FT}$** is called incompatible here (p. 7), yet it is the thesis's recency baseline ("newest task vector alone"): it is meaningful for us because a data dump of the same plant is a fair stand-in for the present.
- **Best-in-TIME** (fine-tune from the EMA of past experts, deploy the EMA) is a method the thesis does not compare. It breaks the thesis's rule that every task vector is measured from the same original model, so its experts can't be removed or reweighted afterwards (unlike [a faulty data dump](../method/scenarios.md#a-faulty-data-dump)); and when not even task vectors can be kept ([no old data kept](../method/scenarios.md#no-old-data-kept)), it needs only the running EMA, like the running merge. Whether to add it is a decision for the method docs.
- **Finding [B]** (the technique matters less than initialization and deployment) predicts that the thesis's comparison of task-arithmetic forms will show small differences; the thesis's two-step comparison of forms is still the right test, since the paper measured it only with CLIP at 20+ tasks, and only under its best initialization and deployment.
- **Scale:** the benefit of merging grows with model size (Figure 7, p. 8); the thesis's time-series models are far smaller than ViT-S/16 (62.3M), so the advantage may shrink or vanish.
- **Same compute budget per task for every method** (p. 5) matches the thesis's rule of the same number of epochs per update ([scenarios](../method/scenarios.md#the-limits-in-numbers)).
- **Two metrics, accumulation and retention,** echo the thesis's two checks: performance on all data seen so far, and stability against the model before.

## Quotes worth keeping

> "most existing model merging approaches assume that all experts are available simultaneously. In reality, new tasks and domains emerge progressively over time, requiring strategies to integrate the knowledge of expert models as they become available: a process we call temporal model merging." (p. 1)

> "Choosing sophisticated merging techniques beyond simple weighted averaging provides at best marginal benefits for temporal model merging, especially for long task sequences" (p. 2)

> "Offline merging with *any* technique yields similar results, failing to add new knowledge over time." (p. 6)

> "The EMA strategy for initialization and deployment consistently performs the best." (p. 7)

> "Overall, our results suggest that for temporal model merging, the specific merging technique used is much less important than selecting the best initialization and deployment strategies." (p. 8)

> "In this exploration we re-use the optimal interpolation weight from the 20 task scenario, which may no longer be ideal for longer horizons" (p. 15)
