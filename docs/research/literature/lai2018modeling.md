# lai2018modeling — Modeling Long- and Short-Term Temporal Patterns with Deep Neural Networks

- **Status:** verified (2026-12-04): checked against the paper by an independent agent (about 230 claims: 0 misstatements, 0 unsourced details, 0 wrong pages, 3 misleading omissions, all fixed)
- **Reference:** Lai, Chang, Yang, Liu; SIGIR 2018 (the 41st International ACM SIGIR Conference on Research and Development in Information Retrieval, where ACM is the Association for Computing Machinery and SIGIR its Special Interest Group on Information Retrieval), pp. 95–104; DOI 10.1145/3209978.3210006; arXiv 1703.07015 ([references.bib](references.bib); pages, DOI and full venue name come from Crossref, not from the PDF, which prints only "SIGIR'18, July 2018, Ann Arbor, MI, USA" and a placeholder DOI "https://doi.org/10.475/123_4", p. 1)
- **Version read:** arXiv v3 (18 Apr 2018), 11 pages: main text pp. 1–8, references pp. 8–11 (Figures 5–7 on pp. 9–10, between the references)
- **Read:** all 11 pages; Table 2 (p. 7) also at scale 3. The bar charts of Figure 5 (p. 9) and the plots of Figures 1, 3, 4, 6, 7 were looked at, not transcribed
- **Code:** none given: the paper says "All the data and experiment codes are available online" (p. 1, p. 5), but its footnote reads "the link is anonymous due to the double blind policy" and no link is printed (footnote 2, p. 5)

## In one paragraph

The paper proposes LSTNet (Long- and Short-term Time-series network), a deep model for multivariate time-series forecasting (p. 1).

It combines:

- a convolutional layer for short-term local patterns across time and variables (p. 3);
- a recurrent layer with GRU (Gated Recurrent Unit) cells for longer dependencies (p. 3);
- a **Recurrent-skip** layer that links hidden states one period apart, to capture very long periodic patterns such as daily cycles (p. 4), or, as an alternative, a temporal attention layer (p. 4);
- an autoregressive (AR) linear component added in parallel, against the insensitivity of neural networks to the scale of the input (p. 4).

It introduces four benchmark datasets, **Traffic, Solar-Energy, Electricity and Exchange-Rate** (Table 1, p. 6), and reports that LSTNet beats the baselines on the three datasets with clear periodic patterns, most of all at long horizons, while being slightly worse than AR and ridge regression on Exchange-Rate, which has no such patterns (pp. 6–7; Table 2, p. 7).

## Problem

**Multivariate forecasting with mixed short- and long-term repeating patterns** (p. 1).

- Real series often mix short-term and long-term repeating patterns, e.g. the daily and weekly patterns of a freeway's hourly occupancy rate (Figure 1, p. 2; p. 1).
- Traditional autoregressive methods "fall short in this aspect, as most of them do not distinguish the two kinds of patterns nor model their interactions explicitly and dynamically" (p. 1).

**Setting** (Section 3.1, p. 3):

- a fully observed series $Y = \{\boldsymbol{y}_1, \boldsymbol{y}_2, \dots, \boldsymbol{y}_T\}$ with $\boldsymbol{y}_t \in \mathbb{R}^n$, $n$ the number of variables;
- the goal is to predict $\boldsymbol{y}_{T+h}$, with $h$ "the desirable horizon ahead of the current time stamp", in a **rolling forecasting fashion**: to predict $\boldsymbol{y}_{T+h+1}$, the observations up to $\boldsymbol{y}_{T+1}$ are available;
- the input at time stamp $T$ is $X_T = \{\boldsymbol{y}_1, \dots, \boldsymbol{y}_T\} \in \mathbb{R}^{n \times T}$.

The horizon is chosen by the application: hours to a day for traffic, "even seconds/minutes-ahead" for stock market data (p. 3).

## Method

### Convolutional component (Section 3.2, p. 3)

- A convolution **without pooling**; filters of width $\omega$ and height $n$ (the number of variables).
- The $k$-th filter sweeps the input matrix $X$ (Equation 1, p. 3):

$$h_k = \mathrm{RELU}(W_k * X + b_k), \qquad \mathrm{RELU}(x) = \max(0, x)$$

- $*$ is the convolution; each $h_k$ is made of length $T$ by zero-padding on the left of $X$.
- Output: a matrix of size $d_c \times T$, $d_c$ the number of filters.

### Recurrent component (Section 3.3, pp. 3–4)

The convolution output feeds both the Recurrent and the Recurrent-skip components (p. 3).

A GRU layer with RELU as the hidden update activation (Equation 2, p. 3):

$$
\begin{aligned}
r_t &= \sigma(x_t W_{xr} + h_{t-1} W_{hr} + b_r) \\
u_t &= \sigma(x_t W_{xu} + h_{t-1} W_{hu} + b_u) \\
c_t &= \mathrm{RELU}(x_t W_{xc} + r_t \odot (h_{t-1} W_{hc}) + b_c) \\
h_t &= (1 - u_t) \odot h_{t-1} + u_t \odot c_t
\end{aligned}
$$

- $\odot$ is the element-wise product, $\sigma$ the sigmoid, $x_t$ the layer's input at time $t$ (p. 4).
- RELU instead of tanh: "we empirically found RELU leads to more reliable performance, through which the gradient is easier to back propagate" (p. 4).

### Recurrent-skip component (Section 3.4, p. 4)

- GRU and LSTM (Long Short Term Memory) "usually fail to capture very long-term correlation in practice" because of vanishing gradients (p. 4).
- Idea: as in seasonal forecasting, use the value at the same hour on past days; skip-links connect the current hidden cell to the hidden cells "in the same phase in adjacent periods" (p. 4).
- Equation 3 (p. 4), with $p$ "the number of hidden cells skipped through":

$$
\begin{aligned}
r_t &= \sigma(x_t W_{xr} + h_{t-p} W_{hr} + b_r) \\
u_t &= \sigma(x_t W_{xu} + h_{t-p} W_{hu} + b_u) \\
c_t &= \mathrm{RELU}(x_t W_{xc} + r_t \odot (h_{t-p} W_{hc}) + b_c) \\
h_t &= (1 - u_t) \odot h_{t-p} + u_t \odot c_t
\end{aligned}
$$

- $p$ is easy to set for clearly periodic data ("e.g. $p = 24$ for the hourly electricity consumption and traffic usage datasets") and must be tuned otherwise (p. 4).
- A dense layer combines the Recurrent state $h^R_t$ and the last $p$ Recurrent-skip states (Equation 4, p. 4):

$$h^D_t = W^R h^R_t + \sum_{i=0}^{p-1} W^S_i h^S_{t-i} + b$$

- $h^D_t$ is the prediction of the neural-network part at time $t$ (p. 4).

### Temporal attention layer, the alternative to skip (Section 3.5, p. 4)

- For non-seasonal series, or a period that changes over time, where a fixed $p$ is unfavorable.
- Attention weights at time $t$: $\boldsymbol{\alpha}_t = \mathrm{AttnScore}(H^R_t, h^R_{t-1})$, with $\boldsymbol{\alpha}_t \in \mathbb{R}^q$ and $H^R_t = [h^R_{t-q}, \dots, h^R_{t-1}]$ the stacked RNN (recurrent neural network) hidden states.
  - $\mathrm{AttnScore}$ is "some similarity functions such as dot product, cosine, or parameterized by a simple multi-layer perceptron"; which one is used isn't stated.
- Output: $h^D_t = W[\boldsymbol{c}_t; h^R_{t-1}] + b$, with the context vector $\boldsymbol{c}_t = H_t \boldsymbol{\alpha}_t$.

### Autoregressive component (Section 3.6, p. 4)

- Problem: "the scale of outputs is not sensitive to the scale of inputs" for the non-linear network; in real data whose scale changes "in a non-periodic manner", this lowers accuracy (p. 4).
- Similar in spirit to highway networks, the prediction is split into a linear AR part and a non-linear part (p. 4).
- AR with input window $q^{ar}$, **the same coefficients shared by all dimensions**, $W^{ar} \in \mathbb{R}^{q^{ar}}$, $b^{ar} \in \mathbb{R}$ (Equation 5, p. 4):

$$h^L_{t,i} = \sum_{k=0}^{q^{ar}-1} W^{ar}_k \boldsymbol{y}_{t-k,i} + b^{ar}$$

- Final prediction (Equation 6, p. 4):

$$\hat{Y}_t = h^D_t + h^L_t$$

### Objective (Section 3.7, pp. 4–5)

- Squared error (Equation 7, p. 4), with $\Theta$ the parameters, $\Omega_{Train}$ the training time stamps and $h$ the horizon:

$$\min_{\Theta} \sum_{t \in \Omega_{Train}} \lVert Y_t - \hat{Y}_{t-h} \rVert_F^2$$

- Because linear SVR (support vector regression) beats linear ridge regression on some datasets, its objective (Equation 8, p. 5) is also used; with $\epsilon = 0$ it reduces to an absolute (L1) loss (Equation 9, p. 5):

$$\min_{\Theta} \sum_{t \in \Omega_{Train}} \sum_{i=0}^{n-1} \lvert Y_{t,i} - \hat{Y}_{t-h,i} \rvert$$

- The L1 loss "is more robust to the anomaly in the real time series data"; the validation set decides between Equation 7 and Equation 9 (p. 5).
- Keeping $\epsilon$ is left "for future study" (footnote 1, p. 5).

### Optimization (Section 3.8, p. 5)

- Tunable window $q$: the input at time $t$ is $X_t = \{\boldsymbol{y}_{t-q+1}, \dots, \boldsymbol{y}_t\}$.
- Forecasting becomes regression on pairs $\{X_t, Y_{t+h}\}$, solved with SGD (stochastic gradient descent) or variants such as Adam (p. 5).

## Experimental setup

### Datasets (Section 4.3, pp. 5–6)

"We used four benchmark datasets which are publicly available" (p. 5).

**Table 1** (p. 6), copied exactly; caption: "Dataset Statistics, where $T$ is length of time series, $D$ is number of variables, $L$ is the sample rate."

| Datasets | $T$ | $D$ | $L$ |
|---|---|---|---|
| Traffic | 17,544 | 862 | 1 hour |
| Solar-Energy | 52,560 | 137 | 10 minutes |
| Electricity | 26,304 | 321 | 1 hour |
| Exchange-Rate | 7,588 | 8 | 1 day |

**Traffic** (p. 5, footnote 3):

- What: "the road occupancy rates (between 0 and 1) measured by different sensors on San Francisco Bay area freeways".
- Who and when: "A collection of 48 months (2015-2016) hourly data from the California Department of Transportation".
- Source printed: http://pems.dot.ca.gov (footnote 3).
- Size: 17,544 time steps, 862 variables, hourly (Table 1, p. 6).
- Figure 1 (p. 2) shows the hourly occupancy rate of one road in the Bay Area for 2 weeks, with daily (morning and evening peaks) and weekly (workday and weekend) patterns (p. 1); the paper doesn't say whether that road is one of the Traffic dataset's sensors.
- Autocorrelation shows a daily (every 24 hours) and a weekly (every 7 days) pattern (Figure 3a, p. 6; p. 6).
- **Our reading:** "48 months" and "2015-2016" disagree; 17,544 hours is exactly 731 days, i.e. the two years 2015 and 2016 (2016 being a leap year), so 24 months fits Table 1 and "48 months" looks like a typo.

**Exchange-Rate** (p. 5):

- What: "the collection of the daily exchange rates of eight foreign countries including Australia, British, Canada, Switzerland, China, Japan, New Zealand and Singapore ranging from 1990 to 2016".
- Size: 7,588 time steps, 8 variables, daily (Table 1, p. 6).
- **No source link** is printed for it, unlike the other three; nor the reference currency the rates are quoted against.
- Autocorrelation: "we hardly see any repetitive long-term patterns, expect some short-term local continuity" (p. 6; Figure 3d, p. 6).
- **Our reading:** 7,588 daily points over 1990–2016 is fewer than the calendar days in that span; the paper says neither which days are included (e.g. business days only) nor the exact start and end dates.

**Solar-Energy** (p. 5, footnote 4):

- "the solar power production records in the year of 2006, which is sampled every 10 minutes from 137 PV plants in Alabama State" (PV: photovoltaic).
- Source printed: http://www.nrel.gov/grid/solar-power-data.html (footnote 4).
- 52,560 time steps, 137 variables, 10 minutes (Table 1, p. 6).
- **Our reading:** 52,560 = 365 days × 144 ten-minute steps, so one full year.

**Electricity** (p. 5, footnote 5):

- "The electricity consumption in kWh was recorded every 15 minutes from 2012 to 2014, for n = 321 clients. We converted the data to reflect hourly consumption".
- Source printed: https://archive.ics.uci.edu/ml/datasets/ElectricityLoadDiagrams20112014 (footnote 5).
- 26,304 time steps, 321 variables, 1 hour after conversion (Table 1, p. 6).
- Daily and weekly patterns as in Traffic (p. 6; Figure 3c, p. 6).
- **Our reading:** 26,304 hours is exactly 1,096 days, the three years 2012–2014 (2012 being a leap year). How the 15-minute values are turned into hourly ones (sum or mean) isn't stated.

**Split, preprocessing and availability:**

- "All datasets have been split into training set (60%), validation set (20%) and test set (20%) in chronological order" (p. 5).
- "To facilitate future research in multivariate time series forecasting, we publicize all raw datasets and the one after preprocessing in the website" (p. 5); the website's address isn't given in this version (footnote 2, p. 5).
- The only preprocessing described is the hourly conversion of Electricity (p. 5). **Not stated:** any normalization or scaling, handling of missing values, or how windows are drawn at the split boundaries.
- No license is stated for any dataset.
- No labels: these are forecasting datasets.

**Autocorrelation used to characterize the datasets** (p. 6):

$$R(\tau) = \frac{\mathbb{E}[(X_t - \mu)(X_{t+\tau} - \mu)]}{\sigma^2}$$

computed with "the empirical unbiased estimator", on "some randomly selected variables" (Figure 3, p. 6).

- Traffic, Solar-Energy and Electricity show repetitive patterns with high autocorrelation; Exchange-Rate does not (p. 6).
- **Our reading:** all four panels of Figure 3 label the x-axis "Time Lag (Hours)", including Solar-Energy (10-minute samples) and Exchange-Rate (daily samples, lags up to 8,000).

### Methods compared (Section 4.1, p. 5)

Nine methods (p. 5):

- **AR:** autoregressive model, "equivalent to the one dimensional VAR model";
- **LRidge:** VAR (vector autoregression) with L2 regularization;
- **LSVR:** VAR with the SVR objective;
- **TRMF:** "the autoregressive model using temporal regularized matrix factorization";
- **GP:** Gaussian Process for time-series modeling;
- **VAR-MLP:** a combination of a multilayer perceptron (MLP) and an autoregressive model;
- **RNN-GRU:** a recurrent network with GRU cells;
- **LSTNet-skip** and **LSTNet-Attn:** the two proposed variants (also written LST-Skip and LST-Attn, Table 2, p. 7).

For the single-output methods (AR, LRidge, LSVR, GP), $n$ models are trained independently, one per output variable (p. 5).

### Metrics (Section 4.2, p. 5)

RSE (Root Relative Squared Error), Equation 10, p. 5:

$$\mathrm{RSE} = \frac{\sqrt{\sum_{(i,t) \in \Omega_{Test}} (Y_{it} - \hat{Y}_{it})^2}}{\sqrt{\sum_{(i,t) \in \Omega_{Test}} (Y_{it} - \mathrm{mean}(Y))^2}}$$

CORR (Empirical Correlation Coefficient), Equation 11, p. 5, as printed:

$$\mathrm{CORR} = \frac{1}{n} \sum_{i=1}^{n} \frac{\sum_t (Y_{it} - \mathrm{mean}(Y_i))(\hat{Y}_{it} - \mathrm{mean}(\hat{Y}_i))}{\sqrt{\sum_t (Y_{it} - \mathrm{mean}(Y_i))^2 (\hat{Y}_{it} - \mathrm{mean}(\hat{Y}_i))^2}}$$

- $Y, \hat{Y} \in \mathbb{R}^{n \times T}$ are ground truth and prediction (p. 5).
- RSE is "the scaled version of the widely used Root Mean Square Error (RMSE)", meant to be readable "regardless the data scale"; lower is better for RSE, higher for CORR (p. 5).
- The section opens with "We used three conventional evaluation metrics" but defines only these two (p. 5).
- **Our reading:** the third may be the RAE of footnote 6 (p. 7), whose results are omitted and which the paper never defines; the paper doesn't say.
- **Our reading:** Equation 11 as printed puts the product of the two squared deviations under one sum; the usual Pearson correlation has the product of two separate sums, $\sqrt{\sum_t (\cdot)^2 \sum_t (\cdot)^2}$. The printed form is likely a typo.

### Hyperparameters (Section 4.4, p. 6)

- Grid search on the validation set for every method and dataset.
- Window $q$ from $\{2^0, 2^1, \dots, 2^9\}$ for all methods, "if applied".
- LRidge and LSVR: regularization $\lambda \in \{2^{-10}, 2^{-8}, \dots, 2^8, 2^{10}\}$.
- GP: RBF (radial basis function) kernel bandwidth $\sigma$ and noise level $\alpha$ from $\{2^{-10}, 2^{-8}, \dots, 2^8, 2^{10}\}$.
- TRMF: hidden dimension from $\{2^2, \dots, 2^6\}$, $\lambda \in \{0.1, 1, 10\}$.
- LSTNet:
  - training as in Section 3.8;
  - hidden size of the Recurrent and Convolutional layers from $\{50, 100, 200\}$, of the Recurrent-skip layer from $\{20, 50, 100\}$;
  - skip length $p = 24$ for Traffic and Electricity, tuned from $2^1$ to $2^6$ for Solar-Energy and Exchange-Rate;
  - AR regularization coefficient from $\{0.1, 1, 10\}$;
  - dropout after each layer except input and output, "usually" 0.1 or 0.2;
  - Adam optimizer.
- **Not stated:** the convolution width $\omega$, the AR window $q^{ar}$, the learning rate, batch size, number of epochs, the attention score function, and the number of runs or seeds.

### Horizons (Section 4.5, p. 6)

- $\mathrm{horizon} \in \{3, 6, 12, 24\}$ steps:
  - 3 to 24 hours for Electricity and Traffic;
  - 30 to 240 minutes for Solar-Energy;
  - 3 to 24 days for Exchange-Rate.
- Each prediction is a single future step $h$ ahead (Section 3.1, p. 3), not a sequence of $h$ steps.

## Results

### Main results (Table 2, p. 7)

Copied exactly. RSE (lower is better) and CORR (higher is better) on the test sets; columns are horizons; **bold** is the best of each column in each metric; the number in parentheses under each method is its count of bold results (caption, p. 7).

**Traffic and Exchange-Rate:**

| Method | Metric | Traffic 3 | Traffic 6 | Traffic 12 | Traffic 24 | Exchange 3 | Exchange 6 | Exchange 12 | Exchange 24 |
|---|---|---|---|---|---|---|---|---|---|
| AR (3) | RSE | 0.5991 | 0.6218 | 0.6252 | 0.6293 | 0.0228 | 0.0279 | **0.0353** | **0.0445** |
| | CORR | 0.7752 | 0.7568 | 0.7544 | 0.7519 | 0.9734 | 0.9656 | 0.9526 | **0.9357** |
| LRidge (3) | RSE | 0.5833 | 0.5920 | 0.6148 | 0.6025 | **0.0184** | 0.0274 | 0.0419 | 0.0675 |
| | CORR | 0.8038 | 0.8051 | 0.7879 | 0.7862 | **0.9788** | **0.9722** | 0.9543 | 0.9305 |
| LSVR (1) | RSE | 0.5740 | 0.6580 | 0.7714 | 0.5909 | 0.0189 | 0.0284 | 0.0425 | 0.0662 |
| | CORR | 0.7993 | 0.7267 | 0.6711 | 0.7850 | 0.9782 | 0.9697 | **0.9546** | 0.9370 |
| TRMF (0) | RSE | 0.6708 | 0.6261 | 0.5956 | 0.6442 | 0.0351 | 0.0875 | 0.0494 | 0.0563 |
| | CORR | 0.6964 | 0.7430 | 0.7748 | 0.7278 | 0.9142 | 0.8123 | 0.8993 | 0.8678 |
| GP (1) | RSE | 0.6082 | 0.6772 | 0.6406 | 0.5995 | 0.0239 | **0.0272** | 0.0394 | 0.0580 |
| | CORR | 0.7831 | 0.7406 | 0.7671 | 0.7909 | 0.8713 | 0.8193 | 0.8484 | 0.8278 |
| VARMLP (0) | RSE | 0.5582 | 0.6579 | 0.6023 | 0.6146 | 0.0265 | 0.0304 | 0.0407 | 0.0578 |
| | CORR | 0.8245 | 0.7695 | 0.7929 | 0.7891 | 0.8609 | 0.8725 | 0.8280 | 0.7675 |
| RNN-GRU (0) | RSE | 0.5358 | 0.5522 | 0.5562 | 0.5633 | 0.0192 | 0.0264 | 0.0408 | 0.0626 |
| | CORR | 0.8511 | 0.8405 | 0.8345 | 0.8300 | 0.9786 | 0.9712 | 0.9531 | 0.9223 |
| LST-Skip (17) | RSE | **0.4777** | **0.4893** | **0.4950** | **0.4973** | 0.0226 | 0.0280 | 0.0356 | 0.0449 |
| | CORR | **0.8721** | **0.8690** | **0.8614** | **0.8588** | 0.9735 | 0.9658 | 0.9511 | 0.9354 |
| LST-Attn (7) | RSE | 0.4897 | 0.4973 | 0.5173 | 0.5300 | 0.0276 | 0.0321 | 0.0448 | 0.0590 |
| | CORR | 0.8704 | 0.8669 | 0.8540 | 0.8429 | 0.9717 | 0.9656 | 0.9499 | 0.9339 |

**Solar-Energy and Electricity:**

| Method | Metric | Solar 3 | Solar 6 | Solar 12 | Solar 24 | Electricity 3 | Electricity 6 | Electricity 12 | Electricity 24 |
|---|---|---|---|---|---|---|---|---|---|
| AR (3) | RSE | 0.2435 | 0.3790 | 0.5911 | 0.8699 | 0.0995 | 0.1035 | 0.1050 | 0.1054 |
| | CORR | 0.9710 | 0.9263 | 0.8107 | 0.5314 | 0.8845 | 0.8632 | 0.8591 | 0.8595 |
| LRidge (3) | RSE | 0.2019 | 0.2954 | 0.4832 | 0.7287 | 0.1467 | 0.1419 | 0.2129 | 0.1280 |
| | CORR | 0.9807 | 0.9568 | 0.8765 | 0.6803 | 0.8890 | 0.8594 | 0.8003 | 0.8806 |
| LSVR (1) | RSE | 0.2021 | 0.2999 | 0.4846 | 0.7300 | 0.1523 | 0.1372 | 0.1333 | 0.1180 |
| | CORR | 0.9807 | 0.9562 | 0.8764 | 0.6789 | 0.8888 | 0.8861 | 0.8961 | 0.8891 |
| TRMF (0) | RSE | 0.2473 | 0.3470 | 0.5597 | 0.9005 | 0.1802 | 0.2039 | 0.2186 | 0.3656 |
| | CORR | 0.9703 | 0.9418 | 0.8475 | 0.5598 | 0.8538 | 0.8424 | 0.8304 | 0.7471 |
| GP (1) | RSE | 0.2259 | 0.3286 | 0.5200 | 0.7973 | 0.1500 | 0.1907 | 0.1621 | 0.1273 |
| | CORR | 0.9751 | 0.9448 | 0.8518 | 0.5971 | 0.8670 | 0.8334 | 0.8394 | 0.8818 |
| VARMLP (0) | RSE | 0.1922 | 0.2679 | 0.4244 | 0.6841 | 0.1393 | 0.1620 | 0.1557 | 0.1274 |
| | CORR | 0.9829 | 0.9655 | 0.9058 | 0.7149 | 0.8708 | 0.8389 | 0.8192 | 0.8679 |
| RNN-GRU (0) | RSE | 0.1932 | 0.2628 | 0.4163 | 0.4852 | 0.1102 | 0.1144 | 0.1183 | 0.1295 |
| | CORR | 0.9823 | 0.9675 | 0.9150 | 0.8823 | 0.8597 | 0.8623 | 0.8472 | 0.8651 |
| LST-Skip (17) | RSE | 0.1843 | 0.2559 | **0.3254** | 0.4643 | **0.0864** | **0.0931** | 0.1007 | **0.1007** |
| | CORR | 0.9843 | 0.9690 | **0.9467** | 0.8870 | **0.9283** | **0.9135** | **0.9077** | **0.9119** |
| LST-Attn (7) | RSE | **0.1816** | **0.2538** | 0.3466 | **0.4403** | 0.0868 | 0.0953 | **0.0984** | 0.1059 |
| | CORR | **0.9848** | **0.9696** | 0.9397 | **0.8995** | 0.9243 | 0.9095 | 0.9030 | 0.9025 |

The paper prints one table with the four datasets side by side, in the order Solar-Energy, Traffic, Electricity, Exchange-Rate; it is split in two here only for width.

**As stated** (pp. 6–7):

- Bold counts: 17 for LSTNet-Skip, 7 for LSTNet-Attn, "between 0 to 3 for the rest of the methods" (p. 6).
- At horizon 24, LSTNet improves on RNN-GRU in RSE by 9.2% (Solar-Energy), 11.7% (Traffic) and 22.2% (Electricity) (p. 6).
- LSTNet-Attn is suggested when the period "is not clear from applications" (p. 6).
- "But the proposed LSTNet is slightly worse than AR and LRidge on the Exchange-Rate dataset", explained by the absence of repetitive patterns in its autocorrelation (pp. 6–7); there LSTNet "performed comparably with the better ones (AR and LRidge)" (p. 7).
- Univariate AR against multivariate LRidge, LSVR and RNN: the multivariate methods are stronger on Solar-Energy and Traffic "but weaker otherwise", which the authors read as overfitting from richer input (p. 7).

**Our reading:**

- The 9.2%, 11.7% and 22.2% match Table 2 when LSTNet means the better of the two variants at horizon 24: (0.4852 − 0.4403)/0.4852 = 9.25% (printed as 9.2%), (0.5633 − 0.4973)/0.5633 = 11.7% and (0.1295 − 0.1007)/0.1295 = 22.2%.
- The text says "all the methods (8)" (p. 6), while Section 4 and Table 2 have 9 methods (p. 5, p. 7).
- On Exchange-Rate the simplest methods (AR, LRidge) take all the bold results except one each for LSVR and GP; Exchange-Rate's RSE values (0.018–0.09) are an order of magnitude smaller than Traffic's (0.48–0.77).

### Ablation (Section 4.6, pp. 7–8; Figure 5, p. 9)

Variants (p. 7):

- **LSTw/oskip:** without the Recurrent-skip and attention components;
- **LSTw/oCNN:** LSTNet-skip without the convolutional component;
- **LSTw/oAR:** LSTNet-skip without the AR component.

The baselines' hidden sizes are tuned to have about as many parameters as the full model (p. 7).

Results are given only as bar charts of RSE and CORR on Solar-Energy, Traffic and Electricity (Figure 5, p. 9); **no ablation on Exchange-Rate** and no table of numbers. Results in RAE are omitted "as it shows similar comparison" (footnote 6, p. 7); RAE is not defined in the paper.

Observations as stated (p. 7):

- the best result on each dataset comes from LST-Skip or LST-Attn;
- removing AR causes "the most significant performance drops on most of the datasets";
- removing Skip or CNN causes big drops on some datasets but not all.

**Why AR helps** (pp. 7–8):

- On Electricity, horizon 24, LSTNet-Skip follows a sudden increase in consumption around the 1000th hour while LSTw/oAR does not (Figure 6, p. 10).
- A simulation: an AR process $x_t = \sum_{i=1}^{p} w_i x_{t-i} + \epsilon$, $w \sim N(0, I)$, $w \in \mathbb{R}^p$ (Equation 12, p. 8), whose noise mean grows by $\mu_0$ every $T$ steps, $\epsilon \sim N(\lfloor t/T \rfloor \mu_0, 1)$ (Equation 13, p. 8).
  - Split chronologically; RNN-GRU fails to follow the scale change in the test part, LSTNet fits it (Figure 4, p. 8).
  - The values of $p$, $T$ and $\mu_0$ aren't given.

### Mixture of patterns (Section 4.7, p. 8; Figure 7, p. 10)

On one Traffic variable at horizon 24, VAR predicts similar patterns for Fridays and Saturdays, and for Sundays and Mondays, while LSTNet captures both daily and weekly patterns; hyperparameters chosen by validation RMSE (p. 8; Figure 7 caption, p. 10).

## Assumptions and limitations

Stated by the authors:

- **The skip length $p$ is a hyperparameter**, tuned by hand on the validation set; choosing it automatically is future work (p. 8).
- **All variables are treated equally** in the convolution, ignoring attribute information about them; integrating it is future work (p. 8).
- **The AR component shares one set of coefficients across all dimensions** (p. 4).
- **No advantage without periodic patterns:** on Exchange-Rate LSTNet is slightly worse than AR and LRidge (p. 6).

**Our reading:**

- Results come from one test split per dataset; no repetitions, seeds or variances are reported.
- Normalization isn't described, and RSE divides by the test-set variance, so scale differences between datasets don't affect it, but how inputs are scaled for training is unknown.
- The data link was anonymized for review and is missing from this arXiv version (footnote 2, p. 5); any copy of these datasets we use can't be traced to a URL in this paper.
- Several inconsistencies, listed under the datasets and results above: "48 months (2015-2016)" for Traffic, the "Hours" lag axis of all four Figure 3 panels, "(8)" methods, "three" metrics with two defined, the CORR denominator.

## Relevance to this thesis

**Our reading:**

- **This is the source of Traffic and Exchange-Rate** (and Solar-Energy and Electricity in their hourly, 321-client form), the long-term forecasting benchmarks also used by [wu2023timesnet](wu2023timesnet.md).
  - Shapes match there: Traffic 862 variables, Exchange 8, Electricity 321.
  - But the protocol is different here: 60/20/20 chronological split, single-step targets at horizons 3–24, RSE and CORR.
  - The TimesNet note's Traffic sizes (12185, 1757, 3509) don't follow 60/20/20 of 17,544, so the long-term-forecasting benchmark split comes from elsewhere and must not be cited to this paper.
- **What we can cite to this paper about the datasets:** origin (road occupancy from the California Department of Transportation, San Francisco Bay Area freeways; daily exchange rates of 8 countries, 1990–2016; solar production of 137 plants in Alabama, 2006; electricity of 321 clients, 2012–2014, made hourly), the source URLs of footnotes 3–5, size (Table 1), and periodicity (Figure 3).
  - Not citable here: normalization, start and end dates, the reference currency of Exchange-Rate, a license.
- **Two contrasting tasks for continual or merged forecasting:** Traffic has strong daily and weekly seasonality and many variables; Exchange-Rate has almost none and few variables (Figure 3, p. 6).
  - A model or merge that relies on periodic structure should be expected to help on Traffic and not on Exchange-Rate (Table 2, p. 7).
- **Linear baselines matter:** AR and ridge regression win on Exchange-Rate (Table 2, p. 7), so our forecasting experiments should include a linear baseline.
- **Scale sensitivity:** the AR component exists because neural outputs don't follow changes of input scale (p. 4; Figures 4 and 6); this concerns drift in our setting, where the scale of later tasks may differ.

## Quotes worth keeping

> "Temporal data arise in these real-world applications often involves a mixture of long-term and short-term patterns, for which traditional approaches such as Autoregressive models and Gaussian Process may fail." (p. 1)

> "Traffic: A collection of 48 months (2015-2016) hourly data from the California Department of Transportation. The data describes the road occupancy rates (between 0 and 1) measured by different sensors on San Francisco Bay area freeways." (p. 5)

> "Exchange-Rate: the collection of the daily exchange rates of eight foreign countries including Australia, British, Canada, Switzerland, China, Japan, New Zealand and Singapore ranging from 1990 to 2016." (p. 5)

> "All datasets have been split into training set (60%), validation set (20%) and test set (20%) in chronological order." (p. 5)

> "Due to the non-linear nature of the Convolutional and Recurrent components, one major drawback of the neural network model is that the scale of outputs is not sensitive to the scale of inputs." (p. 4)

> "But the proposed LSTNet is slightly worse than AR and LRidge on the Exchange-Rate dataset." (p. 6)
