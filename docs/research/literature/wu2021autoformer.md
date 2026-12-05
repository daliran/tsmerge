# wu2021autoformer — Autoformer: Decomposition Transformers with Auto-Correlation for Long-Term Series Forecasting

- **Status:** verified (2026-12-04): checked against the paper by an independent agent (about 600 claims: 2 misstatements, 1 misquote, 0 unsourced details, 0 wrong pages, all fixed)
- **Reference:** Wu, Xu, Wang, Long; NeurIPS 2021; arXiv 2106.13008 ([references.bib](references.bib); the PDF prints "35th Conference on Neural Information Processing Systems (NeurIPS 2021)", p. 1; the version history and the DataCite DOI 10.48550/arXiv.2106.13008 come from arXiv, not from the PDF)
- **Version read:** arXiv v5 (7 Jan 2022), 20 pages: main text pp. 1–10, acknowledgments and references pp. 11–13, appendix pp. 13–20
- **Read:** all 20 pages: main text in full; appendix A (full ETT benchmark, Table 5, p. 13), B (sensitivity to $c$, Table 6, pp. 13–14), C (input selection, Tables 7–8, p. 14), D (decomposition ablation, Table 9, pp. 14–15), E (showcases and standard deviations, Table 10, pp. 15–17), F (COVID-19 case study, Table 11, pp. 16–18), G (implementation details, pp. 18–20), H (broader impact, p. 18), Algorithms 1–4 (pp. 19–20). References only skimmed, for the dataset sources. The showcase plots (Figures 4–14) were looked at but not transcribed
- **Code:** <https://github.com/thuml/Autoformer> (p. 1, abstract; p. 18)

## In one paragraph

Autoformer is an encoder-decoder Transformer for **long-term forecasting**, i.e. predicting a long output series from a past input series (p. 3).

It changes the Transformer in two ways (pp. 2–6):

- a **series decomposition block** (a moving average) inside every layer, which splits hidden series into a trend-cyclical part and a seasonal part, so the model decomposes progressively instead of only as pre-processing;
- an **Auto-Correlation** mechanism in place of self-attention: it finds the most likely period lengths from the autocorrelation (computed with the FFT, fast Fourier transform) and aggregates whole sub-series rolled by those delays, at $\mathcal{O}(L \log L)$ cost.

On six benchmarks covering energy, traffic, economics, weather and disease (ETT, electricity transformer data; Electricity; Exchange; Traffic; Weather; ILI, influenza-like illness), it reports a 38% average relative MSE (mean squared error) reduction over the previous state of the art (p. 1; p. 8).

The paper also describes the six datasets of this long-term forecasting benchmark, Weather and ILI included, with their sources (pp. 6–7).

## Problem

Long-term forecasting, "characterizing itself by the large length of predicted time series" (p. 1).

The authors name two difficulties (p. 1):

- temporal dependencies are hard to find directly in long series, because "the dependencies can be obscured by entangled temporal patterns";
- self-attention is quadratic in the sequence length; the sparse variants (LogTrans, Reformer, Informer) keep "point-wise representation aggregation" and so "sacrifice the information utilization", a bottleneck for long-term forecasting (p. 1).

Decomposition is a standard tool, but in forecasting it is used only as pre-processing of the past series, "because the future is unknown" (p. 2).

**Setting** (p. 3): predict the most probable length-$O$ future series from the past length-$I$ series, written *input-$I$-predict-$O$*; the long-term setting means a large $O$.

**Contributions as stated** (p. 2):

- Autoformer as a decomposition architecture with an inner decomposition block, for "immanent progressive decomposition capacity";
- the Auto-Correlation mechanism, with dependency discovery and information aggregation at the series level;
- a 38% relative improvement on six benchmarks covering five applications.

## Method

### Series decomposition block

For a length-$L$ input $\mathcal{X} \in \mathbb{R}^{L \times d}$ (Equation 1, p. 3):

$$\mathcal{X}_{\mathrm{t}} = \mathrm{AvgPool}(\mathrm{Padding}(\mathcal{X})), \qquad \mathcal{X}_{\mathrm{s}} = \mathcal{X} - \mathcal{X}_{\mathrm{t}}$$

- $\mathcal{X}_{\mathrm{s}}, \mathcal{X}_{\mathrm{t}} \in \mathbb{R}^{L \times d}$ are the seasonal and the extracted trend-cyclical part (p. 3).
- $\mathrm{AvgPool}(\cdot)$ is a moving average; the padding keeps the series length unchanged (p. 3).
- Summarized as $\mathcal{X}_{\mathrm{s}}, \mathcal{X}_{\mathrm{t}} = \mathrm{SeriesDecomp}(\mathcal{X})$ (p. 3).
- The moving-average window size is 25 (Algorithm 1, p. 19, where it is called $k$).
- The type of padding isn't specified.

**Our reading:** Algorithm 1 uses $k$ for the moving-average window, while Equation 6 uses $k$ for the number of selected delays; they are different quantities.

### Model inputs

The encoder input is the past $I$ steps, $\mathcal{X}_{\mathrm{en}} \in \mathbb{R}^{I \times d}$ (p. 3).

The decoder gets a seasonal and a trend-cyclical initialization, each of length $\frac{I}{2} + O$: the decomposition of the latter half of the encoder input, followed by $O$ placeholders (Equation 2, p. 3):

$$
\begin{aligned}
\mathcal{X}_{\mathrm{ens}}, \mathcal{X}_{\mathrm{ent}} &= \mathrm{SeriesDecomp}\big(\mathcal{X}_{\mathrm{en}\,\frac{I}{2}:I}\big) \\
\mathcal{X}_{\mathrm{des}} &= \mathrm{Concat}(\mathcal{X}_{\mathrm{ens}}, \mathcal{X}_{0}) \\
\mathcal{X}_{\mathrm{det}} &= \mathrm{Concat}(\mathcal{X}_{\mathrm{ent}}, \mathcal{X}_{\mathrm{Mean}})
\end{aligned}
$$

- $\mathcal{X}_{\mathrm{ens}}, \mathcal{X}_{\mathrm{ent}} \in \mathbb{R}^{\frac{I}{2} \times d}$; $\mathcal{X}_{0}, \mathcal{X}_{\mathrm{Mean}} \in \mathbb{R}^{O \times d}$ are placeholders filled with zero and with the mean of $\mathcal{X}_{\mathrm{en}}$ (p. 4).
- Algorithm 1 computes the mean over the latter half, $\mathrm{Mean}(\mathcal{X}_{\frac{I}{2}:I})$ (line 2, p. 19), while p. 4 says "the mean of $\mathcal{X}_{\mathrm{en}}$".
- Half the past is a trade-off between accuracy and memory (Appendix C.2, Table 8, p. 14).

### Encoder

$N$ layers, $\mathcal{X}^{l}_{\mathrm{en}} = \mathrm{Encoder}(\mathcal{X}^{l-1}_{\mathrm{en}})$ (Equation 3, p. 4):

$$
\begin{aligned}
\mathcal{S}^{l,1}_{\mathrm{en}}, \_ &= \mathrm{SeriesDecomp}\big(\mathrm{Auto\text{-}Correlation}(\mathcal{X}^{l-1}_{\mathrm{en}}) + \mathcal{X}^{l-1}_{\mathrm{en}}\big) \\
\mathcal{S}^{l,2}_{\mathrm{en}}, \_ &= \mathrm{SeriesDecomp}\big(\mathrm{FeedForward}(\mathcal{S}^{l,1}_{\mathrm{en}}) + \mathcal{S}^{l,1}_{\mathrm{en}}\big)
\end{aligned}
$$

- "\_" is the eliminated trend part; $\mathcal{X}^{l}_{\mathrm{en}} = \mathcal{S}^{l,2}_{\mathrm{en}}$; $\mathcal{X}^{0}_{\mathrm{en}}$ is the embedded $\mathcal{X}_{\mathrm{en}}$ (p. 4).
- The encoder "focuses on the seasonal part modeling"; its output is the cross information for the decoder (p. 4).

### Decoder

$M$ layers, $\mathcal{X}^{l}_{\mathrm{de}} = \mathrm{Decoder}(\mathcal{X}^{l-1}_{\mathrm{de}}, \mathcal{X}^{N}_{\mathrm{en}})$ (Equation 4, p. 4):

$$
\begin{aligned}
\mathcal{S}^{l,1}_{\mathrm{de}}, \mathcal{T}^{l,1}_{\mathrm{de}} &= \mathrm{SeriesDecomp}\big(\mathrm{Auto\text{-}Correlation}(\mathcal{X}^{l-1}_{\mathrm{de}}) + \mathcal{X}^{l-1}_{\mathrm{de}}\big) \\
\mathcal{S}^{l,2}_{\mathrm{de}}, \mathcal{T}^{l,2}_{\mathrm{de}} &= \mathrm{SeriesDecomp}\big(\mathrm{Auto\text{-}Correlation}(\mathcal{S}^{l,1}_{\mathrm{de}}, \mathcal{X}^{N}_{\mathrm{en}}) + \mathcal{S}^{l,1}_{\mathrm{de}}\big) \\
\mathcal{S}^{l,3}_{\mathrm{de}}, \mathcal{T}^{l,3}_{\mathrm{de}} &= \mathrm{SeriesDecomp}\big(\mathrm{FeedForward}(\mathcal{S}^{l,2}_{\mathrm{de}}) + \mathcal{S}^{l,2}_{\mathrm{de}}\big) \\
\mathcal{T}^{l}_{\mathrm{de}} &= \mathcal{T}^{l-1}_{\mathrm{de}} + \mathcal{W}_{l,1} * \mathcal{T}^{l,1}_{\mathrm{de}} + \mathcal{W}_{l,2} * \mathcal{T}^{l,2}_{\mathrm{de}} + \mathcal{W}_{l,3} * \mathcal{T}^{l,3}_{\mathrm{de}}
\end{aligned}
$$

- $\mathcal{X}^{l}_{\mathrm{de}} = \mathcal{S}^{l,3}_{\mathrm{de}}$; $\mathcal{X}^{0}_{\mathrm{de}}$ is embedded from $\mathcal{X}_{\mathrm{des}}$, and $\mathcal{T}^{0}_{\mathrm{de}} = \mathcal{X}_{\mathrm{det}}$ is for accumulation (p. 4).
- $\mathcal{W}_{l,i}$ is the projector for the $i$-th extracted trend (p. 4); Algorithm 1 writes it as an MLP (multilayer perceptron) (line 15, p. 19).
- **Prediction:** $\mathcal{W}_{\mathcal{S}} * \mathcal{X}^{M}_{\mathrm{de}} + \mathcal{T}^{M}_{\mathrm{de}}$, where $\mathcal{W}_{\mathcal{S}}$ projects the seasonal component to the target dimension (p. 5); the last $O$ steps are returned (Algorithm 1, line 19, p. 19).

### Auto-Correlation

**Autocorrelation** of a real discrete-time process $\{\mathcal{X}_t\}$ (Equation 5, p. 5):

$$\mathcal{R}_{\mathcal{X}\mathcal{X}}(\tau) = \lim_{L \to \infty} \frac{1}{L} \sum_{t=1}^{L} \mathcal{X}_t \mathcal{X}_{t-\tau}$$

It is used as "the unnormalized confidence of estimated period length $\tau$"; the $k$ most likely period lengths $\tau_1, \dots, \tau_k$ are kept (p. 5).

**Single head** with query $\mathcal{Q}$, key $\mathcal{K}$ and value $\mathcal{V}$ from the projector (Equation 6, p. 5):

$$
\begin{aligned}
\tau_1, \dots, \tau_k &= \underset{\tau \in \{1, \dots, L\}}{\arg\mathrm{Topk}}\big(\mathcal{R}_{\mathcal{Q},\mathcal{K}}(\tau)\big) \\
\widehat{\mathcal{R}}_{\mathcal{Q},\mathcal{K}}(\tau_1), \dots, \widehat{\mathcal{R}}_{\mathcal{Q},\mathcal{K}}(\tau_k) &= \mathrm{SoftMax}\big(\mathcal{R}_{\mathcal{Q},\mathcal{K}}(\tau_1), \dots, \mathcal{R}_{\mathcal{Q},\mathcal{K}}(\tau_k)\big) \\
\mathrm{Auto\text{-}Correlation}(\mathcal{Q}, \mathcal{K}, \mathcal{V}) &= \sum_{i=1}^{k} \mathrm{Roll}(\mathcal{V}, \tau_i)\, \widehat{\mathcal{R}}_{\mathcal{Q},\mathcal{K}}(\tau_i)
\end{aligned}
$$

- $k = \lfloor c \times \log L \rfloor$, with $c$ a hyperparameter (p. 5); $c$ is in the range 1 to 3 (p. 7; Algorithm 2, p. 19). The base of the logarithm isn't stated.
- $\mathrm{Roll}(\mathcal{X}, \tau)$ shifts $\mathcal{X}$ by $\tau$; "elements that are shifted beyond the first position are re-introduced at the last position" (p. 5).
- In the encoder-decoder Auto-Correlation, $\mathcal{K}$ and $\mathcal{V}$ come from $\mathcal{X}^{N}_{\mathrm{en}}$ and are resized to length $O$; $\mathcal{Q}$ comes from the previous decoder block (p. 5). Resize "is truncation or zero filling" (Algorithm 2, p. 19).

**Multi-head** with $h$ heads and $\mathcal{Q}_i, \mathcal{K}_i, \mathcal{V}_i \in \mathbb{R}^{L \times \frac{d_{\mathrm{model}}}{h}}$ (Equation 7, p. 6):

$$\mathrm{MultiHead}(\mathcal{Q}, \mathcal{K}, \mathcal{V}) = \mathcal{W}_{\mathrm{output}} * \mathrm{Concat}(\mathrm{head}_1, \dots, \mathrm{head}_h), \quad \mathrm{head}_i = \mathrm{Auto\text{-}Correlation}(\mathcal{Q}_i, \mathcal{K}_i, \mathcal{V}_i)$$

**Efficient computation** with the Wiener–Khinchin theorem (Equation 8, p. 6):

$$
\begin{aligned}
\mathcal{S}_{\mathcal{X}\mathcal{X}}(f) &= \mathcal{F}(\mathcal{X}_t)\, \mathcal{F}^{*}(\mathcal{X}_t) = \int_{-\infty}^{\infty} \mathcal{X}_t e^{-i2\pi t f} \mathrm{d}t \, \overline{\int_{-\infty}^{\infty} \mathcal{X}_t e^{-i2\pi t f} \mathrm{d}t} \\
\mathcal{R}_{\mathcal{X}\mathcal{X}}(\tau) &= \mathcal{F}^{-1}\big(\mathcal{S}_{\mathcal{X}\mathcal{X}}(f)\big) = \int_{-\infty}^{\infty} \mathcal{S}_{\mathcal{X}\mathcal{X}}(f) e^{i2\pi f \tau} \mathrm{d}f
\end{aligned}
$$

- $\tau \in \{1, \dots, L\}$; $\mathcal{F}$ is the FFT, $\mathcal{F}^{-1}$ its inverse, $*$ the conjugate (p. 6).
- All lags are computed at once, so Auto-Correlation is $\mathcal{O}(L \log L)$: $\mathcal{O}(\log L)$ series of length $L$ are aggregated (p. 6).

**Speedup version** (Appendix G.1, p. 18; Algorithms 3–4, p. 20):

- "**All the experiment results of this paper are from the speedup version.**" (p. 18).
- In training, the autocorrelation is averaged over the batch, heads and channels ($\mathrm{Mean}(\mathrm{Corr}, dim = 0, 2, 3)$, giving $\mathrm{Corr} \in \mathbb{R}^{L}$), so one set of top-$k$ lags is shared by the batch, and $\mathcal{V}$ is rolled by each lag (Algorithm 3, p. 20).
  - The authors justify it because "the series within a batch are samples from the same time-series dataset" (p. 18).
- In inference, the same averaged lags are used with a `gather` operation instead of `Roll` (Algorithm 4, p. 20).

### Embedding

No position embedding: "we do not employ the position embedding as other baselines but keep the value embedding and time stamp embedding" (Appendix G.2, p. 18). The embedding layers aren't specified further.

## Experimental setup

### Datasets

The paper's dataset description, verbatim (pp. 6–7):

> "Here is a description of the six experiment datasets: (1) *ETT* [48] dataset contains the data collected from electricity transformers, including load and oil temperature that are recorded every 15 minutes between July 2016 and July 2018. (2) *Electricity*¹ dataset contains the hourly electricity consumption of 321 customers from 2012 to 2014. (3) *Exchange* [25] records the daily exchange rates of eight different countries ranging from 1990 to 2016. (4) *Traffic*² is a collection of hourly data from California Department of Transportation, which describes the road occupancy rates measured by different sensors on San Francisco Bay area freeways. (5) *Weather*³ is recorded every 10 minutes for 2020 whole year, which contains 21 meteorological indicators, such as air temperature, humidity, etc. (6) *ILI*⁴ includes the weekly recorded influenza-like illness (ILI) patients data from Centers for Disease Control and Prevention of the United States between 2002 and 2021, which describes the ratio of patients seen with ILI and the total number of the patients. We follow standard protocol and split all datasets into training, validation and test set in chronological order by the ratio of 6:2:2 for the ETT dataset and 7:1:2 for the other datasets."

Footnotes (p. 7):

1. <https://archive.ics.uci.edu/ml/datasets/ElectricityLoadDiagrams20112014>
2. <http://pems.dot.ca.gov>
3. <https://www.bgc-jena.mpg.de/wetter/>
4. <https://gis.cdc.gov/grasp/fluview/fluportaldashboard.html>

Cited sources: [48] is Informer (Zhou et al., AAAI 2021) and [25] is LSTNet (Lai et al., SIGIR 2018) (pp. 12–13).

**There is no dataset statistics table in this paper:** no table gives the number of variables, the length or the split sizes. The facts the paper does give, collected per dataset:

| Dataset | What (pp. 6–7) | Source | Interval | Period | Variables | Split (train:val:test) |
|---|---|---|---|---|---|---|
| ETT (ETTh1, ETTh2, ETTm1, ETTm2) | electricity transformers: load and oil temperature | Informer [48] | 15 minutes (p. 7); ETTh1/ETTh2 hourly, ETTm1/ETTm2 15-minutely (p. 13) | July 2016 to July 2018 | not stated | 6:2:2 |
| Electricity | hourly electricity consumption | UCI (University of California, Irvine) repository (footnote 1) | hourly | 2012 to 2014 | 321 customers | 7:1:2 |
| Exchange | daily exchange rates | LSTNet [25] | daily | 1990 to 2016 | eight countries | 7:1:2 |
| Traffic | road occupancy rates from sensors on San Francisco Bay area freeways, California Department of Transportation | California Department of Transportation site (footnote 2) | hourly | not stated | "different sensors", count not stated | 7:1:2 |
| Weather | meteorological indicators, "such as air temperature, humidity, etc." | footnote 3 | 10 minutes | "2020 whole year" | 21 indicators | 7:1:2 |
| ILI | ratio of patients seen with ILI to the total number of patients | CDC, United States (footnote 4) | weekly | 2002 to 2021 | not stated | 7:1:2 |

Also stated about the datasets:

- **ETT in the main text means ETTm2** (Table 1 footnote, p. 7; Table 5 caption, p. 13). ETTh1, ETTh2 and ETTm1 appear only in Appendix A (Table 5, p. 13).
- **Periodicity:** ETT and Traffic are described as having "obvious periodicity", Exchange and ILI as "without obvious periodicity" (p. 8; p. 13; p. 14; p. 16).
  - The learned lags show daily and weekly periods for Electricity and Traffic (24 and 168 hours for Traffic), monthly, quarterly and yearly periods for Exchange, and a daily period for Weather (Figure 6, p. 10).
- **Exchange:** "the series in the Exchange dataset show rapid fluctuations", and the series "does not present obvious periodicity" (Appendix E.2, p. 16).
- **The six datasets cover "five practical applications: energy, traffic, economics, weather and disease"** (p. 1); ETT and Electricity are both energy.
- **Not stated in the paper:** where the Weather station is (only the URL of footnote 3), how the Weather year was selected, the number of ETT and ILI variables, which ETT variable is the target in the univariate setting, the Traffic period and sensor count, any license, normalization of the six benchmarks, missing-value handling, or whether the datasets are distributed with the code.
- **Labels:** none; all are forecasting datasets.

**Our reading:**

- Electricity is said to cover 2012 to 2014, while the name of the UCI dataset in footnote 1 reads "ElectricityLoadDiagrams20112014".
- The main text says ETT is "recorded every 15 minutes" (p. 7), true of the ETTm subsets only; Appendix A gives the hourly ETTh subsets (p. 13).
- A full year of 2020 every 10 minutes is at most $366 \times 144 = 52{,}704$ time steps; the paper doesn't give the actual length.
- The paper doesn't claim to create Weather or ILI; it points to their public sources.

**COVID-19 case study** (Appendix F, p. 16): data from Dong et al. [15], collected from countries, "including the number of confirmed deaths and recovered patients of COVID-19 recorded daily from January 22, 2020, to May 20, 2021". Two anonymous European countries are used; split 7:1:2 in chronological order "and normalized" (p. 16).

### Protocol

- **Input length:** $I = 96$, except ILI with $I = 36$ (Table 1 caption, p. 7).
- **Prediction lengths:** $O \in \{96, 192, 336, 720\}$, ILI $O \in \{24, 36, 48, 60\}$ (Table 1, p. 7).
  - Full ETT benchmark: $\{24, 48, 168, 336, 720\}$ for ETTh1/ETTh2 and $\{24, 48, 96, 288, 672\}$ for ETTm1/ETTm2 (Table 5, p. 13).
  - COVID-19: $I = 7$, $O \in \{7, 15, 30\}$ (Table 11, p. 17).
- **Multivariate and univariate settings** (p. 7); univariate results on ETT and Exchange only, with $I = 96$ (Table 2, p. 8). Which variable is forecast in the univariate setting isn't stated.
- **Metrics:** MSE and MAE (mean absolute error); lower is better (Table 1 caption, p. 7). Whether they are computed on normalized data isn't stated.
- **Repetitions:** three runs; the main tables give the mean, Table 10 adds the standard deviations (p. 7; Appendix E.4, p. 16; Table 10, p. 17).

### Implementation (p. 7; Appendix G, pp. 18–20)

| Setting | Value |
|---|---|
| Loss | L2 |
| Optimizer | Adam, initial learning rate $10^{-4}$ |
| Batch size | 32 |
| Training | early stopped within 10 epochs |
| Encoder / decoder layers | $N = 2$, $M = 1$ |
| $d_{\mathrm{model}}$ | 512 |
| Heads $h$ | 8 |
| $c$ (Equation 6) | 1 to 3 |
| Moving-average window | 25 |
| Hardware | a single NVIDIA TITAN RTX 24GB GPU (graphics processing unit), PyTorch |

Sources: p. 7 (loss, optimizer, batch, epochs, layers, $c$, hardware); Algorithm 1, p. 19 ($d_{\mathrm{model}}$, $N$, $M$, window); Algorithm 2, p. 19 ($h$).

### Baselines

Ten baselines (p. 7):

- multivariate: Informer, Reformer, LogTrans (Transformer-based), LSTNet (a convolutional and recurrent model of long- and short-term patterns) and LSTM (long short-term memory), both RNN-based (recurrent neural network), and TCN (temporal convolutional network, CNN-based, convolutional neural network);
- univariate: N-BEATS (neural basis expansion analysis), DeepAR (probabilistic forecasting with autoregressive recurrent networks), Prophet and ARIMA (autoregressive integrated moving average; printed "ARMIA" on p. 7).

All Transformer-based models are built with two encoder layers and one decoder layer, and use the embedding and the one-step generation strategy of Informer (Appendix G.2, p. 18).

## Results

### Multivariate (Table 1, p. 7)

MSE / MAE; input 96 (ILI 36); "ETT" is ETTm2. Autoformer is printed in bold in every row.

| Dataset | $O$ | Autoformer | Informer | LogTrans | Reformer | LSTNet | LSTM | TCN |
|---|---|---|---|---|---|---|---|---|
| ETT | 96 | 0.255 / 0.339 | 0.365 / 0.453 | 0.768 / 0.642 | 0.658 / 0.619 | 3.142 / 1.365 | 2.041 / 1.073 | 3.041 / 1.330 |
| ETT | 192 | 0.281 / 0.340 | 0.533 / 0.563 | 0.989 / 0.757 | 1.078 / 0.827 | 3.154 / 1.369 | 2.249 / 1.112 | 3.072 / 1.339 |
| ETT | 336 | 0.339 / 0.372 | 1.363 / 0.887 | 1.334 / 0.872 | 1.549 / 0.972 | 3.160 / 1.369 | 2.568 / 1.238 | 3.105 / 1.348 |
| ETT | 720 | 0.422 / 0.419 | 3.379 / 1.388 | 3.048 / 1.328 | 2.631 / 1.242 | 3.171 / 1.368 | 2.720 / 1.287 | 3.135 / 1.354 |
| Electricity | 96 | 0.201 / 0.317 | 0.274 / 0.368 | 0.258 / 0.357 | 0.312 / 0.402 | 0.680 / 0.645 | 0.375 / 0.437 | 0.985 / 0.813 |
| Electricity | 192 | 0.222 / 0.334 | 0.296 / 0.386 | 0.266 / 0.368 | 0.348 / 0.433 | 0.725 / 0.676 | 0.442 / 0.473 | 0.996 / 0.821 |
| Electricity | 336 | 0.231 / 0.338 | 0.300 / 0.394 | 0.280 / 0.380 | 0.350 / 0.433 | 0.828 / 0.727 | 0.439 / 0.473 | 1.000 / 0.824 |
| Electricity | 720 | 0.254 / 0.361 | 0.373 / 0.439 | 0.283 / 0.376 | 0.340 / 0.420 | 0.957 / 0.811 | 0.980 / 0.814 | 1.438 / 0.784 |
| Exchange | 96 | 0.197 / 0.323 | 0.847 / 0.752 | 0.968 / 0.812 | 1.065 / 0.829 | 1.551 / 1.058 | 1.453 / 1.049 | 3.004 / 1.432 |
| Exchange | 192 | 0.300 / 0.369 | 1.204 / 0.895 | 1.040 / 0.851 | 1.188 / 0.906 | 1.477 / 1.028 | 1.846 / 1.179 | 3.048 / 1.444 |
| Exchange | 336 | 0.509 / 0.524 | 1.672 / 1.036 | 1.659 / 1.081 | 1.357 / 0.976 | 1.507 / 1.031 | 2.136 / 1.231 | 3.113 / 1.459 |
| Exchange | 720 | 1.447 / 0.941 | 2.478 / 1.310 | 1.941 / 1.127 | 1.510 / 1.016 | 2.285 / 1.243 | 2.984 / 1.427 | 3.150 / 1.458 |
| Traffic | 96 | 0.613 / 0.388 | 0.719 / 0.391 | 0.684 / 0.384 | 0.732 / 0.423 | 1.107 / 0.685 | 0.843 / 0.453 | 1.438 / 0.784 |
| Traffic | 192 | 0.616 / 0.382 | 0.696 / 0.379 | 0.685 / 0.390 | 0.733 / 0.420 | 1.157 / 0.706 | 0.847 / 0.453 | 1.463 / 0.794 |
| Traffic | 336 | 0.622 / 0.337 | 0.777 / 0.420 | 0.733 / 0.408 | 0.742 / 0.420 | 1.216 / 0.730 | 0.853 / 0.455 | 1.479 / 0.799 |
| Traffic | 720 | 0.660 / 0.408 | 0.864 / 0.472 | 0.717 / 0.396 | 0.755 / 0.423 | 1.481 / 0.805 | 1.500 / 0.805 | 1.499 / 0.804 |
| Weather | 96 | 0.266 / 0.336 | 0.300 / 0.384 | 0.458 / 0.490 | 0.689 / 0.596 | 0.594 / 0.587 | 0.369 / 0.406 | 0.615 / 0.589 |
| Weather | 192 | 0.307 / 0.367 | 0.598 / 0.544 | 0.658 / 0.589 | 0.752 / 0.638 | 0.560 / 0.565 | 0.416 / 0.435 | 0.629 / 0.600 |
| Weather | 336 | 0.359 / 0.395 | 0.578 / 0.523 | 0.797 / 0.652 | 0.639 / 0.596 | 0.597 / 0.587 | 0.455 / 0.454 | 0.639 / 0.608 |
| Weather | 720 | 0.419 / 0.428 | 1.059 / 0.741 | 0.869 / 0.675 | 1.130 / 0.792 | 0.618 / 0.599 | 0.535 / 0.520 | 0.639 / 0.610 |
| ILI | 24 | 3.483 / 1.287 | 5.764 / 1.677 | 4.480 / 1.444 | 4.400 / 1.382 | 6.026 / 1.770 | 5.914 / 1.734 | 6.624 / 1.830 |
| ILI | 36 | 3.103 / 1.148 | 4.755 / 1.467 | 4.799 / 1.467 | 4.783 / 1.448 | 5.340 / 1.668 | 6.631 / 1.845 | 6.858 / 1.879 |
| ILI | 48 | 2.669 / 1.085 | 4.763 / 1.469 | 4.800 / 1.468 | 4.832 / 1.465 | 6.080 / 1.787 | 6.736 / 1.857 | 6.968 / 1.892 |
| ILI | 60 | 2.770 / 1.125 | 5.264 / 1.564 | 5.278 / 1.560 | 4.882 / 1.483 | 5.548 / 1.720 | 6.870 / 1.879 | 7.127 / 1.918 |

**Standard deviations over three runs** for Autoformer (Table 10, p. 17; MSE / MAE):

| Dataset | $O$ | Autoformer |
|---|---|---|
| ETT | 96 / 192 / 336 / 720 | 0.255±0.020 / 0.339±0.020; 0.281±0.027 / 0.340±0.025; 0.339±0.018 / 0.372±0.015; 0.422±0.015 / 0.419±0.010 |
| Electricity | 96 / 192 / 336 / 720 | 0.201±0.003 / 0.317±0.004; 0.222±0.003 / 0.334±0.004; 0.231±0.006 / 0.338±0.004; 0.254±0.007 / 0.361±0.008 |
| Exchange | 96 / 192 / 336 / 720 | 0.197±0.019 / 0.323±0.012; 0.300±0.020 / 0.369±0.016; 0.509±0.041 / 0.524±0.016; 1.447±0.084 / 0.941±0.028 |
| Traffic | 96 / 192 / 336 / 720 | 0.613±0.028 / 0.388±0.012; 0.616±0.042 / 0.382±0.020; 0.622±0.016 / 0.337±0.011; 0.660±0.025 / 0.408±0.015 |
| Weather | 96 / 192 / 336 / 720 | 0.266±0.007 / 0.336±0.006; 0.307±0.024 / 0.367±0.022; 0.359±0.035 / 0.395±0.031; 0.419±0.017 / 0.428±0.014 |
| ILI | 24 / 36 / 48 / 60 | 3.483±0.107 / 1.287±0.018; 3.103±0.139 / 1.148±0.025; 2.669±0.151 / 1.085±0.037; 2.770±0.085 / 1.125±0.019 |

Table 10 also gives standard deviations for Informer, LogTrans and Reformer (p. 17); their means equal Table 1.

**Claims in the text** (p. 8), input-96-predict-336 MSE reductions against the previous state of the art:

- ETT 74% (1.334→0.339), Electricity 18% (0.280→0.231), Exchange 61% (1.357→0.509), Traffic 15% (0.733→0.622), Weather 21% (0.455→0.359);
- ILI input-36-predict-60: 43% (4.882→2.770);
- "Overall, Autoformer yields a 38% averaged MSE reduction among above settings."
- Performance "changes quite steadily as the prediction length $O$ increases", called "long-term robustness".

**Our reading:**

- The six percentages average to 38.7%, consistent with the 38% claim.
- The Exchange pair 1.357→0.509 computes to a 62% reduction, not the printed 61%; the other five percentages agree with their pairs.
- Autoformer is bolded in every Traffic MAE cell, but LogTrans has a lower MAE at $O$ = 96 (0.384 vs 0.388) and 720 (0.396 vs 0.408), and Informer at 192 (0.379 vs 0.382) (Table 1, p. 7). The "consistent state-of-the-art" (p. 8) holds for MSE, not for every MAE.

### Full ETT benchmark (Table 5, p. 13)

Multivariate, input 96; MSE / MAE. LSTMa is cited as [3], the attention paper of Bahdanau et al. (p. 11).

| Dataset | $O$ | Autoformer | Informer | LogTrans | Reformer | LSTNet | LSTMa |
|---|---|---|---|---|---|---|---|
| ETTh1 | 24 | 0.384 / 0.425 | 0.577 / 0.549 | 0.686 / 0.604 | 0.991 / 0.754 | 1.293 / 0.901 | 0.650 / 0.624 |
| ETTh1 | 48 | 0.392 / 0.419 | 0.685 / 0.625 | 0.766 / 0.757 | 1.313 / 0.906 | 1.456 / 0.960 | 0.702 / 0.675 |
| ETTh1 | 168 | 0.490 / 0.481 | 0.931 / 0.752 | 1.002 / 0.846 | 1.824 / 1.138 | 1.997 / 1.214 | 1.212 / 0.867 |
| ETTh1 | 336 | 0.505 / 0.484 | 1.128 / 0.873 | 1.362 / 0.952 | 2.117 / 1.280 | 2.655 / 1.369 | 1.424 / 0.994 |
| ETTh1 | 720 | 0.498 / 0.500 | 1.215 / 0.896 | 1.397 / 1.291 | 2.415 / 1.520 | 2.143 / 1.380 | 1.960 / 1.322 |
| ETTh2 | 24 | 0.261 / 0.341 | 0.720 / 0.665 | 0.828 / 0.750 | 1.531 / 1.613 | 2.742 / 1.457 | 1.143 / 0.813 |
| ETTh2 | 48 | 0.312 / 0.373 | 1.457 / 1.001 | 1.806 / 1.034 | 1.871 / 1.735 | 3.567 / 1.687 | 1.671 / 1.221 |
| ETTh2 | 168 | 0.457 / 0.455 | 3.489 / 1.515 | 4.070 / 1.681 | 4.660 / 1.846 | 3.242 / 2.513 | 4.117 / 1.674 |
| ETTh2 | 336 | 0.471 / 0.475 | 2.723 / 1.340 | 3.875 / 1.763 | 4.028 / 1.688 | 2.544 / 2.591 | 3.434 / 1.549 |
| ETTh2 | 720 | 0.474 / 0.484 | 3.467 / 1.473 | 3.913 / 1.552 | 5.381 / 2.015 | 4.625 / 3.709 | 3.963 / 1.788 |
| ETTm1 | 24 | 0.383 / 0.403 | **0.323 / 0.369** | 0.419 / 0.412 | 0.724 / 0.607 | 1.968 / 1.170 | 0.621 / 0.629 |
| ETTm1 | 48 | 0.454 / 0.453 | 0.494 / 0.503 | 0.507 / 0.583 | 1.098 / 0.777 | 1.999 / 1.215 | 1.392 / 0.939 |
| ETTm1 | 96 | 0.481 / 0.463 | 0.678 / 0.614 | 0.768 / 0.792 | 1.433 / 0.945 | 2.762 / 1.542 | 1.339 / 0.913 |
| ETTm1 | 288 | 0.634 / 0.528 | 1.056 / 0.786 | 1.462 / 1.320 | 1.820 / 1.094 | 1.257 / 2.076 | 1.740 / 1.124 |
| ETTm1 | 672 | 0.606 / 0.542 | 1.192 / 0.926 | 1.669 / 1.461 | 2.187 / 1.232 | 1.917 / 2.941 | 2.736 / 1.555 |
| ETTm2 | 24 | 0.153 / 0.261 | 0.173 / 0.301 | 0.211 / 0.332 | 0.333 / 0.429 | 1.101 / 0.831 | 0.580 / 0.572 |
| ETTm2 | 48 | 0.178 / 0.280 | 0.303 / 0.409 | 0.427 / 0.487 | 0.558 / 0.571 | 2.619 / 1.393 | 0.747 / 0.630 |
| ETTm2 | 96 | 0.255 / 0.339 | 0.365 / 0.453 | 0.768 / 0.642 | 0.658 / 0.619 | 3.142 / 1.365 | 2.041 / 1.073 |
| ETTm2 | 288 | 0.342 / 0.378 | 1.047 / 0.804 | 1.090 / 0.806 | 2.441 / 1.190 | 2.856 / 1.329 | 0.969 / 0.742 |
| ETTm2 | 672 | 0.434 / 0.430 | 3.126 / 1.302 | 2.397 / 1.214 | 3.090 / 1.328 | 3.409 / 1.420 | 2.541 / 1.239 |

Bold marks the one cell where the best is not Autoformer (Informer, ETTm1 at $O$ = 24); everywhere else Autoformer is bold.

- Claims (p. 13): input-96-predict-336 MSE reductions of 55% (1.128→0.505) on ETTh1 and 80% (2.544→0.471) on ETTh2; input-96-predict-288 reductions of 40% (1.056→0.634) on ETTm1 and 66% (0.969→0.342) on ETTm2; "a 60% average MSE reduction".
- The caption lists the lengths as {24, 48, 168, 288, 336, 672, 720} (p. 13), without the 96 used for ETTm1 and ETTm2.
- The ETTm2 rows at 96 equal the ETT row at 96 of Table 1, as the caption says.

### Univariate (Table 2, p. 8)

Input 96; MSE / MAE. Which ETT subset and which variable aren't stated.

| Dataset | $O$ | Autoformer | N-BEATS | Informer | LogTrans | Reformer | DeepAR | Prophet | ARIMA |
|---|---|---|---|---|---|---|---|---|---|
| ETT | 96 | **0.065 / 0.189** | 0.082 / 0.219 | 0.088 / 0.225 | 0.082 / 0.217 | 0.131 / 0.288 | 0.099 / 0.237 | 0.287 / 0.456 | 0.211 / 0.362 |
| ETT | 192 | **0.118 / 0.256** | 0.120 / 0.268 | 0.132 / 0.283 | 0.133 / 0.284 | 0.186 / 0.354 | 0.154 / 0.310 | 0.312 / 0.483 | 0.261 / 0.406 |
| ETT | 336 | **0.154 / 0.305** | 0.226 / 0.370 | 0.180 / 0.336 | 0.201 / 0.361 | 0.220 / 0.381 | 0.277 / 0.428 | 0.331 / 0.474 | 0.317 / 0.448 |
| ETT | 720 | **0.182 / 0.335** | 0.188 / 0.338 | 0.300 / 0.435 | 0.268 / 0.407 | 0.267 / 0.430 | 0.332 / 0.468 | 0.534 / 0.593 | 0.366 / 0.487 |
| Exchange | 96 | 0.241 / 0.387 | 0.156 / 0.299 | 0.591 / 0.615 | 0.279 / 0.441 | 1.327 / 0.944 | 0.417 / 0.515 | 0.828 / 0.762 | **0.112 / 0.245** |
| Exchange | 192 | **0.273 / 0.403** | 0.669 / 0.665 | 1.183 / 0.912 | 1.950 / 1.048 | 1.258 / 0.924 | 0.813 / 0.735 | 0.909 / 0.974 | 0.304 / 0.404 |
| Exchange | 336 | **0.508 / 0.539** | 0.611 / 0.605 | 1.367 / 0.984 | 2.438 / 1.262 | 2.179 / 1.296 | 1.331 / 0.962 | 1.304 / 0.988 | 0.736 / 0.598 |
| Exchange | 720 | **0.991 / 0.768** | 1.111 / 0.860 | 1.872 / 1.072 | 2.010 / 1.247 | 1.280 / 0.953 | 1.894 / 1.181 | 3.238 / 1.566 | 1.871 / 0.935 |

Bold as printed.

- Claims (p. 8): input-96-predict-336, a 14% MSE reduction on ETT "(0.180→0.145)", and 17% on Exchange (0.611→0.508); ARIMA is best at input-96-predict-96 on Exchange "but fails in the long-term setting".
- **Our reading:** the ETT claim says 0.145, but Table 2 prints 0.154 for Autoformer at 336; 0.180→0.154 is a 14% reduction, so the "0.145" looks like a typo.

### Decomposition ablation (Table 3, p. 8; Table 9, p. 15)

Multivariate ETT, input 96, MSE. "Origin" is the original model, "Sep" forecasts pre-decomposed seasonal and trend-cyclical parts with two models, "Ours" adds the progressive decomposition architecture; "Promotion" is "the MSE reduction compared to Origin" (Table 3 caption, p. 8):

| $O$ | Transformer Origin / Sep / Ours | Informer Origin / Sep / Ours | LogTrans Origin / Sep / Ours | Reformer Origin / Sep / Ours | Promotion Sep / Ours |
|---|---|---|---|---|---|
| 96 | 0.604 / 0.311 / **0.204** | 0.365 / 0.490 / **0.354** | 0.768 / 0.862 / **0.231** | 0.658 / 0.445 / **0.218** | 0.069 / 0.347 |
| 192 | 1.060 / 0.760 / **0.266** | 0.533 / 0.658 / **0.432** | 0.989 / 0.533 / **0.378** | 1.078 / 0.510 / **0.336** | 0.300 / 0.562 |
| 336 | 1.413 / 0.665 / **0.375** | 1.363 / 1.469 / **0.481** | 1.334 / 0.762 / **0.362** | 1.549 / 1.028 / **0.366** | 0.434 / 1.019 |
| 720 | 2.672 / 3.200 / **0.537** | 3.379 / 2.766 / **0.822** | 3.048 / 2.601 / **0.539** | 2.631 / 2.845 / **0.502** | 0.079 / 2.332 |

- Table 3 prints the citations as LogTrans[23] and Reformer[26], swapped relative to the reference list ([23] is Reformer, [26] is LogTrans, p. 12).
- "pre-decomposing may even bring negative effect", e.g. Transformer predict-720 and Informer predict-336 (p. 9).
- **Our reading:** the "Promotion" columns match the mean absolute MSE reduction over the four models (e.g. "Ours" at 720: mean of 2.135, 2.557, 2.509, 2.129 is 2.332); the "Sep" value at 96 computes to about 0.072, against 0.069 printed.

Separate prediction with classic decompositions, canonical Transformer backbone, two Transformers (Table 9, p. 15; MSE / MAE):

| Decomposition | 96 | 192 | 336 | 720 |
|---|---|---|---|---|
| STL (Seasonal and Trend decomposition using Loess) | 0.523 / 0.516 | 0.638 / 0.605 | 1.004 / 0.794 | 3.678 / 1.462 |
| Hodrick-Prescott Filter | 0.464 / 0.495 | 0.816 / 0.733 | 0.814 / 0.722 | 2.181 / 1.173 |
| Christiano-Fitzgerald Filter | 0.373 / 0.458 | 0.819 / 0.668 | 1.083 / 0.835 | 2.462 / 1.189 |
| Baxter-King Filter | 0.440 / 0.514 | 0.623 / 0.626 | 0.861 / 0.741 | 2.150 / 1.175 |
| Autoformer (progressive) | **0.255 / 0.339** | **0.281 / 0.340** | **0.339 / 0.372** | **0.422 / 0.419** |

### Auto-Correlation vs self-attention (Table 4, p. 9)

Multivariate ETT; Auto-Correlation in Autoformer replaced by each self-attention; "-" is out of memory. MSE / MAE:

| Mechanism | I=96, O=336 | I=96, O=720 | I=96, O=1440 | I=192, O=336 | I=192, O=720 | I=192, O=1440 | I=336, O=336 | I=336, O=720 | I=336, O=1440 |
|---|---|---|---|---|---|---|---|---|---|
| Auto-Correlation | **0.339 / 0.372** | **0.422 / 0.419** | **0.555 / 0.496** | **0.355 / 0.392** | **0.429 / 0.430** | **0.503 / 0.484** | **0.361 / 0.406** | **0.425 / 0.440** | **0.574 / 0.534** |
| Full Attention | 0.375 / 0.425 | 0.537 / 0.502 | 0.667 / 0.589 | 0.450 / 0.470 | 0.554 / 0.533 | - | 0.501 / 0.485 | 0.647 / 0.491 | - |
| LogSparse Attention | 0.362 / 0.413 | 0.539 / 0.522 | 0.582 / 0.529 | 0.420 / 0.450 | 0.552 / 0.513 | 0.958 / 0.736 | 0.474 / 0.474 | 0.601 / 0.524 | - |
| LSH (locality-sensitive hashing) Attention | 0.366 / 0.404 | 0.502 / 0.475 | 0.663 / 0.567 | 0.407 / 0.421 | 0.636 / 0.571 | 1.069 / 0.756 | 0.442 / 0.476 | 0.615 / 0.532 | - |
| ProbSparse Attention | 0.481 / 0.472 | 0.822 / 0.559 | 0.715 / 0.586 | 0.404 / 0.425 | 1.148 / 0.654 | 0.732 / 0.602 | 0.417 / 0.434 | 0.631 / 0.528 | 1.133 / 0.691 |

Bold as printed.

**Efficiency** (Figure 7, p. 10): in memory (input 96, output 192 to 3072) and running time per step (output 512 to 8192), Auto-Correlation uses the least memory at the longer outputs, and the text claims $\mathcal{O}(L \log L)$ in both (p. 10). **Our reading** of the plot: at output 3072, Auto-Correlation is just under 5 GB against about 14 GB for full attention.

### Sensitivity and input choices (Appendices B–C, pp. 13–14)

**Hyperparameter $c$** (Table 6, p. 14; input-36-predict-48 for ILI, input-96-predict-336 otherwise; MSE / MAE):

| $c$ | ETT | Electricity | Exchange | Traffic | Weather | ILI |
|---|---|---|---|---|---|---|
| 1 | 0.339 / 0.372 | 0.252 / 0.356 | 0.511 / 0.528 | 0.706 / 0.488 | **0.348 / 0.388** | 2.754 / 1.088 |
| 2 | 0.363 / 0.389 | **0.224 / 0.332** | 0.511 / 0.528 | 0.673 / 0.418 | 0.358 / 0.390 | **2.641 / 1.072** |
| 3 | 0.339 / 0.372 | 0.231 / 0.338 | **0.509 / 0.524** | 0.619 / 0.385 | 0.359 / 0.395 | 2.669 / 1.085 |
| 4 | **0.336 / 0.369** | 0.232 / 0.341 | 0.513 / 0.527 | **0.607 / 0.378** | 0.349 / 0.388 | 3.041 / 1.178 |
| 5 | 0.410 / 0.415 | 0.273 / 0.371 | 0.517 / 0.527 | 0.618 / 0.379 | 0.366 / 0.399 | 3.076 / 1.172 |

Bold as printed. "datasets with obvious periodicity tend to have a large factor $c$, such as the ETT and Traffic datasets"; for ILI "the larger factor may bring noises" (p. 13).

**Our reading:** Table 1 reports Weather 336 as 0.359 / 0.395, the $c = 3$ row, and Electricity 336 as 0.231 / 0.338, also $c = 3$; Exchange 336 and ILI 48 also equal the $c = 3$ row, ETT 336 equals both $c = 1$ and $c = 3$, while Traffic 336 in Table 1 (0.622 / 0.337) matches no row of Table 6. The paper doesn't say which $c$ each dataset uses in Table 1.

**Input length** (Table 7, p. 14; horizon 48 for ILI, 336 otherwise; MSE / MAE):

| $I$ | ETT | Electricity |
|---|---|---|
| 96 | **0.339 / 0.372** | 0.231 / 0.338 |
| 192 | 0.355 / 0.392 | **0.200 / 0.316** |
| 336 | 0.361 / 0.406 | 0.225 / 0.335 |
| 720 | 0.419 / 0.430 | 0.226 / 0.346 |

ILI: $I$ = 24, 36, 48, 60 give 3.406 / 1.247, 2.669 / 1.085, **2.656 / 1.075**, 2.779 / 1.091 (Table 7, p. 14).

The caption names "the ETT and Exchange datasets", while the table shows ETT and Electricity (p. 14). The relationship between input length and performance "is dataset-specific" (p. 14).

**Decoder input length** (Table 8, p. 14; ETT, input-96-predict-336): $O$ (no past) 0.360 / 0.383, 3029 MB; $\frac{I}{2} + O$ (half past) 0.339 / 0.372, 3271 MB; $I + O$ (full past) **0.333 / 0.369**, 3599 MB.

### COVID-19 (Table 11, p. 17)

Input 7, MSE / MAE:

| Country | $O$ | Autoformer | Informer | LogTrans | Reformer | Transformer |
|---|---|---|---|---|---|---|
| 1 | 7 | **0.110 / 0.213** | 0.168 / 0.323 | 0.190 / 0.311 | 0.219 / 0.312 | 0.156 / 0.254 |
| 1 | 15 | **0.168 / 0.264** | 0.443 / 0.482 | 0.229 / 0.361 | 0.276 / 0.403 | 0.289 / 0.382 |
| 1 | 30 | **0.261 / 0.319** | 0.443 / 0.482 | 0.311 / 0.356 | 0.276 / 0.403 | 0.362 / 0.444 |
| 2 | 7 | **1.747 / 0.891** | 1.806 / 0.969 | 1.834 / 1.013 | 2.403 / 1.071 | 1.798 / 0.955 |
| 2 | 15 | **1.749 / 0.905** | 1.842 / 0.969 | 1.829 / 1.004 | 2.627 / 1.111 | 1.830 / 0.999 |
| 2 | 30 | **1.749 / 0.903** | 2.087 / 1.116 | 2.147 / 1.106 | 3.316 / 1.267 | 2.190 / 1.172 |

The text calls the prediction lengths "1, 2.1, 4.3 times the input length" (p. 17).

## Assumptions and limitations

- **Periodicity is assumed useful:** Auto-Correlation selects delays by autocorrelation (p. 5). The authors still report gains on Exchange, "without obvious periodicity" (p. 8; Appendix E.2, p. 16).
- **The reported model is the speedup version,** which shares one set of lags across a whole batch in training (p. 18; Algorithm 3, p. 20), on the stated assumption that a batch holds samples from one dataset (p. 18).
  - **Our reading:** a batch mixing datasets (joint training) breaks that assumption.
- **Failure cases:** "we do not find exceptional failure cases"; with random data or "extremely weak temporal coherence, Autoformer and any other models may degenerate" (p. 18).
- **Normalization isn't described** for the six benchmarks (only the COVID-19 data is "normalized", p. 16), so the scale of the MSE and MAE values can't be read from the paper.
- **Univariate setting underspecified:** the target variable and the ETT subset of Table 2 aren't stated (p. 8).
- **Hyperparameters per dataset:** $c$ is "in the range of 1 to 3" (p. 7); the value used for each Table 1 entry isn't given.
- **Baseline settings:** all Transformer baselines use 2 encoder and 1 decoder layers and Informer's embedding and generation (p. 18), so their numbers are not those of their own papers.
- **Inconsistencies as printed:** the univariate 0.145 vs 0.154 (p. 8); swapped citation numbers in Table 3 (p. 8); the Table 7 caption naming Exchange (p. 14); the Table 5 caption's list of lengths (p. 13); ETT described as 15-minute only (p. 7); Electricity "2012 to 2014" vs the UCI name (p. 7); the decoder's mean placeholder computed over $\mathcal{X}_{\mathrm{en}}$ (p. 4) or its latter half (Algorithm 1, p. 19); the Exchange reduction printed as 61% (p. 8), where 1.357→0.509 computes to 62%; Traffic's Table 1 result at 336 matching no row of Table 6 (pp. 7, 14).

## Relevance to this thesis

**Our reading:**

- **The dataset reference for long-term forecasting:** this is the paper that describes the six-dataset benchmark (ETT, Electricity, Exchange, Traffic, Weather, ILI) with its sources, intervals, periods and the 6:2:2 / 7:1:2 chronological splits (pp. 6–7).
  - It is the citation for Weather and ILI, which have no other source in our notes; Weather is described only as "recorded every 10 minutes for 2020 whole year" with 21 indicators (p. 7).
  - Gaps we must fill ourselves and document: number of variables of ETT and ILI, series lengths, normalization, the Weather location, and licenses.
- **Protocol to reuse:** input 96 (ILI 36), horizons 96/192/336/720 (ILI 24/36/48/60), MSE and MAE, three runs (p. 7).
- **Several datasets with different numbers of variables** (21 for Weather, 321 for Electricity, 8 for Exchange, p. 7): for merging across datasets, the input and output layers would have to differ per dataset or be made channel-independent; the paper trains one model per dataset.
- **Batch-shared lags** (p. 18): if Autoformer is used as a backbone, joint training on mixed batches changes the speedup Auto-Correlation's behavior; the effect is untested here.
- **The decomposition idea** (Equation 1, p. 3) is a cheap, parameter-free block; its moving average of 25 steps means different time spans on 10-minute, hourly and weekly data.

## Quotes worth keeping

> "Here is a description of the six experiment datasets: (1) *ETT* [48] dataset contains the data collected from electricity transformers, including load and oil temperature that are recorded every 15 minutes between July 2016 and July 2018." (pp. 6–7)

> "(5) *Weather*³ is recorded every 10 minutes for 2020 whole year, which contains 21 meteorological indicators, such as air temperature, humidity, etc." (p. 7)

> "We follow standard protocol and split all datasets into training, validation and test set in chronological order by the ratio of 6:2:2 for the ETT dataset and 7:1:2 for the other datasets." (p. 7)

> "All the experiment results of this paper are from the speedup version." (p. 18)

> "Especially for the training phase, we average the autocorrelation within a batch to simplify the learned lags. This design speeds up Auto-Correlation and performs as normalization to obtain a global judgment of the learned lags because the series within a batch are samples from the same time-series dataset." (p. 18)

> "Note that our proposed series-wise aggregation can provide enough sequential information. Thus, we do not employ the position embedding as other baselines but keep the value embedding and time stamp embedding." (p. 18)
