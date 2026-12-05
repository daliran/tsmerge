# zhou2021informer — Informer: Beyond Efficient Transformer for Long Sequence Time-Series Forecasting

- **Status:** verified (2026-12-04): checked against the paper by an independent agent (about 230 claims plus every table cell: 4 misstatements, 1 unsourced detail, 1 misquote, 0 wrong pages, all fixed)
- **Reference:** Zhou, Zhang, Peng, Zhang, Li, Xiong, Zhang; Proceedings of the AAAI (Association for the Advancement of Artificial Intelligence) Conference on Artificial Intelligence 35(12), 2021, pp. 11106–11115; DOI 10.1609/aaai.v35i12.17325; arXiv 2012.07436 ([references.bib](references.bib); volume, issue, pages and DOI come from Crossref, not from the arXiv PDF, which prints none of them)
- **Version read:** arXiv v3 (28 Mar 2021, stamp on p. 1), 15 pages: main text pp. 1–8, appendices A–G pp. 9–13, references pp. 13–15
- **Read:** everything: main text, appendices A–G and the reference list (skimmed). Tables 1, 2 (pp. 5–6) also read at scale 3. Figures 4, 5, 7, 8 and 9 were looked at but their curves are not transcribed
- **Code:** <https://github.com/zhouhaoyi/Informer2020> (p. 6, p. 12)
- **Data:** ETT published at <https://github.com/zhouhaoyi/ETDataset> (footnote 2, p. 5)

## In one paragraph

The paper addresses LSTF (long sequence time-series forecasting): predicting many future points, beyond the "48 points or less" of earlier work (p. 1).

It proposes **Informer**, an encoder-decoder Transformer with three changes (abstract, p. 1; contributions, p. 2):

- **ProbSparse self-attention**, where only the top-$u$ "active" queries, chosen by a cheap sparsity measurement, get full attention: $\mathcal{O}(L \log L)$ time and memory (pp. 3, 2);
- **self-attention distilling**, a convolution, ELU (exponential linear unit) and max-pooling step between encoder layers that halves the sequence at each layer (p. 4);
- a **generative style decoder** that predicts the whole output sequence in one forward pass from a start token sliced from the input, instead of step-by-step dynamic decoding (p. 4).

It also introduces the **ETT (Electricity Transformer Temperature)** datasets (ETTh1, ETTh2 hourly; ETTm1 every 15 minutes), collected by the authors over 2 years from two counties in China, with the target "oil temperature" and 6 power load features (p. 5).

On ETTh1, ETTh2, ETTm1, ECL (Electricity Consuming Load) and Weather, Informer has the most best results (the tables' "Count" row) in both univariate (32, Table 1, p. 5) and multivariate forecasting (33, Table 2, p. 6), measured by MSE (mean squared error) and MAE (mean absolute error).

## Problem

**Setting** (p. 2): rolling forecasting with a fixed-size window.

- At time $t$ the input is $\mathcal{X}^t = \{\mathbf{x}^t_1, \dots, \mathbf{x}^t_{L_x} \mid \mathbf{x}^t_i \in \mathbb{R}^{d_x}\}$ and the output is $\mathcal{Y}^t = \{\mathbf{y}^t_1, \dots, \mathbf{y}^t_{L_y} \mid \mathbf{y}^t_i \in \mathbb{R}^{d_y}\}$.
- LSTF "encourages a longer output's length $L_y$ than previous works", and the output is not limited to the univariate case ($d_y \geq 1$) (p. 2).

**Motivation** (p. 1): an LSTM (long short-term memory) network forecasting the hourly temperature of an electrical transformer station, from 12 points (0.5 days) to 480 points (20 days), degrades sharply beyond 48 points: MSE rises, inference speed drops, "and the LSTM model starts to fail" (Figure 1, p. 1).

**Three limitations of the vanilla Transformer for LSTF** (p. 2):

1. the quadratic computation of self-attention: $\mathcal{O}(L^2)$ time and memory per layer;
2. the memory bottleneck in stacking layers: $\mathcal{O}(J \cdot L^2)$ for $J$ layers;
3. the speed plunge in predicting long outputs: step-by-step dynamic decoding is "as slow as RNN-based model" (RNN, recurrent neural network).

Earlier efficient Transformers (Sparse Transformer, LogSparse Transformer, Longformer, Reformer, Linformer, Transformer-XL, Compressive Transformer) "mainly focus on limitation 1" (p. 2).

**Contributions as stated** (p. 2): Informer; ProbSparse self-attention ($\mathcal{O}(L \log L)$ time and memory); self-attention distilling (total space complexity $\mathcal{O}((2-\epsilon) L \log L)$); the generative style decoder.

## Method

Overview in Figure 2 (p. 2): the encoder receives the long input $\mathbf{X}_{\mathrm{en}}$; the decoder receives $\mathbf{X}_{\mathrm{de}} = \{\mathbf{X}_{\mathrm{token}}, \mathbf{X}_{\mathbf{0}}\}$, a start token plus zeros for the targets, and a fully connected layer gives the outputs.

### Canonical attention as a kernel smoother

Scaled dot-product attention $\mathcal{A}(\mathbf{Q}, \mathbf{K}, \mathbf{V}) = \mathrm{Softmax}(\mathbf{Q}\mathbf{K}^\top / \sqrt{d})\mathbf{V}$, with $\mathbf{Q} \in \mathbb{R}^{L_Q \times d}$, $\mathbf{K} \in \mathbb{R}^{L_K \times d}$, $\mathbf{V} \in \mathbb{R}^{L_V \times d}$ (p. 3).

For the $i$-th query (Equation 1, p. 3):

$$\mathcal{A}(\mathbf{q}_i, \mathbf{K}, \mathbf{V}) = \sum_j \frac{k(\mathbf{q}_i, \mathbf{k}_j)}{\sum_l k(\mathbf{q}_i, \mathbf{k}_l)} \mathbf{v}_j = \mathbb{E}_{p(\mathbf{k}_j \mid \mathbf{q}_i)}[\mathbf{v}_j]$$

with $k(\mathbf{q}_i, \mathbf{k}_j) = \exp(\mathbf{q}_i \mathbf{k}_j^\top / \sqrt{d})$; this costs $\mathcal{O}(L_Q L_K)$ memory (p. 3).

The learned attention of a canonical Transformer on ETTh1 forms "a long tail distribution": a few dot-product pairs carry most of the attention (p. 3; Appendix C and Figure 7, p. 10: heads 1 and 7 of layer 1 of a 4-layer Transformer).

### Query sparsity measurement

If $p(\mathbf{k}_j \mid \mathbf{q}_i)$ is close to the uniform $q(\mathbf{k}_j \mid \mathbf{q}_i) = 1/L_K$, the query's output is a trivial sum of values (p. 3).

The "likeness" is measured with the KL (Kullback-Leibler) divergence (p. 3):

$$KL(q \| p) = \ln \sum_{l=1}^{L_K} e^{\mathbf{q}_i \mathbf{k}_l^\top / \sqrt{d}} - \frac{1}{L_K} \sum_{j=1}^{L_K} \mathbf{q}_i \mathbf{k}_j^\top / \sqrt{d} - \ln L_K$$

Dropping the constant gives the sparsity measurement (Equation 2, p. 3):

$$M(\mathbf{q}_i, \mathbf{K}) = \ln \sum_{j=1}^{L_K} e^{\frac{\mathbf{q}_i \mathbf{k}_j^\top}{\sqrt{d}}} - \frac{1}{L_K} \sum_{j=1}^{L_K} \frac{\mathbf{q}_i \mathbf{k}_j^\top}{\sqrt{d}}$$

The first term is the LSE (log-sum-exp) over all keys, the second their arithmetic mean; a larger $M$ means a more "diverse" attention distribution (p. 3).

**Lemma 1** (p. 3; proof in Appendix D.1, p. 10): for each query $\mathbf{q}_i \in \mathbb{R}^d$ and $\mathbf{k}_j \in \mathbb{R}^d$ in the key set $\mathbf{K}$,

$$\ln L_K \leq M(\mathbf{q}_i, \mathbf{K}) \leq \max_j \{\mathbf{q}_i \mathbf{k}_j^\top / \sqrt{d}\} - \frac{1}{L_K} \sum_{j=1}^{L_K} \{\mathbf{q}_i \mathbf{k}_j^\top / \sqrt{d}\} + \ln L_K$$

which also holds when $\mathbf{q}_i \in \mathbf{K}$.

From it, the **max-mean measurement** used in practice (Equation 4, p. 3):

$$\overline{M}(\mathbf{q}_i, \mathbf{K}) = \max_j \left\{\frac{\mathbf{q}_i \mathbf{k}_j^\top}{\sqrt{d}}\right\} - \frac{1}{L_K} \sum_{j=1}^{L_K} \frac{\mathbf{q}_i \mathbf{k}_j^\top}{\sqrt{d}}$$

Proposition 1 (p. 10; proof pp. 10–12) argues that, with keys drawn from $\mathcal{N}(\mu, \Sigma)$ and two queries whose $M$ lies in an interval $[M_m, M_m - \kappa)$ near the top, if $\overline{M}(\mathbf{q}_1, \mathbf{K}) > \overline{M}(\mathbf{q}_2, \mathbf{K})$ and $\mathrm{Var}(\mathbf{q}\mathbf{k}_1) > \mathrm{Var}(\mathbf{q}\mathbf{k}_2)$, "we have high probability that" $M(\mathbf{q}_1, \mathbf{K}) > M(\mathbf{q}_2, \mathbf{K})$; the proof adds that "Typically the condition 2 can be relaxed" (p. 12). **Our reading:** the proof is an approximation argument (sums of lognormals), not a tight bound; we don't need it.

### ProbSparse self-attention

Each key attends only to the $u$ dominant queries (Equation 3, p. 3):

$$\mathcal{A}(\mathbf{Q}, \mathbf{K}, \mathbf{V}) = \mathrm{Softmax}\left(\frac{\overline{\mathbf{Q}} \mathbf{K}^\top}{\sqrt{d}}\right) \mathbf{V}$$

- $\overline{\mathbf{Q}}$ is a sparse matrix of the same size as $\mathbf{q}$ holding only the top-$u$ queries under $M(\mathbf{q}, \mathbf{K})$ (p. 3).
- $u = c \cdot \ln L_Q$, with a constant sampling factor $c$ (p. 3); $c = 5$ "in practice" (p. 7).
- To avoid computing all $L_Q L_K$ pairs, $U = L_K \ln L_Q$ dot-product pairs are sampled at random to compute $\overline{M}$ ("filling other pairs with zero"), and the top-$u$ queries are taken from them (p. 3).
- With $L_Q = L_K = L$, time and space complexity are $\mathcal{O}(L \ln L)$ (p. 3).
- Different heads get different sparse query-key pairs (p. 3).

**Algorithm 1** (p. 12), inputs $\mathbf{Q} \in \mathbb{R}^{m \times d}$, $\mathbf{K}, \mathbf{V} \in \mathbb{R}^{n \times d}$:

1. set $u = c \ln m$ and $U = m \ln n$;
2. randomly select $U$ dot-product pairs from $\mathbf{K}$ as $\bar{\mathbf{K}}$;
3. sample score $\bar{\mathbf{S}} = \mathbf{Q}\bar{\mathbf{K}}^\top$;
4. $M = \max(\bar{\mathbf{S}}) - \mathrm{mean}(\bar{\mathbf{S}})$ by row;
5. top-$u$ queries under $M$ as $\bar{\mathbf{Q}}$;
6. $\mathbf{S}_1 = \mathrm{softmax}(\bar{\mathbf{Q}}\mathbf{K}^\top / \sqrt{d}) \cdot \mathbf{V}$;
7. $\mathbf{S}_0 = \mathrm{mean}(\mathbf{V})$;
8. $\mathbf{S} = \{\mathbf{S}_1, \mathbf{S}_0\}$ by their original rows.

The masked (decoder) version applies the positional mask at step 6 and uses $\mathrm{cumsum}(\cdot)$ (printed "cmusum") in place of $\mathrm{mean}(\cdot)$ at step 7; "we can use sum(·) as the simpler implement of mean(·)" (p. 12).

**Our reading:** the non-selected ("lazy") queries output the mean of $\mathbf{V}$ (step 7); the main text doesn't say this. Algorithm 1 writes $U = m \ln n$ while the text writes $U = L_K \ln L_Q$ (p. 3), which swap the roles of $m = L_Q$ and $n = L_K$; with $L_Q = L_K$ they coincide.

### Encoder with self-attention distilling

After the input representation the input is $\mathbf{X}^t_{\mathrm{en}} \in \mathbb{R}^{L_x \times d_{\mathrm{model}}}$ (p. 4). Between layers (Equation 5, p. 4):

$$\mathbf{X}^t_{j+1} = \mathrm{MaxPool}\left(\mathrm{ELU}\left(\mathrm{Conv1d}([\mathbf{X}^t_j]_{\mathrm{AB}})\right)\right)$$

- $[\cdot]_{\mathrm{AB}}$ is the attention block (multi-head ProbSparse self-attention and the essential operations); Conv1d has kernel width 3 on the time dimension; the max-pooling has stride 2 and halves $\mathbf{X}^t$ after each layer (p. 4).
- Total memory: $\mathcal{O}((2-\epsilon) L \log L)$, $\epsilon$ small (p. 4).
- **Stack replicas:** replicas of the main stack take halved inputs and have one distilling layer less each, "like a pyramid", so output dimensions align; all stacks' outputs are concatenated as the encoder's hidden representation (p. 4; Figure 3, p. 4).
- The configuration used: "a 3-layer stack and a 1-layer stack (1/4 input) in the encoder" (p. 5); "joining L and L/4" was the most robust in Figure 4(c) (p. 7).

### Generative style decoder

A standard decoder of two identical multi-head attention layers (p. 4), fed with (Equation 6, p. 4):

$$\mathbf{X}^t_{\mathrm{de}} = \mathrm{Concat}(\mathbf{X}^t_{\mathrm{token}}, \mathbf{X}^t_{\mathbf{0}}) \in \mathbb{R}^{(L_{\mathrm{token}} + L_y) \times d_{\mathrm{model}}}$$

- $\mathbf{X}^t_{\mathrm{token}} \in \mathbb{R}^{L_{\mathrm{token}} \times d_{\mathrm{model}}}$ is the start token, an $L_{\mathrm{token}}$-long sequence sampled from the input, "such as an earlier slice before the output sequence" (p. 4);
- $\mathbf{X}^t_{\mathbf{0}} \in \mathbb{R}^{L_y \times d_{\mathrm{model}}}$ is a placeholder for the targets (scalar set to 0) that carries the target's time stamps (p. 4);
- masked multi-head ProbSparse self-attention (masked dot-products set to $-\infty$) stops positions attending to later ones (p. 4);
- a fully connected layer gives the output, of size $d_y$ (univariate or multivariate) (p. 4);
- example: to predict 168 points (a 7-day temperature forecast), the known 5 days before the target are the start token, $\mathbf{X}_{\mathrm{de}} = \{\mathbf{X}_{5d}, \mathbf{X}_{\mathbf{0}}\}$ (p. 4);
- the start token must be shorter than the encoder input, since it is cut from it (p. 13).

**Loss:** MSE on the predictions with respect to the target sequences, back-propagated through the whole model (p. 4).

### Input representation (Appendix B, pp. 9–10)

Three summed parts (Figure 6, p. 10): a scalar projection, a local time stamp (position) and global time stamps (minutes, hours, week, month, holiday, etc.).

Fixed position embedding (Equation 7, p. 9):

$$\mathrm{PE}_{(pos, 2j)} = \sin\left(pos / (2L_x)^{2j/d_{\mathrm{model}}}\right), \quad \mathrm{PE}_{(pos, 2j+1)} = \cos\left(pos / (2L_x)^{2j/d_{\mathrm{model}}}\right)$$

with $j \in \{1, \dots, \lfloor d_{\mathrm{model}}/2 \rfloor\}$ (p. 9).

- Each global time stamp has a learnable stamp embedding $\mathrm{SE}_{(pos)}$ with a limited vocabulary "up to 60, namely taking minutes as the finest granularity" (p. 9).
- The scalar context $\mathbf{x}^t_i$ is projected to a $d_{\mathrm{model}}$-dim vector $\mathbf{u}^t_i$ by 1-D convolution (kernel width 3, stride 1) (p. 10).

Feeding vector (Equation 8, p. 10):

$$\mathcal{X}^t_{\mathrm{feed}[i]} = \alpha \mathbf{u}^t_i + \mathrm{PE}_{(L_x \times (t-1) + i)} + \sum_p [\mathrm{SE}_{(L_x \times (t-1) + i)}]_p$$

with $i \in \{1, \dots, L_x\}$, $p$ the types of global time stamps, and $\alpha$ balancing scalar projection and embeddings; $\alpha = 1$ is recommended "if the sequence input has been normalized" (p. 10).

### Network details (Table 7, p. 12)

| Part | Layer | Setting |
|---|---|---|
| Encoder ($N = 4$) | Inputs | 1x3 Conv1d; Embedding ($d = 512$) |
| | ProbSparse self-attention block | Multi-head ProbSparse attention ($h = 16$, $d = 32$); Add, LayerNorm, Dropout ($p = 0.1$); Pos-wise FFN ($d_{\mathrm{inner}} = 2048$), GELU; Add, LayerNorm, Dropout ($p = 0.1$) |
| | Distilling | 1x3 conv1d, ELU; Max pooling (stride = 2) |
| Decoder ($N = 2$) | Inputs | 1x3 Conv1d; Embedding ($d = 512$) |
| | Masked PSB | add Mask on Attention Block |
| | Self-attention block | Multi-head Attention ($h = 8$, $d = 64$); Add, LayerNorm, Dropout ($p = 0.1$); Pos-wise FFN ($d_{\mathrm{inner}} = 2048$), GELU; Add, LayerNorm, Dropout ($p = 0.1$) |
| Final | Outputs | FCN ($d = d_{\mathrm{out}}$) |

FFN is the position-wise feed-forward network, GELU the Gaussian error linear unit activation and LayerNorm layer normalization; "PSB" and "FCN" aren't expanded in the paper (from context, the ProbSparse self-attention block and a fully connected layer, p. 2).

**Our reading:** Table 7 gives $N = 4$ encoder layers, while p. 5 says "a 3-layer stack and a 1-layer stack (1/4 input)"; the two may count the same thing differently (3 + 1 stacks = 4), but the paper doesn't say.

### Complexity (Table 4, p. 7)

| Methods | Training time | Training memory | Testing steps |
|---|---|---|---|
| Informer | $\mathcal{O}(L \log L)$ | $\mathcal{O}(L \log L)$ | 1 |
| Transformer | $\mathcal{O}(L^2)$ | $\mathcal{O}(L^2)$ | $L$ |
| LogTrans | $\mathcal{O}(L \log L)$ | $\mathcal{O}(L^2)$ | 1⋆ |
| Reformer | $\mathcal{O}(L \log L)$ | $\mathcal{O}(L \log L)$ | $L$ |
| LSTM | $\mathcal{O}(L)$ | $\mathcal{O}(L)$ | $L$ |

Notes: "The LSTnet is hard to present in a closed form"; "⋆ denotes applying our proposed decoder" (Table 4, p. 7).

## Datasets

The paper says "four datasets, including 2 collected real-world datasets for LSTF and 2 public benchmark datasets" (p. 5). The tables have five cases: ETTh1, ETTh2, ETTm1, Weather, ECL (Tables 1–2, pp. 5–6).

**Our reading:** which two are "collected" is not said; ETT is the only one the authors say they collected (p. 5), ECL and Weather were "acquired" from public sites (footnotes 3–4, p. 5).

**There is no dataset table** in the paper: everything below is from the dataset paragraphs (p. 5), the experimental details (pp. 5–6) and Appendix E (pp. 12–13).

### ETT (Electricity Transformer Temperature)

Everything the paper says about it:

- **What:** "The ETT is a crucial indicator in the electric power long-term deployment" (p. 5).
- **Where and how long:** "We collected 2-year data from two separated counties in China" (p. 5).
- **Variants and sampling:** "we create separate datasets as {ETTh1, ETTh2} for 1-hour-level and ETTm1 for 15-minute-level" (p. 5), "to explore the granularity on the LSTF problem".
- **Variables:** "Each data point consists of the target value ”oil temperature” and 6 power load features" (p. 5), so 7 variables.
- **Split:** "The train/val/test is 12/4/4 months" (p. 5).
- **Availability:** "We collected the ETT dataset and published it at https://github.com/zhouhaoyi/ETDataset" (footnote 2, p. 5).
- **Introduction example:** Figure 1 uses "hourly temperature of an electrical transformer station" (p. 1). **Our reading:** probably ETT, but the paper doesn't name the dataset there.

**What the paper does NOT state about ETT** (checked on all 15 pages):

- the dates (start and end) of the recording;
- which county gives ETTh1 and which ETTh2, or which county ETTm1 comes from;
- the names or meaning of the 6 power load features;
- the number of time steps in each dataset;
- whether ETTh is derived from ETTm (e.g. by aggregation) or recorded separately;
- missing values, cleaning or other preprocessing beyond standardization;
- any license;
- **ETTm2:** never mentioned. Only ETTm1 appears (pp. 5–7, 13); "ETTm" without a number is used for the minute-level data in the horizon list (p. 6), the hyperparameter ranges (pp. 12–13) and Figure 9's caption (p. 13), whose legend reads "ETTm1 GroundTruth".

**Our reading:** 12 + 4 + 4 = 20 months, so the split uses 20 of the 24 months; the paper doesn't say what happens to the other 4, nor whether the split is chronological (Appendix E's "train/val shifting selection along time", p. 12, suggests time order).

### ECL (Electricity Consuming Load)

- "It collects the electricity consumption (Kwh) of 321 clients" (p. 5).
- "Due to the missing data (Li et al. 2019), we convert the dataset into hourly consumption of 2 years and set ‘MT_320’ as the target value" (p. 5).
- Split: "The train/val/test is 15/3/4 months" (p. 5).
- Source: <https://archive.ics.uci.edu/ml/datasets/ElectricityLoadDiagrams20112014> (footnote 3, p. 5).
- Not stated: which 2 years, how missing data was handled beyond the hourly conversion, the original sampling interval. **Our reading:** 15 + 3 + 4 = 22 months, again less than the 2 years.

### Weather

- "This dataset contains local climatological data for nearly 1,600 U.S. locations, 4 years from 2010 to 2013, where data points are collected every 1 hour" (p. 5).
- "Each data point consists of the target value “wet bulb” and 11 climate features" (p. 5), so 12 variables.
- Split: "The train/val/test is 28/10/10 months" (p. 5) (48 months, the full 4 years).
- Source: <https://www.ncei.noaa.gov/data/local-climatological-data/> (footnote 4, p. 5).
- Not stated: the names of the 11 features, and how 1,600 locations become one series of 12 variables. **Our reading:** a single location must have been chosen or the locations combined, but the paper doesn't say which.

### Preprocessing and splits common to all datasets

- "The input of each dataset is zero-mean normalized" (p. 5).
- "All the datasets are performed standardization such that the mean of variable is 0 and the standard deviation is 1" (p. 12).
- "we preserves 10% validation data for each dataset, so all the experiments are conducted over 5 random train/val shifting selection along time and the results are averaged over the 5 runs" (p. 12).
- Not stated: which statistics (train only, or the whole series) the standardization uses, and whether metrics are computed on the standardized or the original scale.

**Our reading:**

- The 10% validation and "5 random train/val shifting" selections (p. 12) don't match the fixed month splits of p. 5 (e.g. 4 of 20 months for ETT is 20%, not 10%); the paper doesn't reconcile them.
- The ETTm1 curves in Figure 9 (p. 13) lie between about −1.5 and 0 (axis from −1.75 to 0), i.e. standardized units, which suggests the metrics are on the standardized scale; the paper doesn't say so.

### Forecasting tasks on the datasets

- **Univariate:** "each method attains predictions as a single variable over time series" (p. 6); the target is "oil temperature" (ETT), "MT_320" (ECL), "wet bulb" (Weather) (p. 5).
- **Multivariate:** Informer changes "from univariate prediction to multivariate one by adjusting the final FCN layer" (p. 6). **Our reading:** presumably all variables in and out (7 for ETT), but the paper doesn't state the input and output variables of the multivariate setting.
- **Horizons** $L_y$: "{1d, 2d, 7d, 14d, 30d, 40d} in {ETTh, ECL, Weather}, {6h, 12h, 24h, 72h, 168h} in ETTm" (p. 6). In the tables: 24, 48, 168, 336, 720 for ETTh1, ETTh2, Weather; 48, 168, 336, 720, 960 for ECL; 24, 48, 96, 288, 672 for ETTm1 (Tables 1–2, pp. 5–6).
  - **Our reading:** at 15 minutes per step, 24, 48, 96, 288, 672 are exactly 6 h, 12 h, 24 h, 72 h, 168 h; 960 hourly steps are 40 days, used only for ECL.
- **Evaluation windows:** metrics "on each prediction window (averaging for multivariate prediction), and roll the whole set with stride = 1" (p. 6).

## Experimental setup

**Baselines** (p. 5):

- ARIMA (autoregressive integrated moving average), Prophet, LSTMa (cited to Bahdanau, Cho, and Bengio 2015, whose "addictive attention" [sic] Appendix A mentions, p. 9), LSTnet (Lai et al. 2018) and DeepAR (Flunkert, Salinas, and Gasthaus 2017); the cited titles are "Modeling long-and short-term temporal patterns with deep neural networks" and "DeepAR: Probabilistic forecasting with autoregressive recurrent networks" (references, p. 14). **Our reading:** LSTMa is presumably an LSTM with additive attention; the paper doesn't describe it;
- Informer† (Informer with canonical self-attention), Reformer, and LogTrans (LogSparse self-attention, Li et al. 2019).
- Table 1 (univariate) has no LSTnet column; Table 2 (multivariate) has no DeepAR, ARIMA or Prophet columns: "some univariate methods are inappropriate" there (p. 6).
- The RNN-based methods use dynamic decoding with left shifting; Informer variants and LogTrans use the generative decoder (p. 13).

**Training** (p. 5):

- grid search over hyperparameters (ranges in Appendix E.3);
- Adam, learning rate starting at $10^{-4}$, "decaying two times smaller every epoch";
- 8 epochs "with proper early stopping";
- batch size 32;
- baselines "as recommended".

**Hyperparameter ranges** (pp. 12–13):

- input length of recurrent components: {24, 48, 96, 168, 336, 720} for ETTh1, ETTh2, Weather and ECL; {24, 48, 96, 192, 288, 672} for ETTm;
- LSTMa and DeepAR hidden size: {32, 64, 128, 256};
- LSTnet: recurrent and convolutional hidden dimension {64, 128, 256}, recurrent-skip {32, 64, 128}, skip-length 24 (ETTh1, ETTh2, Weather, ECL) or 96 (ETTm);
- Informer: encoder layers {6, 4, 3, 2}, decoder layers 2, heads {8, 16}, attention output dimension 512;
- encoder input and decoder start-token length: {24, 48, 96, 168, 336, 480, 720} for ETTh1, ETTh2, Weather and ECL; {24, 48, 96, 192, 288, 480, 672} for ETTm.

**ProbSparse details** (p. 12): $d = 32$, $n = 16$ heads, residual connections, position-wise feed-forward layer with inner dimension 2048, dropout 0.1.

**Metrics** (p. 6): $\mathrm{MSE} = \frac{1}{n} \sum_{i=1}^n (\mathbf{y} - \hat{\mathbf{y}})^2$ and $\mathrm{MAE} = \frac{1}{n} \sum_{i=1}^n |\mathbf{y} - \hat{\mathbf{y}}|$.

**Platform:**

- a single Nvidia V100 32GB GPU (graphics processing unit) per model (p. 6);
- Nvidia Tesla V100 SXM2 GPUs (32GB), 2 × Intel Xeon Gold 6148 CPU (central processing unit), 384GB DDR4 RAM (random-access memory), 2 × 240GB M.2 SSD (solid-state drive) (Appendix G, p. 13);
- implemented in Python 3.6 with PyTorch 1.0 (p. 12).

## Results

Best results in boldface in the paper; here marked with **bold** too. Horizons are numbers of predicted points.

### Table 1: univariate forecasting (p. 5)

"Univariate long sequence time-series forecasting results on four datasets (five cases)." Each cell is MSE / MAE.

| Dataset | $L_y$ | Informer | Informer† | LogTrans | Reformer | LSTMa | DeepAR | ARIMA | Prophet |
|---|---|---|---|---|---|---|---|---|---|
| ETTh1 | 24 | 0.098 / 0.247 | **0.092** / **0.246** | 0.103 / 0.259 | 0.222 / 0.389 | 0.114 / 0.272 | 0.107 / 0.280 | 0.108 / 0.284 | 0.115 / 0.275 |
| ETTh1 | 48 | **0.158** / **0.319** | 0.161 / 0.322 | 0.167 / 0.328 | 0.284 / 0.445 | 0.193 / 0.358 | 0.162 / 0.327 | 0.175 / 0.424 | 0.168 / 0.330 |
| ETTh1 | 168 | **0.183** / **0.346** | 0.187 / 0.355 | 0.207 / 0.375 | 1.522 / 1.191 | 0.236 / 0.392 | 0.239 / 0.422 | 0.396 / 0.504 | 1.224 / 0.763 |
| ETTh1 | 336 | 0.222 / 0.387 | **0.215** / **0.369** | 0.230 / 0.398 | 1.860 / 1.124 | 0.590 / 0.698 | 0.445 / 0.552 | 0.468 / 0.593 | 1.549 / 1.820 |
| ETTh1 | 720 | 0.269 / 0.435 | **0.257** / **0.421** | 0.273 / 0.463 | 2.112 / 1.436 | 0.683 / 0.768 | 0.658 / 0.707 | 0.659 / 0.766 | 2.735 / 3.253 |
| ETTh2 | 24 | **0.093** / **0.240** | 0.099 / 0.241 | 0.102 / 0.255 | 0.263 / 0.437 | 0.155 / 0.307 | 0.098 / 0.263 | 3.554 / 0.445 | 0.199 / 0.381 |
| ETTh2 | 48 | **0.155** / **0.314** | 0.159 / 0.317 | 0.169 / 0.348 | 0.458 / 0.545 | 0.190 / 0.348 | 0.163 / 0.341 | 3.190 / 0.474 | 0.304 / 0.462 |
| ETTh2 | 168 | **0.232** / **0.389** | 0.235 / 0.390 | 0.246 / 0.422 | 1.029 / 0.879 | 0.385 / 0.514 | 0.255 / 0.414 | 2.800 / 0.595 | 2.145 / 1.068 |
| ETTh2 | 336 | 0.263 / **0.417** | **0.258** / 0.423 | 0.267 / 0.437 | 1.668 / 1.228 | 0.558 / 0.606 | 0.604 / 0.607 | 2.753 / 0.738 | 2.096 / 2.543 |
| ETTh2 | 720 | **0.277** / **0.431** | 0.285 / 0.442 | 0.303 / 0.493 | 2.030 / 1.721 | 0.640 / 0.681 | 0.429 / 0.580 | 2.878 / 1.044 | 3.355 / 4.664 |
| ETTm1 | 24 | **0.030** / **0.137** | 0.034 / 0.160 | 0.065 / 0.202 | 0.095 / 0.228 | 0.121 / 0.233 | 0.091 / 0.243 | 0.090 / 0.206 | 0.120 / 0.290 |
| ETTm1 | 48 | 0.069 / 0.203 | **0.066** / **0.194** | 0.078 / 0.220 | 0.249 / 0.390 | 0.305 / 0.411 | 0.219 / 0.362 | 0.179 / 0.306 | 0.133 / 0.305 |
| ETTm1 | 96 | 0.194 / **0.372** | **0.187** / 0.384 | 0.199 / 0.386 | 0.920 / 0.767 | 0.287 / 0.420 | 0.364 / 0.496 | 0.272 / 0.399 | 0.194 / 0.396 |
| ETTm1 | 288 | **0.401** / 0.554 | 0.409 / **0.548** | 0.411 / 0.572 | 1.108 / 1.245 | 0.524 / 0.584 | 0.948 / 0.795 | 0.462 / 0.558 | 0.452 / 0.574 |
| ETTm1 | 672 | **0.512** / **0.644** | 0.519 / 0.665 | 0.598 / 0.702 | 1.793 / 1.528 | 1.064 / 0.873 | 2.437 / 1.352 | 0.639 / 0.697 | 2.747 / 1.174 |
| Weather | 24 | **0.117** / **0.251** | 0.119 / 0.256 | 0.136 / 0.279 | 0.231 / 0.401 | 0.131 / 0.254 | 0.128 / 0.274 | 0.219 / 0.355 | 0.302 / 0.433 |
| Weather | 48 | **0.178** / 0.318 | 0.185 / **0.316** | 0.206 / 0.356 | 0.328 / 0.423 | 0.190 / 0.334 | 0.203 / 0.353 | 0.273 / 0.409 | 0.445 / 0.536 |
| Weather | 168 | **0.266** / **0.398** | 0.269 / 0.404 | 0.309 / 0.439 | 0.654 / 0.634 | 0.341 / 0.448 | 0.293 / 0.451 | 0.503 / 0.599 | 2.441 / 1.142 |
| Weather | 336 | **0.297** / **0.416** | 0.310 / 0.422 | 0.359 / 0.484 | 1.792 / 1.093 | 0.456 / 0.554 | 0.585 / 0.644 | 0.728 / 0.730 | 1.987 / 2.468 |
| Weather | 720 | **0.359** / **0.466** | 0.361 / 0.471 | 0.388 / 0.499 | 2.087 / 1.534 | 0.866 / 0.809 | 0.499 / 0.596 | 1.062 / 0.943 | 3.859 / 1.144 |
| ECL | 48 | 0.239 / 0.359 | 0.238 / 0.368 | 0.280 / 0.429 | 0.971 / 0.884 | 0.493 / 0.539 | **0.204** / **0.357** | 0.879 / 0.764 | 0.524 / 0.595 |
| ECL | 168 | 0.447 / 0.503 | 0.442 / 0.514 | 0.454 / 0.529 | 1.671 / 1.587 | 0.723 / 0.655 | **0.315** / **0.436** | 1.032 / 0.833 | 2.725 / 1.273 |
| ECL | 336 | 0.489 / 0.528 | 0.501 / 0.552 | 0.514 / 0.563 | 3.528 / 2.196 | 1.212 / 0.898 | **0.414** / **0.519** | 1.136 / 0.876 | 2.246 / 3.077 |
| ECL | 720 | **0.540** / **0.571** | 0.543 / 0.578 | 0.558 / 0.609 | 4.891 / 4.047 | 1.511 / 0.966 | 0.563 / 0.595 | 1.251 / 0.933 | 4.243 / 1.415 |
| ECL | 960 | **0.582** / **0.608** | 0.594 / 0.638 | 0.624 / 0.645 | 7.019 / 5.105 | 1.545 / 1.006 | 0.657 / 0.683 | 1.370 / 0.982 | 6.901 / 4.264 |
| Count | | 32 | 12 | 0 | 0 | 0 | 6 | 0 | 0 |

The paper's comments (pp. 6–7):

- Informer's error "rises smoothly and slowly within the growing prediction horizon" (p. 6).
- Informer beats Informer† in winning counts, 32 > 12, "which supports the query sparsity assumption" (p. 6).
- Against LSTMa, MSE decreases by 26.8% (168), 52.4% (336) and 60.1% (720) (p. 6).
- Against DeepAR, ARIMA and Prophet, MSE decreases by 49.3% (168), 61.1% (336) and 65.1% (720) "in average" (p. 6).
- On ECL, DeepAR is better at horizons ≤ 336 (p. 6).

### Table 2: multivariate forecasting (p. 6)

"Multivariate long sequence time-series forecasting results on four datasets (five cases)." Each cell is MSE / MAE.

| Dataset | $L_y$ | Informer | Informer† | LogTrans | Reformer | LSTMa | LSTnet |
|---|---|---|---|---|---|---|---|
| ETTh1 | 24 | **0.577** / **0.549** | 0.620 / 0.577 | 0.686 / 0.604 | 0.991 / 0.754 | 0.650 / 0.624 | 1.293 / 0.901 |
| ETTh1 | 48 | **0.685** / **0.625** | 0.692 / 0.671 | 0.766 / 0.757 | 1.313 / 0.906 | 0.702 / 0.675 | 1.456 / 0.960 |
| ETTh1 | 168 | **0.931** / **0.752** | 0.947 / 0.797 | 1.002 / 0.846 | 1.824 / 1.138 | 1.212 / 0.867 | 1.997 / 1.214 |
| ETTh1 | 336 | 1.128 / 0.873 | **1.094** / **0.813** | 1.362 / 0.952 | 2.117 / 1.280 | 1.424 / 0.994 | 2.655 / 1.369 |
| ETTh1 | 720 | **1.215** / **0.896** | 1.241 / 0.917 | 1.397 / 1.291 | 2.415 / 1.520 | 1.960 / 1.322 | 2.143 / 1.380 |
| ETTh2 | 24 | **0.720** / **0.665** | 0.753 / 0.727 | 0.828 / 0.750 | 1.531 / 1.613 | 1.143 / 0.813 | 2.742 / 1.457 |
| ETTh2 | 48 | **1.457** / **1.001** | 1.461 / 1.077 | 1.806 / 1.034 | 1.871 / 1.735 | 1.671 / 1.221 | 3.567 / 1.687 |
| ETTh2 | 168 | 3.489 / **1.515** | 3.485 / 1.612 | 4.070 / 1.681 | 4.660 / 1.846 | 4.117 / 1.674 | **3.242** / 2.513 |
| ETTh2 | 336 | 2.723 / 1.340 | 2.626 / **1.285** | 3.875 / 1.763 | 4.028 / 1.688 | 3.434 / 1.549 | **2.544** / 2.591 |
| ETTh2 | 720 | **3.467** / **1.473** | 3.548 / 1.495 | 3.913 / 1.552 | 5.381 / 2.015 | 3.963 / 1.788 | 4.625 / 3.709 |
| ETTm1 | 24 | 0.323 / **0.369** | **0.306** / 0.371 | 0.419 / 0.412 | 0.724 / 0.607 | 0.621 / 0.629 | 1.968 / 1.170 |
| ETTm1 | 48 | 0.494 / 0.503 | **0.465** / **0.470** | 0.507 / 0.583 | 1.098 / 0.777 | 1.392 / 0.939 | 1.999 / 1.215 |
| ETTm1 | 96 | **0.678** / 0.614 | 0.681 / **0.612** | 0.768 / 0.792 | 1.433 / 0.945 | 1.339 / 0.913 | 2.762 / 1.542 |
| ETTm1 | 288 | **1.056** / **0.786** | 1.162 / 0.879 | 1.462 / 1.320 | 1.820 / 1.094 | 1.740 / 1.124 | 1.257 / 2.076 |
| ETTm1 | 672 | **1.192** / **0.926** | 1.231 / 1.103 | 1.669 / 1.461 | 2.187 / 1.232 | 2.736 / 1.555 | 1.917 / 2.941 |
| Weather | 24 | **0.335** / **0.381** | 0.349 / 0.397 | 0.435 / 0.477 | 0.655 / 0.583 | 0.546 / 0.570 | 0.615 / 0.545 |
| Weather | 48 | 0.395 / 0.459 | **0.386** / **0.433** | 0.426 / 0.495 | 0.729 / 0.666 | 0.829 / 0.677 | 0.660 / 0.589 |
| Weather | 168 | **0.608** / **0.567** | 0.613 / 0.582 | 0.727 / 0.671 | 1.318 / 0.855 | 1.038 / 0.835 | 0.748 / 0.647 |
| Weather | 336 | **0.702** / **0.620** | 0.707 / 0.634 | 0.754 / 0.670 | 1.930 / 1.167 | 1.657 / 1.059 | 0.782 / 0.683 |
| Weather | 720 | **0.831** / **0.731** | 0.834 / 0.741 | 0.885 / 0.773 | 2.726 / 1.575 | 1.536 / 1.109 | 0.851 / 0.757 |
| ECL | 48 | 0.344 / **0.393** | **0.334** / 0.399 | 0.355 / 0.418 | 1.404 / 0.999 | 0.486 / 0.572 | 0.369 / 0.445 |
| ECL | 168 | 0.368 / 0.424 | **0.353** / **0.420** | 0.368 / 0.432 | 1.515 / 1.069 | 0.574 / 0.602 | 0.394 / 0.476 |
| ECL | 336 | 0.381 / **0.431** | 0.381 / 0.439 | **0.373** / 0.439 | 1.601 / 1.104 | 0.886 / 0.795 | 0.419 / 0.477 |
| ECL | 720 | 0.406 / 0.443 | **0.391** / **0.438** | 0.409 / 0.454 | 2.009 / 1.170 | 1.676 / 1.095 | 0.556 / 0.565 |
| ECL | 960 | **0.460** / **0.548** | 0.492 / 0.550 | 0.477 / 0.589 | 2.141 / 1.387 | 1.591 / 1.128 | 0.605 / 0.599 |
| Count | | 33 | 14 | 1 | 0 | 0 | 2 |

The paper's comments (pp. 6–7):

- "LSTnet is the state-of-art baseline" in this setting (p. 6).
- Against LSTMa and LSTnet, MSE decreases by 26.6% (168), 28.2% (336), 34.3% (720) on average (pp. 6–7).
- Compared with the univariate results "the overwhelming performance is reduced", which may be caused by "the anisotropy of feature dimensions' prediction capacity", left to future work (p. 7).

**Our reading:**

- Multivariate errors are much larger than univariate ones on ETT (e.g. ETTh1 at 24: 0.577 vs 0.098 MSE), and ETTh2 multivariate is not monotone in the horizon (Informer MSE 3.489 at 168, 2.723 at 336, 3.467 at 720).
- In Table 2, ETTh2 at 168 marks Informer's MAE bold but Informer† has the lower MSE (3.485 vs 3.489), and neither is bold for MSE (LSTnet's 3.242 is).

### Granularity (p. 7)

"The sequences {96, 288, 672} of ETTm1 (minutes-level) are aligned with {24, 48, 168} of ETTh1 (hour-level)", and Informer "outperforms other baselines even if the sequences are at different granularity levels" (p. 7).

**Our reading:** 96 and 672 steps of 15 minutes are 24 h and 168 h, matching ETTh1's 24 and 168; 288 steps are 72 h, not 48 h.

### Parameter sensitivity (ETTh1, univariate; Figure 4, p. 7)

- **Input length:** for short predictions (48), longer encoder/decoder inputs first degrade then improve performance; for long predictions (168), longer inputs lower the MSE (p. 7).
- **Sampling factor** $c \in \{3, 5, 8, 10\}$: performance "increases a little and stabilizes at last"; $c = 5$ is used (p. 7).
- **Stacking combination** {L, L/2, L/4}: joining L and L/4 "is the most robust strategy" (p. 7).

### Ablations (ETTh1)

**Table 3: ProbSparse self-attention** (p. 7). Settings reduced to batch size 8, 8 heads, dim 64, otherwise univariate (p. 7). "-" is out of memory.

| Prediction length | Encoder's input | Informer MSE / MAE | Informer† MSE / MAE | LogTrans MSE / MAE | Reformer MSE / MAE |
|---|---|---|---|---|---|
| 336 | 336 | 0.249 / 0.393 | 0.241 / 0.383 | 0.263 / 0.418 | 1.875 / 1.144 |
| 336 | 720 | 0.225 / 0.384 | 0.214 / 0.371 | 0.231 / 0.398 | 1.865 / 1.129 |
| 336 | 1440 | 0.216 / 0.376 | - | - | 1.861 / 1.125 |
| 720 | 720 | 0.271 / 0.435 | 0.259 / 0.423 | 0.273 / 0.463 | 2.243 / 1.536 |
| 720 | 1440 | 0.261 / 0.431 | - | - | 2.174 / 1.497 |
| 720 | 2880 | 0.257 / 0.422 | - | - | 2.113 / 1.434 |

LogTrans runs out of memory "because its public implementation is the mask of the full-attention, which still has $\mathcal{O}(L^2)$ memory usage" (p. 8).

**Table 5: self-attention distilling** (p. 8). Informer‡ removes distilling from Informer†; "-" is out of memory.

| Prediction length | Encoder's input | Informer† MSE / MAE | Informer‡ MSE / MAE |
|---|---|---|---|
| 336 | 336 | 0.249 / 0.393 | 0.229 / 0.391 |
| 336 | 480 | 0.208 / 0.385 | 0.215 / 0.387 |
| 336 | 720 | 0.225 / 0.384 | 0.204 / 0.377 |
| 336 | 960 | 0.199 / 0.371 | - |
| 336 | 1200 | 0.186 / 0.365 | - |
| 480 | 336 | 0.197 / 0.388 | 0.224 / 0.381 |
| 480 | 480 | 0.243 / 0.392 | 0.208 / 0.376 |
| 480 | 720 | 0.213 / 0.383 | 0.197 / 0.370 |
| 480 | 960 | 0.192 / 0.377 | - |
| 480 | 1200 | 0.174 / 0.362 | - |

**Table 6: generative style decoder** (p. 8). Informer§ replaces the decoder of Informer‡ with dynamic decoding; "-" is "failure for the unacceptable metric results".

| Prediction length | Prediction offset | Informer‡ MSE / MAE | Informer§ MSE / MAE |
|---|---|---|---|
| 336 | +0 | 0.207 / 0.385 | 0.201 / 0.393 |
| 336 | +12 | 0.209 / 0.387 | - |
| 336 | +24 | 0.211 / 0.391 | - |
| 336 | +48 | 0.211 / 0.393 | - |
| 336 | +72 | 0.216 / 0.397 | - |
| 480 | +0 | 0.198 / 0.390 | 0.392 / 0.484 |
| 480 | +48 | 0.203 / 0.392 | - |
| 480 | +96 | 0.203 / 0.393 | - |
| 480 | +144 | 0.208 / 0.401 | - |
| 480 | +168 | 0.208 / 0.403 | - |

**Our reading:** the three tables don't agree at the same setting (336 predicted, univariate ETTh1). Table 5's Informer† row (0.249 / 0.393 from 336, 0.225 / 0.384 from 720) repeats Table 3's *Informer* row, not its Informer† row (0.241 / 0.383, 0.214 / 0.371); Table 1's Informer† at 336 is 0.215 / 0.369. Table 3 states reduced settings (p. 7); Table 5 says its setup "is aligned with the settings of univariate Time-series" (p. 8). The paper doesn't explain the differences.

### Computation efficiency (Figure 5, p. 8)

In the multivariate setting, Informer has "the best training efficiency among Transformer-based methods", and in testing is "much faster than others with the generative style decoding" (p. 8). The curves are not transcribed.

### Qualitative predictions (Figure 9, p. 13)

Predictions of length 336 on ETTm1 for the 8 models; Informer and Informer† "show significantly better results"; LSTMa "is not amenable for the long sequence prediction task" (p. 13).

## Assumptions and limitations

Stated or implied by the paper:

- **Query sparsity:** ProbSparse assumes a long-tail attention distribution, shown on ETTh1 only (Appendix C, p. 10).
- **Limited setting for comparison:** Tables 1–2 limit the problem "to be tractable on one single GPU for each method" (p. 6) and "to make the memory usage feasible for the canonical self-attention" (p. 7).
- **Multivariate gap:** the reduced advantage in the multivariate setting is "beyond the scope of this paper" (p. 7).
- **Ablations** only on ETTh1, univariate (p. 7).

**Our reading:**

- Results come from one protocol with 5 runs averaged (p. 12), but no standard deviations are reported.
- Several setup statements conflict (fixed month splits vs 10% validation with 5 shifted selections; 3+1 stacks vs $N = 4$; text horizons with 40d for all hourly datasets vs tables using 960 only for ECL), so reproducing the exact protocol needs the code.
- The paper describes ETT very thinly: no dates, feature names, lengths or license. Any of those facts needs another source (the dataset repository or other papers), and must not be cited to this paper.

## Relevance to this thesis

**Our reading:**

- **This is the origin paper of the ETT datasets** (ETTh1, ETTh2, ETTm1). It supports: 2 years of data, two counties in China, hourly (ETTh1, ETTh2) and 15-minute (ETTm1) versions, target "oil temperature" plus 6 power load features, and the 12/4/4-month split (p. 5). It does **not** support anything about ETTm2, dates, feature names or lengths.
- **Two counties, two granularities:** ETTh1 vs ETTh2 (presumably the two counties, which the paper doesn't map explicitly) and ETTh1 vs ETTm1 (two sampling rates) are natural candidates for a sequence of related forecasting tasks, e.g. one task per county or per granularity, for joint training vs merging.
- **Protocol reference:** the 12/4/4 split, per-variable standardization, stride-1 rolling evaluation, MSE/MAE, and the horizons {24, 48, 168, 336, 720} (hourly) and {24, 48, 96, 288, 672} (15-minute) are this paper's protocol; whether ours follows it is for the method docs and RQ-0001 (normalization).
- **Tables 1–2** are reference numbers for ETT, only comparable if our split, normalization and scale match theirs, which the paper leaves partly unstated.
- The generative decoder and ProbSparse attention are not central to the thesis; Informer may serve as one baseline backbone.

## Quotes worth keeping

> "We collected 2-year data from two separated counties in China. To explore the granularity on the LSTF problem, we create separate datasets as {ETTh1, ETTh2} for 1-hour-level and ETTm1 for 15-minute-level." (p. 5)

> "Each data point consists of the target value ”oil temperature” and 6 power load features. The train/val/test is 12/4/4 months." (p. 5)

> "We collected the ETT dataset and published it at https://github.com/zhouhaoyi/ETDataset." (footnote 2, p. 5)

> "We use two evaluation metrics, including MSE [...] and MAE [...] on each prediction window (averaging for multivariate prediction), and roll the whole set with stride = 1." (p. 6)

> "Note that we preserves 10% validation data for each dataset, so all the experiments are conducted over 5 random train/val shifting selection along time and the results are averaged over the 5 runs. All the datasets are performed standardization such that the mean of variable is 0 and the standard deviation is 1." (p. 12)

> "Compared with the univariate results, the overwhelming performance is reduced, and such phenomena can be caused by the anisotropy of feature dimensions' prediction capacity." (p. 7)
