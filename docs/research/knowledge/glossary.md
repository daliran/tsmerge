# Glossary

One line per term, grouped by the area it belongs to, with a link to the doc that explains it and gives its sources. Terms whose doc isn't written yet carry their own source.

## Signals

- **Aliasing:** a component faster than half the sampling rate shows up in the samples disguised as a slower one ([sampling](signals/sampling.md#sampling-too-slowly-aliasing)).
- **Causal model:** a model whose output at a moment depends only on present and past inputs, never future ones ([signals](signals/signals.md#time-based-vs-not-time-based)).
- **DFT (discrete Fourier transform):** the Fourier transform of a finite list of samples ([Fourier transform](signals/fourier-transform.md#for-sampled-data-the-discrete-fourier-transform)).
- **Digital signal:** a signal both sampled (discrete time) and quantized (discrete values) ([sampling](signals/sampling.md)).
- **Domain (of a signal):** the set of values its independent variable can take: time, space, frequency, position ([signals](signals/signals.md)).
- **FFT (fast Fourier transform):** an algorithm computing the DFT in $O(n \log n)$ instead of $O(n^2)$ ([Fourier transform](signals/fourier-transform.md#the-fast-fourier-transform)).
- **Fourier transform:** rewriting a signal as a sum of sine waves, with an amplitude and a phase per frequency ([Fourier transform](signals/fourier-transform.md)).
- **Nyquist frequency:** half the sampling rate, $f_s/2$: the fastest frequency the samples can show ([sampling](signals/sampling.md#sampling-fast-enough)).
- **Nyquist rate:** $2B$ for a signal with no frequency above $B$; sampling must be faster than it ([sampling](signals/sampling.md#rebuilding-the-signal-from-its-samples)).
- **Quantization:** rounding each value to one of a limited set of levels ([sampling](signals/sampling.md)).
- **Sampling:** measuring a continuous signal at regular intervals, making time discrete ([sampling](signals/sampling.md)).
- **Sampling rate:** samples taken per second, $f_s = 1/T$ ([sampling](signals/sampling.md)).
- **Signal:** a function that conveys information about a phenomenon: "where or when" → "how much" ([signals](signals/signals.md)).
- **Spectrum:** how strong each frequency in a signal is ([Fourier transform](signals/fourier-transform.md)).

## Time series and their structure

- **Autocorrelation:** how strongly a series is linearly related to its own past, at each lag ([autocorrelation](time-series/structure/autocorrelation.md)).
- **Channel:** one of the values recorded at each step of a multivariate series; also called variable, variate or feature ([time series](time-series/time-series.md#univariate-and-multivariate)).
- **Classical decomposition:** the 1920s decomposition method: trend-cycle by moving average, seasonality by averaging each season; no longer recommended ([decomposition](time-series/structure/decomposition.md#classical-decomposition)).
- **Cycle:** rises and falls of no fixed length, unlike seasonality ([patterns](time-series/structure/patterns.md#seasonality-vs-cycles)).
- **Decomposition:** taking a series apart into trend-cycle, seasonality and remainder, additively or multiplicatively ([decomposition](time-series/structure/decomposition.md)).
- **Differencing:** looking at the changes between consecutive values instead of the values ([stationarity](time-series/structure/stationarity.md)).
- **Feature:** in machine learning, an individual measurable property of the data; for a multivariate series, a channel ([time series](time-series/time-series.md#univariate-and-multivariate)).
- **Moving average (m-MA):** each value replaced by the average of itself and its $k$ neighbors on each side, $m = 2k + 1$ ([decomposition](time-series/structure/decomposition.md#moving-averages)).
- **Multivariate series:** a series with several channels sharing the same clock ([time series](time-series/time-series.md#univariate-and-multivariate)).
- **One-hot encoding:** turning symbols into numbers with one channel per symbol, set to 1 for the symbol present ([time series](time-series/time-series.md)).
- **Period:** the number of steps before a seasonal pattern repeats ([patterns](time-series/structure/patterns.md#seasonality)).
- **Random walk:** a series where each value is the previous one plus a random step, wandering with no fixed level ([stationarity](time-series/structure/stationarity.md)).
- **Remainder:** what is left of a series after removing trend-cycle and seasonality: noise and anything unusual ([patterns](time-series/structure/patterns.md)).
- **Seasonality:** repetition at a fixed, known period, tied to a calendar or a clock ([patterns](time-series/structure/patterns.md#seasonality)).
- **STL:** "Seasonal and Trend decomposition using Loess", a widely used method to decompose a series into trend-cycle, seasonal parts and remainder ([decomposition](time-series/structure/decomposition.md#stl-in-brief)).
- **Stationary series:** a series whose statistical properties don't depend on when it is observed ([stationarity](time-series/structure/stationarity.md)).
- **Time series:** a list of values in time order, usually equally spaced: a sampled, time-based signal ([time series](time-series/time-series.md)).
- **Trend:** "a long-term increase or decrease in the data" ([patterns](time-series/structure/patterns.md)).
- **Trend-cycle:** the trend and the cycle merged into one component, as decompositions usually do ([patterns](time-series/structure/patterns.md#how-they-fit-together)).
- **Univariate series:** a series with one value per step ([time series](time-series/time-series.md#univariate-and-multivariate)).
- **White noise:** a series with no autocorrelation: every autocorrelation close to zero ([autocorrelation](time-series/structure/autocorrelation.md)).

## Time-series tasks

- **Classification:** giving a whole series one label out of a fixed set ([classification](time-series/tasks/classification.md)).
- **Forecasting:** predicting the next values of a series from its past ([forecasting](time-series/tasks/forecasting.md)).
- **Imputation:** filling the gaps of a series with estimates of the missing values ([imputation](time-series/tasks/imputation.md)).
- **Simple exponential smoothing (SES):** a forecast that is a weighted average of the latest value and the previous forecast, weighted by α ([model selection in time series](time-series/evaluation/model-selection-in-time-series.md#a-worked-example)).

## Preparing the data

- **Context (look-back):** the part of a forecasting window the model is given, of length $L$ ([windows](time-series/data-preparation/windows.md)).
- **Controlled permutation:** running prequential evaluation on a few other orders of the data, swapping only pieces close in time, and comparing the results ([splitting](time-series/data-preparation/splitting.md#mitigations)).
- **Horizon:** the part of a forecasting window the model must predict, of length $H$ ([windows](time-series/data-preparation/windows.md)).
- **Leakage:** information from the test period reaching training, silently making results look better ([splitting](time-series/data-preparation/splitting.md)).
- **Per-window normalization:** normalizing each input window with its own mean and spread, per channel, and transforming the model's output back with the same statistics ([normalization in time series](time-series/data-preparation/normalization.md#once-or-for-every-window)).
- **Prequential evaluation:** the data arrive piece by piece, and one model first predicts each piece, then learns from it; the score is the average of the recorded errors ([splitting](time-series/data-preparation/splitting.md#mitigations)).
- **Rolling origin (time-series cross-validation):** moving the split forward several times, each time training on everything before it and testing on the stretch right after, then averaging the errors ([splitting](time-series/data-preparation/splitting.md#mitigations)).
- **Stride:** how many steps a window moves forward each time ([windows](time-series/data-preparation/windows.md)).
- **Window:** a short, fixed-length piece of a series, cut by sliding along it ([windows](time-series/data-preparation/windows.md)).

## Preparing features

- **Min-max scaling:** rescaling a feature to lie between 0 and 1, using its minimum and maximum ([normalization](data-preparation/normalization.md)).
- **Normalization (feature scaling):** putting features on comparable scales ([normalization](data-preparation/normalization.md)).
- **Robust scaling:** centering on the median and dividing by the interquartile range, so outliers matter less ([normalization](data-preparation/normalization.md)).
- **Standard scaling (z-score):** subtracting the mean and dividing by the standard deviation ([normalization](data-preparation/normalization.md)).

## Evaluation

- **Accuracy:** the share of all calls, positive and negative, that were right: $(tp+tn)/(tp+tn+fp+fn)$ ([precision, recall and F1](evaluation/precision-recall-f1.md#accuracy)).
- **Anomaly ratio:** the assumed contamination as used on time-series benchmarks, with the percentile taken over training and test scores pooled ([model selection in time series](time-series/evaluation/model-selection-in-time-series.md#the-pooled-percentile-threshold)).
- **AUPRC (area under the precision-recall curve):** the area under the precision-recall curve; random guessing scores the share of positives ([AUPRC](evaluation/auprc.md)).
- **AUROC (area under the receiver operating characteristic curve):** the chance that a random positive scores above a random negative; 0.5 is random guessing ([AUROC](evaluation/auroc.md)).
- **Average precision (AP):** the usual way to compute AUPRC: each precision weighted by the recall it adds ([AUPRC](evaluation/auprc.md#a-small-example)).
- **Call:** a model's yes-or-no answer for one item: "positive" or "negative"; it can be right or wrong ([precision, recall and F1](evaluation/precision-recall-f1.md#positives-negatives-and-calls)).
- **Coefficient of determination (R²):** the share of the variation in the data a model explains: 1 is perfect, 0 no better than predicting the average; judge it on test data only ([regression errors](evaluation/regression-errors.md#coefficient-of-determination)).
- **Coefficient of variation:** the standard deviation divided by the mean; a spread without units ([comparing results](evaluation/comparing-results.md#mean-and-spread)).
- **Contamination (assumed):** the share of anomalies assumed in the data, used to set the threshold as a percentile of the scores ([model selection](evaluation/model-selection.md#thresholds-in-anomaly-detection)).
- **Cross-validation (k-fold):** scoring a candidate as the average over k folds, each held out in turn ([model selection](evaluation/model-selection.md#cross-validation)).
- **F1:** the harmonic mean of precision and recall ([precision, recall and F1](evaluation/precision-recall-f1.md)).
- **False positive rate:** of the real negatives, the share wrongly called positive: $fp/(fp+tn)$ ([AUROC](evaluation/auroc.md#the-curve-behind-the-name)).
- **Forecast error:** the difference between an observed value and its forecast ([regression errors](evaluation/regression-errors.md)).
- **Grid search, random search:** trying every combination of listed values, or a fixed number of random draws, to find a configuration ([model selection](evaluation/model-selection.md#search-strategies)).
- **Hyperparameter:** a setting chosen before training, such as the learning rate ([model selection](evaluation/model-selection.md#what-counts-as-a-choice)).
- **MAE (mean absolute error):** the average absolute forecast error, in the units of the data ([regression errors](evaluation/regression-errors.md)).
- **MAPE (mean absolute percentage error):** the average error as a percentage of the true value; breaks when true values are near zero ([regression errors](evaluation/regression-errors.md#percentage-errors)).
- **MASE (mean absolute scaled error):** the average error divided by the error of the naive forecast on the training data; below 1 beats it ([regression errors](evaluation/regression-errors.md#scaled-errors)).
- **Method:** a recipe for producing a model (training data, architecture, hyperparameters, training procedure); each run of it gives one trained model ([comparing results](evaluation/comparing-results.md#what-a-method-is)).
- **MSE (mean squared error):** the average squared error, in squared units; it punishes large errors more ([regression errors](evaluation/regression-errors.md)).
- **Naive forecast:** predicting each value as the previous one (or, for seasonal data, the one a season before) ([regression errors](evaluation/regression-errors.md#scaled-errors)).
- **Nested cross-validation:** an inner cross-validation that chooses, inside an outer one that scores the whole procedure ([model selection](evaluation/model-selection.md#nested-cross-validation)).
- **Oracle:** a choice made with knowledge that isn't available in use, such as the threshold with the best F1 on the test set ([model selection](evaluation/model-selection.md#thresholds-in-anomaly-detection)).
- **Pairing:** running two methods with the same seeds and data splits, and comparing them run by run ([comparing results](evaluation/comparing-results.md#how-to-compare-step-by-step)).
- **PA%K:** point adjustment applied only when more than K% of a stretch is flagged ([point adjustment](time-series/evaluation/point-adjustment.md#the-alternatives)).
- **Point adjustment (PA):** if any step of an anomalous stretch is flagged, the whole stretch counts as flagged; it inflates F1 ([point adjustment](time-series/evaluation/point-adjustment.md#the-idea)).
- **Positive, negative:** the names of the two answers to a yes-or-no question: positive means "yes, this is what we are looking for" (e.g. an anomaly), negative means "no"; they say nothing about good or bad ([precision, recall and F1](evaluation/precision-recall-f1.md#positives-negatives-and-calls)).
- **Precision:** of the items called positive, the share that really are: $tp/(tp+fp)$ ([precision, recall and F1](evaluation/precision-recall-f1.md)).
- **Precision-recall curve:** precision against recall, one point per threshold ([AUPRC](evaluation/auprc.md#the-idea)).
- **Range-AUC:** AUROC or AUPRC computed with a buffer of partial credit around each anomalous stretch ([VUS](time-series/evaluation/vus.md#from-labels-to-buffered-labels)).
- **Recall:** of the real positives, the share that were found: $tp/(tp+fn)$ ([precision, recall and F1](evaluation/precision-recall-f1.md)).
- **RMSE (root mean squared error):** the square root of MSE, back in the units of the data ([regression errors](evaluation/regression-errors.md)).
- **ROC (receiver operating characteristic) curve:** the true positive rate against the false positive rate, one point per threshold ([AUROC](evaluation/auroc.md#the-curve-behind-the-name)).
- **Rolling test windows:** a test window (look-back plus horizon) sliding one step at a time through the test period, scored by a model trained once ([forecast evaluation](time-series/evaluation/forecast-evaluation.md#rolling-through-the-test-period)).
- **Run:** one execution of a method, with its own seed, giving one trained model and one score ([comparing results](evaluation/comparing-results.md#what-a-method-is)).
- **Scale-free error:** an error without units, so comparable across series: a percentage error or a scaled error ([regression errors](evaluation/regression-errors.md#scale-free-errors)).
- **Seed:** the number that starts a random number generator; fixing it makes a run repeatable ([comparing results](evaluation/comparing-results.md#what-a-method-is)).
- **Selection bias (optimism):** how much the winner's score on the data that picked it overstates its score on new data ([model selection](evaluation/model-selection.md#why-choosing-on-test-is-optimistic)).
- **sMAPE (symmetric mean absolute percentage error):** a variant of MAPE, still widely used but unstable near zero and not recommended ([regression errors](evaluation/regression-errors.md#percentage-errors)).
- **Standard error of the mean:** the standard deviation divided by the square root of the number of runs: how precisely the mean is known ([comparing results](evaluation/comparing-results.md#mean-and-spread)).
- **Test set:** data used once, to measure the chosen model; no choice may look at it ([model selection](evaluation/model-selection.md#three-roles-of-data)).
- **Threshold:** the value that turns a score into a yes-or-no call ([precision, recall and F1](evaluation/precision-recall-f1.md#the-threshold)).
- **True positive rate:** another name for recall, used on the ROC curve ([AUROC](evaluation/auroc.md#the-curve-behind-the-name)).
- **Validation set:** data held out from training to compare candidates and make every choice; never the source of the final score ([model selection](evaluation/model-selection.md#three-roles-of-data)).
- **VUS (volume under the surface), VUS-ROC, VUS-PR:** range-AUC averaged over buffer lengths; threshold-free and tolerant to small lags ([VUS](time-series/evaluation/vus.md#from-one-buffer-to-a-volume)).

## Anomaly detection

- **Anomaly detection:** finding the data that deviate from the majority; also called outlier or novelty detection ([anomaly detection](anomaly-detection/anomaly-detection.md)).
- **Anomaly score:** a number per item, higher for more anomalous items; a threshold turns it into a decision ([anomaly detection](anomaly-detection/anomaly-detection.md#how-it-works-in-general)).
- **Collective anomaly:** a group of items abnormal as a whole, though each looks normal alone ([kinds of anomalies](anomaly-detection/kinds-of-anomalies.md)).
- **Contextual anomaly:** an item normal in general, but not in its context, such as the time or the place ([kinds of anomalies](anomaly-detection/kinds-of-anomalies.md)).
- **Injected anomaly (injected fault):** an anomaly or sensor fault added on purpose to clean data, so its place, kind and strength are known exactly ([injected anomalies and faults](time-series/evaluation/injected-anomalies.md)).
- **Point anomaly:** a single item far from all the others ([kinds of anomalies](anomaly-detection/kinds-of-anomalies.md)).

## Drift

- **Actual drift:** a drift in the relationship: the same input now means, or is followed by, something else, which "will cause decision boundary change" ([normalization in time series](time-series/data-preparation/normalization.md#normalization-or-the-learning-method)).
- **Concept drift:** a change over time of the rule linking inputs to outcomes, $P(y \mid x)$; some authors use it for any change of the data's distribution over time ([distribution shift](drift/distribution-shift.md#three-things-that-can-change)).
- **Covariate shift:** the inputs change, the rule linking them to outcomes doesn't ([distribution shift](drift/distribution-shift.md#three-things-that-can-change)).
- **Distribution shift:** the data a model meets come from a different distribution than the data it learned from ([distribution shift](drift/distribution-shift.md)).
- **Drift:** a distribution shift that happens over time, while the model is in use; the opposite of a [stationary](time-series/structure/stationarity.md) process ([distribution shift](drift/distribution-shift.md#the-idea)).
- **Drift detection:** noticing that data have changed, by watching a model's error or comparing recent with older data ([drift detection](drift/drift-detection.md)).
- **Gradual, incremental, recurring, sudden drift:** the shapes a change takes over time ([kinds of drift](drift/kinds-of-drift.md)).
- **In-distribution (ID), out-of-distribution (OOD):** data from the training distribution, or from a different one ([distribution shift](drift/distribution-shift.md#in-anomaly-detection)).
- **Label shift:** how often each outcome occurs changes, what each outcome looks like doesn't ([distribution shift](drift/distribution-shift.md#three-things-that-can-change)).
- **Regime:** a stretch in which a series follows one rule; a new regime is a drift, and an old one can come back ([continual learning in time series](time-series/learning/continual-learning-in-time-series.md#drift-between-periods-and-regimes-that-come-back)).
- **RevIN (reversible instance normalization):** normalizing each window per channel with a learned scale and shift, then restoring the window's statistics on the output ([drift in time series](time-series/drift/drift-in-time-series.md#per-window-normalization-against-temporal-shift)).
- **Severity (of a drift):** how far apart the old and the new distribution are ([kinds of drift](drift/kinds-of-drift.md#why-the-shape-matters)).
- **Temporal shift:** in forecasting, the distribution of the series' values changes while the rule stays ([drift in time series](time-series/drift/drift-in-time-series.md#two-shifts-specific-to-forecasting)).
- **Virtual drift:** a drift in the inputs only: the values move, but the learned relationship still holds, so it "does not affect the decision boundary" ([normalization in time series](time-series/data-preparation/normalization.md#normalization-or-the-learning-method)).

## Models

- **Attention:** how a token gathers information from the others: its query is compared with every key, and the resulting weights average the values ([transformers](models/transformers.md#attention-looking-at-the-others)).
- **Causal mask:** setting the attention to later tokens to zero, so that each token looks only at itself and the tokens before ([transformers](models/transformers.md#the-original-transformer-encoder-and-decoder)).
- **Channel independence:** every channel goes through the same model on its own ([tokens and patching](time-series/models/tokens-and-patching.md#channel-independence)).
- **Decoder (masked autoencoder):** the small network that rebuilds the hidden patches from the encoded ones; thrown away after pre-training ([masked autoencoder](models/masked-autoencoder.md#two-parts-encoder-and-decoder)).
- **Decoder (transformer):** the stack that writes the output one token at a time, looking backwards at what it wrote and at the encoder's output ([transformers](models/transformers.md#the-original-transformer-encoder-and-decoder)).
- **Direct and iterated multi-step forecasting:** outputting all horizon steps at once, or one step at a time fed back as input ([forecasting models](time-series/models/forecasting-models.md#words-used-here)).
- **DLinear:** a linear forecasting baseline: a moving-average trend and the remainder, one linear layer each ([forecasting models](time-series/models/forecasting-models.md#the-simple-baselines)).
- **Embedding:** the learned vector that stands for a token: a table row for a word, a learned matrix applied to the values of a patch ([transformers](models/transformers.md#embeddings-from-input-to-vectors)).
- **Encoder:** the part of a transformer that turns tokens into vectors aware of their context: a stack of self-attention and feed-forward layers ([transformers](models/transformers.md#the-encoder-layer)).
- **Encoder–decoder attention:** attention whose queries come from the decoder and keys and values from the encoder's output, so that the output can look at the whole input ([transformers](models/transformers.md#the-original-transformer-encoder-and-decoder)).
- **Head (attention head):** one of several attentions run side by side, each with its own learned matrices ([transformers](models/transformers.md#several-heads)).
- **Masked autoencoder (MAE):** a model pre-trained by hiding most of its input patches and rebuilding them ([masked autoencoder](models/masked-autoencoder.md)).
- **Patch (time series):** a short stretch of consecutive steps of one channel used as one token ([tokens and patching](time-series/models/tokens-and-patching.md#patch-wise-a-stretch-of-steps-per-token)).
- **Point-wise token:** one time step of all channels as one token ([tokens and patching](time-series/models/tokens-and-patching.md#point-wise-one-step-per-token)).
- **Positional encoding:** information on where each token is, added to its vector, since attention alone ignores order ([transformers](models/transformers.md#position)).
- **Query, key, value:** the three roles of a token in attention: what it looks for, what it offers, what it passes on ([transformers](models/transformers.md#attention-looking-at-the-others)).
- **Self-attention:** attention among the tokens of one input, each looking at all the others ([transformers](models/transformers.md#attention-looking-at-the-others)).
- **Series-wise (variate) token:** a whole channel's look-back as one token ([tokens and patching](time-series/models/tokens-and-patching.md#series-wise-a-whole-channel-per-token)).
- **Token:** one piece of the input a transformer works on: a word, an image patch, a step or a stretch of a series ([transformers](models/transformers.md#the-idea)).
- **Transformer:** a network that cuts its input into tokens and lets them look at each other through self-attention, layer after layer ([transformers](models/transformers.md)).

## Learning

- **Adam, AdamW:** an optimizer with a separate step size for each weight, from running averages of the gradient and its square; AdamW applies weight decay separately from that step ([training neural networks](learning/training-neural-networks.md#adam)).
- **Adapter:** a small module added inside a frozen pre-trained model, and the only part trained ([parameter-efficient fine-tuning](learning/parameter-efficient-fine-tuning.md#the-options)).
- **Batch (mini-batch):** the examples used for one training step, their losses averaged ([training neural networks](learning/training-neural-networks.md#batches-epochs-iterations)).
- **Checkpoint:** a saved snapshot of training: the weights, and for resuming also the optimizer state and the progress ([training neural networks](learning/training-neural-networks.md#checkpoints)).
- **Contrastive learning:** self-supervised learning that makes altered views of the same example close, and of different examples far apart ([self-supervised learning](learning/self-supervised-learning.md#two-families)).
- **Early stopping:** halting training when the validation loss stops improving, and keeping the best checkpoint ([training neural networks](learning/training-neural-networks.md#early-stopping)).
- **Epoch:** one full pass over the training set ([training neural networks](learning/training-neural-networks.md#batches-epochs-iterations)).
- **Fine-tuning:** continuing to train a pre-trained model on a specific task's data ([pretraining and fine-tuning](learning/pretraining-and-fine-tuning.md)).
- **Foundation model:** a large model pre-trained once on broad data and used for many tasks, as it is or after adapting it ([foundation models](learning/foundation-models.md)).
- **Frozen (weights):** kept as pre-trained, not changed during training ([parameter-efficient fine-tuning](learning/parameter-efficient-fine-tuning.md#the-problem)).
- **Gradient clipping:** scaling the gradient down when its norm exceeds a threshold, so one spike can't throw the weights far ([training neural networks](learning/training-neural-networks.md#gradient-clipping)).
- **Gradient descent:** repeatedly moving the weights a small step against the gradient of the loss ([training neural networks](learning/training-neural-networks.md#one-step)).
- **Joint training:** training one model on all the data at once, every chunk shuffled together; the reference for learning one chunk at a time ([joint training](learning/joint-training.md)).
- **Learning rate:** the size of each training step ([training neural networks](learning/training-neural-networks.md#the-learning-rate)).
- **Learning-rate schedule:** changing the learning rate along training, usually a warmup then a decay, such as cosine ([training neural networks](learning/training-neural-networks.md#schedules)).
- **Linear probing:** freezing a pre-trained model and training only a new last layer ([pretraining and fine-tuning](learning/pretraining-and-fine-tuning.md#how-much-of-the-model-to-change)).
- **LoRA (low-rank adaptation):** fine-tuning that learns the change to each weight matrix as the product of two thin matrices, keeping the original frozen ([parameter-efficient fine-tuning](learning/parameter-efficient-fine-tuning.md#the-options)).
- **Masked modeling:** self-supervised learning that hides part of the input and reconstructs it ([self-supervised learning](learning/self-supervised-learning.md#two-families)).
- **Multi-task training:** joint training when the chunks are different tasks ([joint training](learning/joint-training.md#the-idea)).
- **Optimizer:** the rule that turns gradients into weight changes, such as SGD, momentum, Adam or AdamW ([training neural networks](learning/training-neural-networks.md#optimizers)).
- **Overfitting, underfitting:** fitting the noise of the training data (low training loss, higher validation loss), or being too rigid for the pattern (both losses high) ([training neural networks](learning/training-neural-networks.md#overfitting-and-underfitting)).
- **Parameter-efficient fine-tuning:** fine-tuning only a small part of a pre-trained model and freezing the rest ([parameter-efficient fine-tuning](learning/parameter-efficient-fine-tuning.md)).
- **Patience:** how many epochs early stopping waits without improvement before stopping ([training neural networks](learning/training-neural-networks.md#early-stopping)).
- **Pretext task:** a made-up task whose answer is in the data, such as predicting hidden words, used for self-supervised learning ([self-supervised learning](learning/self-supervised-learning.md#the-idea)).
- **Pre-training:** a first, long training on lots of data, often without labels, to learn general knowledge ([pretraining and fine-tuning](learning/pretraining-and-fine-tuning.md)).
- **Self-supervised learning:** learning without human labels, by hiding part of the data and predicting it ([self-supervised learning](learning/self-supervised-learning.md)).
- **SGD (stochastic gradient descent):** gradient descent with the gradient estimated on a random batch ([training neural networks](learning/training-neural-networks.md#batches-epochs-iterations)).
- **Transfer learning:** reusing what a model learned on one task for another ([pretraining and fine-tuning](learning/pretraining-and-fine-tuning.md#the-idea)).
- **Weight decay:** shrinking every weight by a fixed fraction at each step; the same as an L2 penalty for SGD, but not for Adam ([training neural networks](learning/training-neural-networks.md#weight-decay-l2-regularization-and-adamw)).
- **Zero-shot:** using a pre-trained model as it is, with no further training ([foundation models](learning/foundation-models.md#three-ways-to-use-one)).

## Continual learning and model merging

- **Average accuracy (ACC):** the mean of the transfer matrix's last row ([transfer matrix](learning/continual-learning/transfer-matrix.md#the-three-summary-measures)).
- **Backward transfer (BWT):** the average change in performance on earlier tasks after learning later ones; negative values mean forgetting ([lin2026unlocking](../literature/lin2026unlocking.md), p. 3; doc: [transfer matrix](learning/continual-learning/transfer-matrix.md#the-three-summary-measures)).
- **Catastrophic forgetting:** "the tendency of an artificial neural network to abruptly and drastically forget previously learned information upon learning new information" ([Catastrophic interference][forgetting]; doc: [forgetting](learning/continual-learning/forgetting.md)).
- **Conflicting gradients:** two tasks' gradients with negative cosine similarity ([interference](learning/continual-learning/interference.md#the-gradient-view-one-step-on-b-seen-from-a)).
- **Continual learning:** updating one model as chunks of data arrive, without retraining on everything each time ([continual learning](learning/continual-learning/continual-learning.md)).
- **Continual merging:** folding fine-tuned models into one merged model as they arrive, keeping only it and the pre-trained model ([continual merging](learning/continual-learning/model-merging/continual-merging.md#the-idea)).
- **Co-observation:** the benefit of seeing several parts of the data together while training ([co-observation](learning/continual-learning/co-observation.md)).
- **Cosine similarity:** the cosine of the angle between two vectors, from −1 to 1, independent of their lengths ([weight-space geometry](learning/continual-learning/model-merging/weight-space-geometry.md#angle-dot-product-and-cosine-similarity)).
- **DARE:** dropping most changes of a task vector at random and rescaling the rest by 1/(1−p) ([interference reduction](learning/continual-learning/model-merging/interference-reduction.md#dare-drop-and-rescale)).
- **Data-incremental learning (chunking):** one dataset split at random into similar chunks seen one at a time ([continual learning](learning/continual-learning/continual-learning.md#the-scenarios)).
- **Elastic weight consolidation (EWC):** a penalty pulling each weight back to its old value, in proportion to its importance for the old task ([regularization](learning/continual-learning/regularization.md#elastic-weight-consolidation-ewc)).
- **Fisher information:** how sensitive a model's predictions are to each weight; in practice one importance per weight, the average squared gradient ([Fisher information](learning/continual-learning/model-merging/fisher-information.md#measuring-importance)).
- **Fisher merging:** averaging each weight across models in proportion to each model's Fisher information for it ([Fisher information](learning/continual-learning/model-merging/fisher-information.md#use-1-merging-models)).
- **Forward transfer (FWT):** how much earlier learning helps a task before training on it, above an untrained model ([transfer matrix](learning/continual-learning/transfer-matrix.md#the-three-summary-measures)).
- **Generative replay:** replaying inputs made by a generator instead of stored data ([replay](learning/continual-learning/replay.md#generative-replay)).
- **Headroom:** the upper reference minus the lower reference: the room a strategy can gain ([headroom](learning/continual-learning/headroom.md)).
- **Incremental joint training:** continuing to train, at each step, on all the chunks seen so far ([co-observation](learning/continual-learning/co-observation.md#how-its-isolated)).
- **Interference:** the effect an update for one task has on another task sharing the weights: constructive if it helps, destructive if it harms ([interference](learning/continual-learning/interference.md#the-idea)).
- **Intransigence measure (IM):** a reference model's score on a task minus the continual model's score just after learning it ([plasticity](learning/continual-learning/plasticity.md#measuring-plasticity-what-was-never-learned)).
- **L2-SP:** a penalty on the distance from the model fine-tuning started from, the same strength for every weight ([regularization](learning/continual-learning/regularization.md#variants-and-relatives)).
- **Learning without forgetting (LwF):** distillation that keeps the old model's outputs on the new inputs ([regularization](learning/continual-learning/regularization.md#learning-without-forgetting-lwf)).
- **Linear mode connectivity:** no loss barrier along the straight line between two models ([loss landscape](learning/continual-learning/model-merging/loss-landscape.md#measuring-a-barrier-along-the-line)).
- **Loss landscape:** the loss as a function of the weights, with basins and barriers ([loss landscape](learning/continual-learning/model-merging/loss-landscape.md#the-idea)).
- **Loss of plasticity:** a network gradually losing the ability to learn over long training sequences ([plasticity](learning/continual-learning/plasticity.md#loss-of-plasticity)).
- **Mixture of experts:** a gate that weighs several expert networks for each input ([parameter isolation](learning/continual-learning/parameter-isolation.md#choosing-among-them)).
- **Model merging:** combining several models' weights into one model ([model merging](learning/continual-learning/model-merging/model-merging.md#the-idea)).
- **Model soup:** the average of models fine-tuned from one pre-trained model with different hyperparameters ([model merging](learning/continual-learning/model-merging/model-merging.md#simple-averaging-and-model-soups)).
- **Normalized accuracy:** a task's accuracy divided by that of the model fine-tuned on it alone ([task arithmetic](learning/continual-learning/model-merging/task-arithmetic.md#how-well-it-works)).
- **Online learning:** learning from a stream one step (or a few) at a time, each step seen once, usually scored test-then-train ([continual learning in time series](time-series/learning/continual-learning-in-time-series.md#words-used-here)).
- **Orthogonal (updates):** with dot product zero; adding one doesn't change the other's movement along its own direction ([weight-space geometry](learning/continual-learning/model-merging/weight-space-geometry.md#orthogonality)).
- **Parameter isolation:** giving each task its own frozen parameters: masks, added modules or specialists ([parameter isolation](learning/continual-learning/parameter-isolation.md#the-three-ways)).
- **Plasticity:** a model's ability to keep learning from new data ([plasticity](learning/continual-learning/plasticity.md)).
- **Replay (rehearsal):** mixing stored old examples into training on each new chunk ([replay](learning/continual-learning/replay.md#the-idea)).
- **Reservoir sampling:** keeping a fixed-size memory that is always a uniform random sample of everything seen so far ([replay](learning/continual-learning/replay.md#what-to-keep)).
- **Router (gate):** a component that chooses from the input which task's parameters to use ([parameter isolation](learning/continual-learning/parameter-isolation.md#choosing-among-them)).
- **Sequential fine-tuning:** training the current model on each new chunk in order, starting from the previous weights; the lower reference of continual learning ([sequential fine-tuning](learning/continual-learning/sequential-fine-tuning.md#the-idea)).
- **Share of the gap closed:** (strategy − lower) / (upper − lower) ([headroom](learning/continual-learning/headroom.md#the-measures)).
- **Stability-plasticity dilemma:** keeping old knowledge pulls against learning new knowledge ([plasticity](learning/continual-learning/plasticity.md)).
- **Task arithmetic:** editing a model by adding, negating or combining task vectors ([ilharco2023editing](../literature/ilharco2023editing.md), p. 2; doc: [task arithmetic](learning/continual-learning/model-merging/task-arithmetic.md)).
- **Task-, domain-, class-incremental:** continual scenarios where, at test time, the task is given; is not given but needn't be named; must be inferred ([continual learning](learning/continual-learning/continual-learning.md#the-scenarios)).
- **Task vector:** the difference between a model's weights after fine-tuning on a task and its pre-trained weights ([ilharco2023editing](../literature/ilharco2023editing.md), p. 2; doc: [task arithmetic](learning/continual-learning/model-merging/task-arithmetic.md)).
- **Task-free continual learning:** continual learning that is never told where one task ends and the next begins ([continual learning in time series](time-series/learning/continual-learning-in-time-series.md#three-ways-a-series-becomes-a-continual-problem)).
- **TIES:** trimming each task vector, electing a sign per weight, and averaging the changes that agree ([interference reduction](learning/continual-learning/model-merging/interference-reduction.md#ties-trim-elect-sign-merge)).
- **Transfer matrix:** test scores with one row per training step and one column per task ([transfer matrix](learning/continual-learning/transfer-matrix.md)).
- **Warm-up:** an initial stretch of a stream used to train the model and fix settings, such as normalization statistics, before online learning ([continual learning in time series](time-series/learning/continual-learning-in-time-series.md#the-normalization-statistics-change)).
- **Weight disentanglement:** each task vector changes the outputs only on its own task's inputs ([task arithmetic](learning/continual-learning/model-merging/task-arithmetic.md#why-it-works-weight-disentanglement)).
- **Weight space:** the space of all weight settings of one architecture; each model is a point, each update an arrow ([weight-space geometry](learning/continual-learning/model-merging/weight-space-geometry.md#the-idea)).

[forgetting]: https://en.wikipedia.org/wiki/Catastrophic_interference
