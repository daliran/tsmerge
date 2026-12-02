# Forecasting models

**In one sentence:** deep forecasting models come in a few families (multilayer perceptrons, recurrent, convolutional and transformer networks, and lately foundation models), each with its own way of reading the past; for long horizons, a line of ever more complex transformers was challenged by a one-layer linear model, and every new model is now compared with such simple baselines.

- **Builds on:**
  - [Fourier transform](../../signals/fourier-transform.md)
  - [Transformers](../../models/transformers.md)
  - [Forecasting](../tasks/forecasting.md)
  - [Normalization in time series](../data-preparation/normalization.md)
  - [Tokens and patching](tokens-and-patching.md)
- **Used by:** the [method](../../../method/README.md).

## Words used here

- **Look-back** $L$ and **horizon** $H$: how many past steps the model is given, and how many future steps it must produce ([forecasting](../tasks/forecasting.md#the-task)).
- **Long-term forecasting:** in the common benchmarks, horizons of 96 to 720 steps from a look-back of 96 ([wang2026deep](../../../literature/wang2026deep.md), p. 12).
- **Iterated multi-step (IMS):** "learns a single-step forecaster and iteratively applies it to obtain multi-step predictions", each prediction fed back as input.
- **Direct multi-step (DMS):** "directly optimizes the multi-step forecasting objective at once": all $H$ steps come out together.
- **Baseline:** a simple method every new model must beat to be worth its cost.

(IMS and DMS: [Zeng et al., 2022][dlinear], p. 2.)

## The idea

Every forecasting model answers the same question: given the last $L$ steps, what are the next $H$? The families differ in **how they read the past**, and so in what comes easily to them:

- read it all at once, as one list of numbers, and map it to the future (**MLP**, multilayer perceptron);
- read it one step at a time, keeping a running memory (**RNN**, recurrent neural network);
- slide small filters along it to catch local shapes (**CNN**, convolutional neural network);
- cut it into tokens and let every token look at every other (**transformer**).

An everyday comparison: predicting tomorrow's traffic from last month's. You could lay the whole month out and weigh every day (MLP); go through it day by day, keeping notes (RNN); look for recurring short patterns such as the Monday rush (CNN); or compare every week with every other to find the ones that matter (transformer).

## The families

The TSLib (Time-Series-Library) survey groups deep time-series models by their backbone into MLP-, RNN-, CNN-, GNN- (graph neural network) and transformer-based ([wang2026deep](../../../literature/wang2026deep.md), p. 5).

| Family | How it reads the past | Examples | In the TSLib benchmark |
|---|---|---|---|
| **MLP and linear** | layers map the past values directly to the future values | N-BEATS, DLinear, TiDE | good at forecasting, "less effective" elsewhere; among the most efficient |
| **RNN** | "summarize the past information compactly in internal memory states and recursively update themselves" | LSTNet, DeepAR; state space models such as Mamba | good on anomaly detection, "limited effectiveness" overall; Mamba among the most efficient |
| **CNN** | "convolutional filters are used to capture local temporal features" | TCN, SCINet, TimesNet | "excel in classification, imputation, and anomaly detection"; much slower to train |
| **GNN** | channels as the nodes of a graph, linked where they influence each other | StemGNN | behind the other backbones on every task |
| **Transformer** | tokens that attend to each other; the token choice is the main design decision | Informer, Autoformer, PatchTST, iTransformer | best at forecasting; "highly competitive" across tasks |

(Families, examples and benchmark findings from [wang2026deep](../../../literature/wang2026deep.md), pp. 5–10, 13, Figure 10 for GNN; the RNN and CNN quotes from [Zeng et al., 2022][dlinear], Appendix A, p. 9.)

### MLP and linear models

The simplest family: the look-back, a list of $L$ numbers, goes through one or more linear layers that output $H$ numbers. The idea comes from classical autoregressive models, where the output depends linearly on past values ([wang2026deep](../../../literature/wang2026deep.md), pp. 5–6).

- **N-BEATS** stacks blocks; each block explains part of the input (a "backcast"), passes on what it couldn't explain, and adds its own piece of forecast; the forecasts of all blocks are summed ([wang2026deep](../../../literature/wang2026deep.md), p. 4, Eq. 3).
- **DLinear** is "a simple linear regression in the raw space" after splitting the input into trend and remainder ([below](#the-simple-baselines)).

### RNN models

An RNN reads one step at a time and updates a memory. That fits the order of time naturally, but has two known costs:

- **long memories are hard to learn:** much of the work on recurrent forecasters addresses "vanishing gradients", the signal from distant steps fading during training ([wang2026deep](../../../literature/wang2026deep.md), p. 6);
- **one step at a time:** RNN forecasters are iterated multi-step methods, "known to suffer from significant error accumulation effects" over long horizons ([Zeng et al., 2022][dlinear], pp. 2, 9).

**State space models** are a recent branch: Mamba uses "a simple selection mechanism that parameterizes the SSM parameters based on input" (SSM: state space model), with a cost linear in the sequence length ([wang2026deep](../../../literature/wang2026deep.md), p. 7).

### CNN models

A convolution slides a small filter along the series and responds to a local shape (a rise, a peak) wherever it appears. Stacking filters, or spacing their taps (dilated convolutions, as in WaveNet), widens what each output sees ([wang2026deep](../../../literature/wang2026deep.md), p. 7).

**TimesNet** turns the problem around. It finds the strongest periods of the input with the fast Fourier transform ([Fourier transform](../../signals/fourier-transform.md#finding-periods-in-a-time-based-signal)), then folds the 1D series into a 2D table, one row per period, so that a 2D convolution sees at once the change within a period and the change between periods ([wu2023timesnet](../../../literature/wu2023timesnet.md), pp. 2–5). A daily rhythm, for instance, becomes a table of days × hours.

### Transformer models

What a transformer forecaster is depends mostly on what it takes as one token: a step, a patch or a whole channel ([tokens and patching](tokens-and-patching.md)). In the TSLib benchmark, iTransformer and PatchTST are the best forecasters, and the survey concludes that tokenization "is the key to unlocking the capacity of Transformer-based models" ([wang2026deep](../../../literature/wang2026deep.md), p. 13).

### Foundation models, briefly

Time-series foundation models are pre-trained once on massive collections of series ([wang2026deep](../../../literature/wang2026deep.md), p. 14), then used on new series, also without any further training (zero-shot) ([anon2026when](../../../literature/anon2026when.md), p. 5). In one comparison of five families, four cut the series into patches, and "the majority of TSFMs support only univariate inputs natively" ([anon2026when](../../../literature/anon2026when.md), p. 2; Table 1, p. 4; TSFM: time-series foundation model). The [foundation models](../../learning/foundation-models.md) doc covers them, including what they can't do yet.

## The long-horizon lineage

Long-term forecasting, with horizons of hundreds of steps, drove a run of transformer designs, then a reckoning.

![A timeline from 2018 to 2024 with one row per family. RNN: LSTNet 2018, DeepAR 2020. CNN: TCN 2018, SCINet 2022, TimesNet 2023. MLP and linear: N-BEATS 2019, DLinear 2022 preprint. Transformer point-wise: LogTrans 2019, Informer 2021, Pyraformer 2022. Transformer patch-wise: Autoformer 2021, PatchTST 2023, Crossformer 2023. Transformer series-wise: iTransformer 2024. A shaded band in 2022 marks the linear baselines challenging transformers](assets/model-lineage.png)

Each model sits at the year of its paper as cited in the iTransformer and DLinear papers; DLinear sits at its 2022 preprint (it was published in 2023), since that is the version the 2023 papers answered.

**1. Cheaper attention (2019–2022).** The first long-horizon transformers attacked attention's cost, which grows with the square of the length ([Zeng et al., 2022][dlinear], pp. 2–3):

- **LogTrans** and **Informer** brought it down to about $L \log L$ (a sparse attention pattern; keeping only the most informative queries);
- **Pyraformer** and **FEDformer** to about $L$ (attention across several scales; working on a few Fourier components);
- **Autoformer** replaced attention with an auto-correlation between sub-series, and split the input into trend and seasonal parts;
- **Informer** also dropped the step-by-step decoder for a direct multi-step output.

**2. The linear challenge (2022).** Zeng et al. asked "Are Transformers Effective for Time Series Forecasting?" and answered with "embarrassingly simple" one-layer linear models: "LTSF-Linear outperforms existing complex Transformer-based models in all cases, and often by a large margin (20% ∼ 50%)" on nine benchmarks (LTSF: long-term time series forecasting) ([Zeng et al., 2022][dlinear], p. 2). They also found that the transformers did not get better with a longer look-back, which the authors read as a sign that they "tend to overfit temporal noises instead of extracting temporal information" ([Zeng et al., 2022][dlinear], p. 5).

**3. The answer (2023–2024).** The next transformers changed what a token is, not the attention:

- **PatchTST** used patches and channel independence, and claimed to "confirm that Transformer is actually effective for time series forecasting" ([Nie et al., 2023][patchtst], p. 2);
- **iTransformer** made each channel a token: "it is not that Transformer is ineffective for time series forecasting, but rather it is improperly used" ([Liu et al., 2024][itransformer], p. 2).

## The simple baselines

A new forecasting model is credible only if it beats methods anyone could write in a few lines.

| Baseline | What it predicts | Weights |
|---|---|---|
| **Repeat** (closest repeat) | the last value of the look-back, for every future step | none |
| **Linear** | each future step as a weighted sum of the $L$ past steps: $\hat{\mathbf{x}} = W\mathbf{x}$, with $W$ of size $H \times L$ | $HL$ |
| **NLinear** | subtracts the last value, applies Linear, adds it back: "a simple normalization for the input sequence", meant for distribution shift | $HL$ |
| **DLinear** | splits the input with a moving average of 25 steps into trend and remainder, applies one Linear to each, sums the two | $2HL$ |

(All from [Zeng et al., 2022][dlinear], pp. 4, 9. Each channel goes through the same weights on its own: the model "does not model any spatial correlations", p. 4.)

### A worked example: what one linear layer can express

A linear layer can only weigh past values, yet the right weights already give two classic forecasts:

- **Continue a straight line:** put weight $2$ on the last value and $-1$ on the one before. From $\ldots, 5, 7$: $2 \times 7 - 1 \times 5 = 9$. The line continues.
- **Repeat the last season:** in an hourly series with a daily rhythm, put weight $1$ on the value 24 steps back, 0 elsewhere: tomorrow at 9:00 is predicted as today at 9:00.

That is the bet behind the linear baselines: long-term forecasting "is only feasible for those time series with a relatively clear trend and periodicity", and "linear models can already extract such information" ([Zeng et al., 2022][dlinear], p. 2).

**How small it is.** With the look-back the authors use for it, $L = 336$, and a horizon $H = 96$, DLinear has $2 \times 96 \times 336 = 64{,}512$ weights ([Zeng et al., 2022][dlinear], p. 9, for $2HL$ and $L = 336$).

### A small DLinear, fitted for real

![Top: a 96-step input window of a synthetic hourly series with a trend and a daily rhythm, and its trend, a 25-step moving average. Middle: the remainder, the window minus the trend, a clean daily wave. Bottom: the window, what really happened in the next 48 steps, the DLinear-style forecast, which follows the daily wave (MSE 0.09), and repeating the last value, a flat line (MSE 0.63)](assets/dlinear-toy.png)

The figure fits a DLinear-style model by least squares on a synthetic series (a slow rise, a daily rhythm and noise), with $L = 96$ and $H = 48$, and uses it on a window from the end of the series:

- **Top and middle:** the moving average keeps the slow level; the remainder keeps the daily wave.
- **Bottom:** the two linear maps together reproduce the daily wave in the horizon, with a mean squared error (MSE) of 0.09; repeating the last value gives 0.63. On a series made of trend and rhythm, a linear model is all it takes.

### How the baselines did

On the nine benchmarks of the DLinear paper, at horizon 96 ([Zeng et al., 2022][dlinear], Table 2, p. 5):

- **Electricity:** DLinear 0.140 MSE, FEDformer, the best transformer then, 0.193.
- **Exchange rates,** a series with no rhythm: Repeat reached 0.081, as good as DLinear (0.081), and beat every transformer (FEDformer 0.148). The authors attribute it to transformers predicting wrong trends, overfitting "toward sudden change noises" in training ([Zeng et al., 2022][dlinear], p. 4).

## What a large benchmark finds

The TSLib benchmark trains 13 models under the same protocol and reports each model's average over the long-term forecasting datasets ([wang2026deep](../../../literature/wang2026deep.md), pp. 12–13):

![Two bar charts of the average long-term forecasting MSE of 13 models. Look-back fixed at 96: iTransformer 0.342 best, then N-BEATS 0.371, PatchTST 0.373, TimesNet 0.381, FEDformer 0.403, DLinear 0.414, down to Crossformer 0.559 and SCINet 0.589. Look-back searched among 96, 192, 336 and 512: PatchTST 0.305 best, then N-BEATS 0.313, iTransformer 0.317, DLinear 0.332, TiDE 0.352, TimesNet 0.362, SCINet 0.369, down to Crossformer 0.490](assets/benchmark-bars.png)

- **Transformers lead,** iTransformer with a short look-back, PatchTST with a searched one.
- **Simple models stay close:** N-BEATS is second in both settings; DLinear is fourth once the look-back is searched (0.332 against PatchTST's 0.305).
- **The look-back changes the ranking:** SCINet goes from last (0.589) to seventh (0.369), DLinear from 0.414 to 0.332. The authors warn that long-term results are "highly dependent on the historical length of the input series" ([wang2026deep](../../../literature/wang2026deep.md), p. 12).

(Values as printed on the bars of Figure 9, p. 12 of the survey; reading the ranks is ours.)

## Limits of these comparisons

- **Averages only:** the benchmark prints averages over datasets, without per-dataset numbers or a spread over repeated runs ([wang2026deep](../../../literature/wang2026deep.md), p. 12); small gaps such as 0.305 against 0.313 may not be real differences ([comparing results](../../evaluation/comparing-results.md)).
- **The setup matters as much as the model:** look-back length, as shown above, and whether each window is normalized. Per-window normalization ([normalization in time series](../data-preparation/normalization.md#once-or-for-every-window)) is part of many of these models, PatchTST's included ([Nie et al., 2023][patchtst], p. 5), so a comparison should say whether each model used it.
- **One task at a time:** a model best at forecasting is not best everywhere. MLP models "appear to be less effective in other types of tasks, which require the model to learn more informative representations" ([wang2026deep](../../../literature/wang2026deep.md), p. 13).

## Key points

- Deep forecasters come in families by how they read the past: **MLP and linear** (map the past to the future), **RNN** (step by step with a memory), **CNN** (local filters; TimesNet folds the series by its periods), **transformer** (tokens attending to each other), plus **foundation models** pre-trained on many series.
- **The long-horizon lineage:** transformers with cheaper attention (Informer, Autoformer, FEDformer), then a one-layer linear model beat them on nine benchmarks, then transformers with better tokens (PatchTST, iTransformer) took the lead back.
- **Baselines:** Repeat, Linear, NLinear and DLinear; a single $H \times L$ matrix already continues a trend or repeats a season.
- **In the TSLib benchmark,** transformers are best at forecasting, but N-BEATS and DLinear stay close, and the look-back length reorders the ranking.
- **Results depend on the setup** (look-back, normalization) and are averages; compare with care.

## Sources

- Zeng, A., Chen, M., Zhang, L., & Xu, Q. (2022), [Are Transformers Effective for Time Series Forecasting?][dlinear], arXiv:2205.13504 (v3), published at AAAI 2023 (as cited by Liu et al., 2024): IMS and DMS (p. 2), the hypothesis and the main finding (p. 2), the transformer lineage and its complexities (pp. 1–3), Linear, NLinear and DLinear (p. 4), the Repeat baseline and the Exchange result (p. 4), Table 2 (p. 5), longer look-backs (p. 5), RNN and CNN forecasters, parameter counts, kernel size and look-back (Appendix, p. 9). Read on 2026-12-02.
- Nie, Y., Nguyen, N. H., Sinthong, P., & Kalagnanam, J. (2023), [A Time Series is Worth 64 Words: Long-term Forecasting with Transformers][patchtst], ICLR 2023, arXiv:2211.14730 (v2): the answer to the linear challenge (p. 2), instance normalization (p. 5). Read on 2026-12-02.
- Liu, Y., Hu, T., Zhang, H., Wu, H., Wang, S., Ma, L., & Long, M. (2024), [iTransformer: Inverted Transformers are Effective for Time Series Forecasting][itransformer], ICLR 2024, arXiv:2310.06625 (v4): "improperly used" (p. 2); its reference list for the years of the models in the timeline. Read on 2026-12-02.
- [wang2026deep](../../../literature/wang2026deep.md): the families and their models (pp. 4–10), Mamba (p. 7), benchmark protocol and Figure 9 (p. 12), findings and efficiency (p. 13), foundation models (p. 14).
- [wu2023timesnet](../../../literature/wu2023timesnet.md): TimesNet's periods and 2D reshaping (pp. 2–5).
- [anon2026when](../../../literature/anon2026when.md): foundation models, univariate input, patching and zero-shot use (p. 2; Table 1, p. 4; p. 5).

[dlinear]: https://arxiv.org/abs/2205.13504
[patchtst]: https://arxiv.org/abs/2211.14730
[itransformer]: https://arxiv.org/abs/2310.06625
