# yadav2023ties — TIES-Merging: Resolving Interference When Merging Models

- **Status:** verified (2026-12-15)
- **Reference:** Yadav, Tam, Choshen, Raffel, Bansal; NeurIPS 2023; arXiv 2306.01708 ([references.bib](references.bib))
- **Version read:** arXiv v2 (27 Oct 2023, p. 1 margin), 23 pages: main text pp. 1–10, acknowledgements and references pp. 11–16, appendix pp. 17–23
- **Read:** main text in full (pp. 1–10); appendix A–C in full (pp. 17–23). Not read: the reference list (pp. 11–16; only p. 11 opened)
- **Code:** <https://github.com/prateeky2806/ties-merging> (p. 1, footnote 1)

## In one paragraph

Merging several fine-tuned models by adding or averaging their task vectors loses information through two kinds of interference: **redundant parameters**, whose small changes dilute the large changes other models made to the same parameter, and **sign disagreement**, where models push a parameter in opposite directions (pp. 1–2).

TIES-Merging (TrIm, Elect Sign & Merge) merges in three steps, "three novel steps when merging models" (p. 1, p. 5):

1. **trim** each task vector to its top-$k\%$ entries by magnitude;
2. **elect** one sign per parameter, the one with the larger total magnitude; and
3. **disjoint merge:** average, per parameter, only the trimmed values that agree with the elected sign.

Across PEFT (parameter-efficient fine-tuning) and full fine-tuning, language models (T5, Text-to-Text Transfer Transformer, and T0-3B, a T5 variant trained on a mixture of prompted tasks) and vision models (CLIP, Contrastive Language-Image Pre-training, with ViT, Vision Transformer, encoders), TIES-Merging beats simple averaging, Fisher merging, RegMean (merging by solving a local regression per layer) and task arithmetic in most settings (Table 1, p. 6), and degrades more slowly than task arithmetic as the number of merged tasks grows (Figure 5, p. 7; p. 8).

It still stays below multitask training: on the 11 PEFT tasks, 66.4 against 73.1 (Table 1, p. 6), a gap almost closed (72.0) when the signs come from the multitask model (Table 5, p. 9).

## Problem

**Setting** (p. 4):

- a set of tasks $\{t_1, \dots, t_n\}$ and a pre-trained model (e.g. T5 or ViT);
- each task gets a model fine-tuned from it, either fully or with a PEFT method; the trainable parameters are $\theta$, their initialization $\theta_{\text{init}}$, their fine-tuned values $\theta_{\text{ft}}$;
- the goal: merge the fine-tuned weights into one multitask model good on both in-domain and out-of-domain data (p. 4), "without performing additional training" (p. 1).

**Why plain merging falls short** (pp. 2, 4–5):

- **Redundant parameters:** many parameters change during fine-tuning but have little effect on performance (p. 2, citing pruning work).
  - When a parameter is influential for one model and redundant for the others, averaging lets the redundant values obscure the influential one (p. 2).
  - Evidence: keeping only the top-20% of each task vector by magnitude, and resetting the rest to 0, gives results comparable to keeping all of it, averaged over 11 tasks (Figure 3, p. 4).
- **Sign disagreement:** a parameter can be positive in some task vectors and negative in others, and averaging then hurts both tasks (p. 2).
  - After trimming to the top 20%, the fraction of parameters with a sign conflict grows with the number of models merged, from 2 to 11 (Figure 4, p. 4; **our reading** of the plot: about 0.02 at 2 models, about 0.29 at 11).
  - Conflicts appear "even when merging only 2 models from different tasks or when merging multiple models from the same task" (p. 5).
- In both cases, plain aggregation **shrinks** the parameter's value in the merged model (p. 2).
- The authors suggest this interference "might explain" why the gap between the merged model and multitask training grows with the number of models (p. 2).

## Method

**Task vector** (p. 4, following ilharco2023editing):

$$\tau_t = \theta_{\text{ft}}^t - \theta_{\text{init}}^t, \qquad \tau_t \in \mathbb{R}^d$$

**Sign and magnitude** (p. 5): each task vector splits element-wise into a sign vector and a magnitude vector,

$$\tau_t = \gamma_t \odot \mu_t, \qquad \gamma_t = \mathrm{sgn}(\tau_t), \qquad \mu_t = |\tau_t|$$

where $\mathrm{sgn}(x) \cdot |x| = x$ and $\mathrm{sgn}$ returns $+1$, $0$ or $-1$.

**The three steps** (Section 4.2, p. 5; Algorithm 1, p. 4). Given $n$ fine-tuned models $\{\theta_t\}_{t=1}^n$ and their task vectors $\tau_t = \theta_t - \theta_{\text{init}}$:

1. **Trim:** keep the top-$k\%$ entries of $\tau_t$ by magnitude and reset the bottom $(100 - k)\%$ to 0, giving $\hat\tau_t$ (`keep_topk_reset_rest_to_zero` in Algorithm 1). It splits as $\hat\tau_t = \hat\gamma_t \odot \hat\mu_t$.
2. **Elect:** for each parameter $p \in \{1, \dots, d\}$, the elected sign is the one with the larger total magnitude (the "total mass") across models, computed as

   $$\gamma_m^p = \mathrm{sgn}\Big(\sum_{t=1}^n \hat\tau_t^p\Big)$$

3. **Disjoint merge:** for each parameter, average only the values whose sign matches the elected one:

   $$\mathcal{A}^p = \{t \in [n] \mid \hat\gamma_t^p = \gamma_m^p\}, \qquad \tau_m^p = \frac{1}{|\mathcal{A}^p|} \sum_{t \in \mathcal{A}^p} \hat\tau_t^p$$

   "Note that the disjoint mean always ignores the zero values" (p. 5).

**Merged model** (p. 5), with a scaling hyperparameter $\lambda$ as in task arithmetic:

$$\theta_m = \theta_{\text{init}} + \lambda \, \tau_m$$

**Hyperparameters:** $k$ (the share of entries kept) and $\lambda$ (Algorithm 1 inputs, p. 4).

**Scale of $\lambda$ compared with task arithmetic** (p. 17): TIES takes the **mean** of task vectors, while task arithmetic **adds** them, so $\lambda = 1$ for TIES "is similar to using $\frac{1}{\#tasks}$ for Task Arithmetic".

**Choosing $\lambda$ and $k$:**

- **With a validation set:** the merging hyperparameters are set on it (p. 3, item (5); Table 1 "Validation" column, p. 6).
  - The paper doesn't state the $\lambda$ search range used for Table 1, nor whether $k$ is also tuned there.
- **Without a validation set,** a fixed recipe: $k = 20$ and $\lambda = 1$ (p. 6).
  - Found on the 11 PEFT models with $k \in \{10, 20, 30\}$ and $\lambda$ from 0.8 to 3.0 in steps of 0.1; the best was $k = 20$, with $\lambda = 0.9$, 1.0 and 1.1 equivalent, and 1 chosen for simplicity (C.4, p. 22).
  - Since it was found on PEFT, it is applied only to the "unseen" full fine-tuning settings, ViT and T5 (p. 6).
  - Task arithmetic without validation uses its recommended $\lambda = 0.4$ (p. 6).
- **Sensitivity to $\lambda$** (B.2, pp. 17–18; Figure 8 left and middle, p. 18), "when merging T5-base and T5-large models trained on GLUE (Similar to Table-1)" (p. 17):
  - the range swept for TIES, 0.8–1.8, "was selected based on preliminary experiments on the PEFT setting" (p. 17);
  - TIES: accuracy in a range of 68–75% across the $\lambda$ values considered;
  - task arithmetic: 55–75% (over $\lambda$ from 0.1 to about 1.0, **our reading** of the plot's axis);
  - TIES is "much less sensitive" to $\lambda$ (p. 17).
- **Sensitivity to $k$** (B.2, p. 18; Figure 8 right, T5-base, $k$ from 10 to 100 in steps of 10): performance "drops and then saturates" as $k$ grows; the authors note the curve "might change based on the distribution of the parameter values in the task vector".
  - **Our reading** of the plot: about 76 at $k = 10$, about 74.5 at $k = 20$, lowest about 72 around $k = 40$–$50$, about 73 from $k = 70$ to 100.
- **Optimal $\lambda$ per subset of tasks** (C.5, pp. 22–23), chosen on the validation set, for the experiment of Figure 5 (at most 10 subsets per number of tasks):

  | Tasks merged | TIES | Task arithmetic |
  |---|---|---|
  | 2 | 1.7, 1.9, 2, 2, 1.1, 1.5, 1.6, 1.8, 1.9, "1., 5" (as printed) | 1, 0.9, 1, 1, 0.9, 1, 0.9, 0.9, 0.9, 1 |
  | 3 | 1.2, 2, 1.5, 1.9, 1.8, 1.7, 1.4, 2, 3, 1.9 | 1, 0.7, 0.7, 1, 1, 0.9, 0.7, 0.7, 0.9, 1 |
  | 4 | 1.5, 1.3, 1.3, 1.8, 2.3, 1.7, 1.8, 1.7, 1.9, 1.5 | 0.8, 0.7, 0.7, 0.7, 0.6, 0.7, 0.7, 0.8, 0.6, 0.7 |
  | 5 | 2, 2, 2, 1.8, 1.7, 2, 1.6, 2.1, 1.6, 1.3 | 0.7, 0.8, 0.6, 0.8, 0.7, 0.6, 0.6, 0.6, 0.6, 0.7 |
  | 6 | 1.6, 1.7, 1.7, 1.2, 1.7, 1.7, 1.5 | 0.6, 0.5, 0.5, 0.5, 0.7, 0.5, 0.6 |
  | 7 | 1.7 | 0.5 |

  For simple averaging, $\lambda = 1/\#tasks$ always (p. 23).
  - **Our reading:** several TIES optima (2, 2.3, 3) lie outside the 0.8–1.8 range swept for Figure 8 (p. 17), so this experiment searched a wider range, not stated; the task-arithmetic optimum falls from about 0.9–1 at 2 tasks to 0.5 at 7, while the TIES optimum shows no clear trend.

**Baselines** (pp. 5–6):

| Method | Merged model |
|---|---|
| Simple averaging | $\theta_m = \sum_{t=1}^n \theta_t / n$ |
| Fisher merging | $\theta_m = \sum_{t=1}^n \hat F_t \theta_t / \sum_{t=1}^n \hat F_t$, with the diagonal Fisher $\hat F_t = \mathbb{E}_{x \sim D_t} \mathbb{E}_{y \sim p_{\theta_t}(y \mid x)} \nabla_{\theta_t} (\log p_{\theta_t}(y \mid x_t))^2$ |
| RegMean | per layer, $\theta_m = (\sum_{t=1}^n X_t^\top X_t)^{-1} \sum_{t=1}^n (X_t^\top X_t \theta_t)$, with $X_t$ the layer's input activations |
| Task arithmetic | $\theta_m = \theta_{\text{init}} + \lambda \sum_{t=1}^n \tau_t$ |

Also reported: the individual fine-tuned models, and a multitask model trained on the concatenation of all tasks' datasets (p. 6).

## Experimental setup

**Settings** (pp. 6–7):

- **PEFT:** (IA)³ (a PEFT method that scales the base model's activations with learned vectors) on T0-3B, 11 datasets: COPA, H-SWAG, Story Cloze (sentence completion); ANLI (three rounds, r1–r3, in Table 8, p. 19), CB, RTE (natural language inference); WSC, Winogrande (coreference); WiC (word sense disambiguation) (p. 6).
  - Prompt templates from P3 (Public Pool of Prompts); the reported score per dataset is the median over all templates (p. 6).
- **Full fine-tuning, vision:** CLIP with ViT-B/32 and ViT-L/14 visual encoders, fine-tuned on 8 tasks with the text encoder frozen: Cars, DTD, EuroSAT, GTSRB, MNIST, RESISC45, SUN397, SVHN (p. 7). The checkpoints are those released by Ilharco et al. (p. 21).
- **Full fine-tuning, language:** T5-base and T5-large on 7 tasks: QASC, WikiQA, QuaRTz (question answering), PAWS (paraphrase), Story Cloze, Winogrande, WSC (p. 7).
- **Out-of-domain:** the T5 models merged on the 7 tasks, evaluated on 6 held-out T0-mixture datasets: Cosmos QA, Social IQA, QuAIL, WiC, COPA, H-SWAG (p. 7).
- **Number of tasks:** T5-large, merging subsets of the 7 tasks; at most 10 subsets per number of tasks; accuracy normalized by each task's fine-tuned model (p. 7, C.5 p. 22).
  - p. 23 speaks of subsets "of the 8 tasks", while p. 22 says the 7 tasks of T5-large; **our reading:** 7 is consistent with the 7-task lists on p. 23 (one subset of 7, seven of 6).
- **Same-task checkpoints (model soups):** the top-10 fine-tuned BERT-base (Bidirectional Encoder Representations from Transformers) checkpoints from Hugging Face for RTE, MRPC and WNLI (from GLUE, the General Language Understanding Evaluation benchmark), with the code of Fisher merging (p. 8).
- **Merging for initialization:** `bert-base-uncased` checkpoints for 8 GLUE tasks; for each of RTE, MRPC, WNLI, the other 7 are merged and then fine-tuned on it (pp. 8–9).

**Training** (C.6, p. 23):

- T5-base and T5-large: at most 75,000 steps, effective batch size 1024, learning rate 0.0001, early stopping with patience 5, bfloat16, maximum sequence length 128.
- (IA)³ on T0-3B: effective batch size 16, evaluation batch size 32, learning rate 0.0001, early stopping patience 10.
- No learning-rate scheduler and no weight decay for any model.
- Evaluation by **rank classification:** the label strings are ranked by the model's log probabilities, and the prediction is correct if the top one is the right answer.

**Compute** (C.1, pp. 20–21): Nvidia A6000 GPUs (graphics processing units) with 48 GB; (IA)³ 1–2 hours per model, the multitask model about 24 hours on four GPUs; T5 from 15 minutes to 2 hours per task, about eight hours for the multitask model; evaluating a merge took under 2 minutes for T5 and ViT.

## Results

**Main comparison** (Table 1, p. 6). Average accuracy (%); brackets as printed (the caption doesn't define them; **our reading:** the difference from the best baseline in the same block):

| Method | Validation | (IA)³ (PEFT) | T5-Base | T5-Large | ViT-B/32 | ViT-L/14 |
|---|---|---|---|---|---|---|
| Fine-tuned | – | 71.4 | 82.8 | 88.8 | 90.5 | 94.2 |
| Multitask | – | 73.1 | 83.6 | 88.1 | 88.9 | 93.5 |
| Averaging | no | – | 65.9 | 59.6 | 65.8 | 79.6 |
| Task arithmetic | no | – | 73.2 | 73.5 | 60.4 | 83.3 |
| TIES-Merging | no | – | 69.7 [−3.2] | 74.4 [+0.9] | 72.4 [+6.6] | 86.0 [+2.7] |
| Fisher merging | yes | 62.2 | 68.9 | 64.6 | 68.3 | 82.2 |
| RegMean | yes | 58.0 | 71.2 | 73.2 | 71.8 | 83.7 |
| Task arithmetic | yes | 63.9 | 73.2 | 73.3 | 70.1 | 84.5 |
| TIES-Merging | yes | 66.4 [+2.5] | 73.9 [+0.7] | 76.9 [+3.6] | 73.6 [+1.8] | 86.0 [+1.5] |

- With validation, TIES-Merging is best in every column (Table 1, p. 6).
- Without validation, the recipe ($k = 20$, $\lambda = 1$) **loses to task arithmetic on T5-base** (69.7 vs 73.2) and wins on the other three (Table 1, p. 6).
- TIES without validation beats task arithmetic with validation by 2.3 and 1.5 points on ViT-B/32 and ViT-L/14 (p. 7), and on T5-large it "outperforms all baselines (even with a validation set) by 1.1%" (p. 7): in Table 1, +1.1 over validated task arithmetic (73.3) and +0.9 over unvalidated task arithmetic (73.5).
- Summary in the introduction: in-domain, +2.3% (NLP, natural language processing) and +1.7% (vision) over the strongest baseline on average (p. 3).
- **Discrepancies in the paper:** the per-task Table 9 (p. 20) gives task arithmetic without validation on T5-base an average of 73.9, where Table 1 gives 73.2; Table 8 (p. 19) has (IA)³ rows without validation (averaging 58, task arithmetic 59.2, TIES 64.9) that Table 1 leaves as "–"; Table 1 prints [−3.2] for TIES without validation on T5-Base, while 69.7 − 73.2 = −3.5; B.2 (p. 17) describes the T5 models of Figure 8 as "trained on GLUE (Similar to Table-1)", while Table 1's 7 T5 tasks (p. 7) are not GLUE tasks.

**(IA)³ details** (Table 8, p. 19): zero-shot 55.3; multitask trained on 32 examples per task from scratch 60.9, from the mean of the task models 65.2.

**Out-of-domain** (Table 2, p. 7). Average accuracy (%) on the 6 held-out tasks:

| Model | T5-Base | T5-Large |
|---|---|---|
| Zero-shot | 31.1 | 27.6 |
| Simple averaging | 31.7 | 30.4 |
| Fisher | 33.8 | 32.0 |
| RegMean | 34.3 | 36.0 |
| Task arithmetic | 31.9 | 32.3 |
| TIES-Merging | 35.3 [+1.0] | 40.4 [+4.4] |

Table 2 doesn't say whether these merges were tuned on validation data.

**Number of tasks** (Figure 5, p. 7; p. 8):

- All methods lose performance as more tasks are merged (p. 8).
- With 2 tasks, TIES and task arithmetic reach an average normalized accuracy close to 1; simple averaging loses about 10% (p. 8).
- Task arithmetic declines faster than TIES as tasks are added (p. 8).
- **Our reading** of the plot (T5-large): at 7 tasks, about 0.85 for TIES, 0.82 for task arithmetic, 0.68 for simple averaging. Figure 13 (p. 22) shows the same ordering for T5-base, about 0.89 vs 0.87 at 7 tasks.

**Checkpoints of the same task** (Table 3, p. 8). Accuracy (%), 10 BERT-base checkpoints per task:

| Method | RTE | MRPC | WNLI |
|---|---|---|---|
| Averaging | 59.9 | 78.2 | 56.3 |
| Fisher | 65.7 | 81.4 | 52.1 |
| Ensembling | 70.8 | 86.0 | 45.1 |
| Task arithmetic | 71.8 | 86.0 | 59.2 |
| TIES-Merging | 72.2 | 86.8 | 58.8 |

Sign conflicts exist between checkpoints of the same task too, with "a similar degree of interference" as between different tasks (B.4, p. 18; Figure 10). The authors "suspect" this is because over-parameterized models have several subnetworks that reach the same performance, which different runs update in different directions (p. 18).

**Merged model as initialization** (Table 4, p. 8). Accuracy (%) after fine-tuning on the target task, from a merge of the other 7 GLUE checkpoints:

| Init method | RTE | MRPC | WNLI |
|---|---|---|---|
| PTM (pre-trained model) init | 66.4 | 81.8 | 56.3 |
| Average | 75.8 | 86.5 | 56.3 |
| Task arithmetic | 78.3 | 86.2 | 50.7 |
| TIES-Merging | 80.1 | 88.0 | 54.9 |

**Ablation** (Table 6, p. 10). Each component removed in turn, on the validation set, T5-base full fine-tuning and (IA)³ on T0-3B:

| Method | T5-base | (IA)³ |
|---|---|---|
| TIES-Merging | 74.5 | 70.7 |
| − Trim | 73.0 | 70.6 |
| − Elect | 73.1 | 69.6 |
| − Disjoint mean | 72.6 | 67.5 |
| − Scale | 72.0 | 65.5 |

- "− Elect" keeps the disjoint mean: values of sign $+1$ and $-1$ are averaged, the trimmed zeros excluded (p. 10).
- "− Disjoint mean" trims and elects, then averages the values with the elected sign together with the 0s of the trimmed values (p. 10).
- "− Scale" uses $\lambda = 1$ (p. 10).
- Scaling and the disjoint mean matter most: −2.5 and −1.9 points on T5-base, −5.2 and −3.2 on (IA)³ (p. 10).

**Interference and parameter magnitudes** (Section 7.1, p. 9; Figure 6, p. 8; B.5, p. 19):

- With plain averaging, parameters influential for only one model end up small in the merge, because the others' small values pull them down; after trimming, the merged magnitude is about the same whether one or several models find a parameter influential (p. 9, Figure 6a, PEFT).
- Plain averaging shrinks magnitudes more where signs agree less; electing signs raises magnitudes across all levels of sign agreement (p. 9, Figure 6b).
- Doing both steps usually gives larger magnitudes, and a larger spread of them, than either step alone (B.5, p. 19, Figures 11–12).

**Signs of the top-$k\%$ parameters** (Section 7.2, p. 10; Figure 7, p. 9): flipping the sign of each top-20% or top-30% entry of a task vector with probability $p$ lowers performance monotonically with $p$; flipping the bottom 80% or 70% has little effect. Averaged over the 11 (IA)³ tasks and three runs (pp. 9–10). **Our reading** of the plot: from about 73 at $p = 0$ to about 47 at $p = 1$ for the top entries.

**Oracle signs** (Section 7.4, p. 10; Table 5, p. 9; Table 7, p. 17). Average over the 11 (IA)³ tasks, using as elected sign the sign of a multitask model's task vector, $\gamma_m = \gamma_{\text{mult}}$:

| Method | Average |
|---|---|
| Fine-tuned | 71.4 |
| Multitask | 73.1 |
| Averaging | 58.0 |
| Task vectors | 63.9 |
| TIES-Merging | 66.4 |
| TIES-Merging, signs from the multitask model (all data, from scratch) | 72.0 [+5.6] |
| TIES-Merging, signs from a multitask model trained on 32 validation examples per task, from scratch | 66.5 [+0.1] |
| TIES-Merging, signs from a multitask model trained on 32 validation examples per task, from the mean of the task models | 67.7 [+1.2] |

The few-shot model initialized from the mean improves by 3.8 and 1.3 points over task arithmetic and TIES (B.1, p. 17; the table prints +1.2). B.1 refers to "Table 5" for these rows, which are in Table 7 (p. 17).

**Sign conflict and $k$** (B.3, p. 18; Figure 9): merging 10 checkpoints of the same task, the conflict grows as more entries are kept. The text says it "reaches almost 80%", while the plotted fractions stay below about 0.37 (**our reading** of Figure 9).

## Assumptions and limitations

Stated by the authors (Appendix A, p. 17):

- a limited theoretical understanding of why and when weight interpolation works;
- merging relies on a **common initialization and architecture**;
- merging individual-task models "still lags behind the simultaneous multitask training";
- it is not clear how to select the checkpoints to merge for a given domain;
- signs from a multitask model work better than the elected ones; estimating multitask signs without a multitask model is left to future work.

Other points from the paper:

- The no-validation recipe was tuned on the PEFT setting only (p. 6, C.4 p. 22), and it underperforms task arithmetic on T5-base (Table 1, p. 6).
- The $k$ curve "might change based on the distribution of the parameter values in the task vector" (p. 18).
- The evidence that most entries are redundant (Figure 3, p. 4) is on the 11 (IA)³ PEFT models (C.3, p. 21); for full fine-tuning, no per-model trimming experiment like Figure 3 is shown; the closest is the merge-level $k$ sweep on T5-base (Figure 8 right, p. 18).
- Figure 8's caption refers to "our general response" (p. 18), a leftover from the review process.

**Our reading:**

- Trimming is defined on the whole task vector $\tau_t \in \mathbb{R}^d$ (p. 5), so the top-$k\%$ is global over all parameters; the paper doesn't say whether the official code ranks per layer or globally (not checked).
- The paper doesn't say what happens when no task vector is nonzero at a parameter ($\mathcal{A}^p$ empty, elected sign 0); $\tau_m^p = 0$ is the natural reading.
- One scaling coefficient $\lambda$ for the merged vector; no per-task weights.
- All tasks are classification or multiple choice, evaluated by accuracy; nothing on regression, forecasting, anomaly detection or time series.

## Relevance to this thesis

**Our reading:**

- **The definition we implement** for the TIES form of task arithmetic ([update methods](../method/update-methods.md)): trim each task vector to its top-$k\%$ entries, elect $\gamma_m = \mathrm{sgn}(\sum_t \hat\tau_t)$, take the disjoint mean, apply $\theta_{\text{init}} + \lambda \tau_m$.
- **$\lambda$ is on a different scale from task arithmetic's:** TIES averages, task arithmetic sums, so $\lambda \approx 1$ for TIES corresponds to $\lambda \approx 1/n$ for task arithmetic (p. 17). A shared search grid for both would be wrong; the paper's validated optima for TIES go from about 1.1 to 3, one entry illegible ("1., 5") (p. 23).
- **Our standard task arithmetic has one weight per task vector;** TIES, as published, has one $\lambda$ after the disjoint mean. Per-task weights in TIES would be our own extension, not the paper's method.
- **Our tasks are successive data dumps of the same signals,** closer to the paper's same-task checkpoints (Table 3, B.4) than to its different tasks: sign conflicts appear there too, at a similar rate (p. 18), so the elect step is not obviously useless for us.
- **The recipe without validation ($k = 20$, $\lambda = 1$)** is a natural default when the scenario has no held-out data, but it was tuned on one setting and failed on another (T5-base); it should be checked, not assumed.
- **The redundancy assumption** (most entries can be reset with little loss) was shown on large pre-trained models; our models are small, and whether their task vectors are as redundant is an open question to measure, e.g. with a $k$ sweep like Figure 8.
- **The gap to multitask training** (66.4 vs 73.1 on PEFT, Table 1) is the comparison this thesis makes against joint training; the oracle-sign result (72.0, Table 5) suggests the sign is where most of that gap lies, in their setting.

## Quotes worth keeping

> "we demonstrate that prior merging techniques inadvertently lose valuable information due to two major sources of interference: (a) interference due to redundant parameter values and (b) disagreement on the sign of a given parameter's values across models." (p. 1)

> "Notably, sign conflicts occur even when merging only 2 models from different tasks or when merging multiple models from the same task" (p. 5)

> "Note that the disjoint mean always ignores the zero values." (p. 5)

> "The recipe keeps the top-20% parameters in the task vector resetting the rest to 0 and sets λ = 1." (p. 6)

> "For TIES-MERGING, we vary around the value 1 because TIES takes the mean of task vectors, whereas task arithmetic adds up the task vectors. Hence, a value of 1 for TIES is similar to using 1/#tasks for Task Arithmetic" (p. 17)

> "merging individual-task models to create a multitask still lags behind the simultaneous multitask training." (p. 17)
