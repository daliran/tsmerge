# Comparing results

**In one sentence:** to tell whether method A beats method B, run both several times with the same seeds, then check that A wins in most of the paired runs: one run each can't tell a real difference from luck.

- **Builds on:** [Regression errors](regression-errors.md), [Precision, recall and F1](precision-recall-f1.md).
- **Used by:** [Headroom](../learning/continual-learning/headroom.md), [Model selection](model-selection.md).

## What a method is

A **method** is a recipe for producing a model. Its ingredients:

- **the training data:** the dataset the model learns from;
- **the architecture:** the kind of model and its size;
- **the hyperparameters:** the settings chosen before training, such as the learning rate or the number of training steps;
- **the training procedure:** how the model is trained, e.g. from scratch, by fine-tuning, or by combining models.

A **run** carries out the recipe once. Training involves random choices, such as the initial weights and the order of the data, and a **seed** fixes them. Each run gives one **trained model**, and testing it gives one **score**.

So the method is the recipe, the thing we want to judge; a trained model is one product of it. Benchmarks judge methods in this sense: they "run a complete learning pipeline on a finite dataset to estimate its performance" ([Bouthillier et al., 2021][bouthillier], Section 2).

![Two methods, each a recipe of training data, architecture, hyperparameters and training procedure; they differ only in the training procedure (X for A, Y for B). Each method is run three times with seeds 1, 2 and 3; each run gives a trained model and a score: 0.81, 0.78, 0.80 for A, and 0.80, 0.76, 0.79 for B. All six scores feed the question: is the gap between the methods larger than the spread between seeds?](assets/method-runs.png)

*Source: [assets/method-runs.mmd](assets/method-runs.mmd)*

## Why one run isn't enough

Run the same method twice and you get two different scores: a score "should be considered the realization of a random variable" ([Bouthillier et al., 2021][bouthillier], Section 2).

So a gap between A and B can come from two places: the methods really differ, or one got luckier seeds. In the figure, A averages 0.80 and B 0.78, but B's first run (0.80) beats A's second (0.78): from these numbers alone, we can't tell which.

Comparing one run of each is unreliable: in simulations it raised about 10% false alarms and missed about 75% of real improvements ([Bouthillier et al., 2021][bouthillier], Figure 6).

## How to compare, step by step

1. **Change one ingredient only.** A and B share everything else: data, splits, test set, evaluation. Then a real gap comes from that ingredient.
2. **Run both with the same seeds.** Use seeds 1 to $n$ for A and the same seeds for B. This is **pairing**: the luck a seed brings hits both methods alike, so comparing them seed by seed removes much of it ([Bouthillier et al., 2021][bouthillier], Appendix C.2).
3. **Report the mean and the standard deviation** of each method over its runs ([below](#mean-and-spread)).
4. **Count the wins:** in how many of the $n$ paired runs does A beat B?
5. **Decide with the table below:** A is better only if it wins often enough that luck alone is unlikely.

### How many wins are enough

If A and B were equally good, each paired run would be a fair coin toss. The table gives, for each number of seeds, the fewest wins that a fair coin reaches less than 5% of the time. It is the calculation of the **sign test**, which counts how often one method beats the other ([lu2018learning](../../literature/lu2018learning.md), p. 12):

| Seeds | Wins needed | Chance of that many wins by luck |
|---|---|---|
| 3 | not reachable: even 3 of 3 happens 12.5% of the time | — |
| 5 | 5 of 5 | 3.1% |
| 8 | 7 of 8 | 3.5% |
| 10 | 9 of 10 | 1.1% |
| 20 | 15 of 20 | 2.1% |

(Chances computed from the binomial distribution, one-sided.)

Two consequences:

- **Three seeds can't show a difference this way,** whatever the scores.
- **The share of wins should be large, not only significant:** with many seeds, even a tiny edge wins more often than not. A suggested bar is at least **3 wins in 4**, which in one study separated real improvements from benchmark noise ([Bouthillier et al., 2021][bouthillier], Section 5).

### A worked example

![Ten seeds, two methods: side by side, the scores of A and B overlap and their means differ by less than their spread; seed by seed, A beats B in 8 of the 10 runs](assets/paired-runs.png)

Ten seeds, two methods:

- **Means:** 0.797 for A, 0.795 for B, with a standard deviation of about 0.035 each. Side by side, the gap is a twentieth of the spread: the means alone say nothing.
- **Seed by seed:** each seed moves both methods up or down together, and A wins 8 of the 10.
- **Verdict:** 8 of 10 happens by luck 5.5% of the time, just above the 5% bar (9 of 10 is needed). A probably has a small edge, but this isn't proof: more seeds would settle it.

## What is usually done

The common practice is to average a few seeds per method and compare the means ([Bouthillier et al., 2021][bouthillier], Section 4.1, Figure 6). Single runs are still used too ([Bouthillier et al., 2021][bouthillier], Section 4.1).

Comparing means is better than one run, but it ignores the spread. With a fixed margin on the mean, the same simulations missed about 90% of real improvements ([Bouthillier et al., 2021][bouthillier], Figure 6). Comparing seed by seed, by how often A beats B, did better in the same simulations ([Bouthillier et al., 2021][bouthillier], Figure 6), and costs nothing extra: the same runs, read differently.

## Mean and spread

Whatever the rule, report each method's runs with two numbers, and say which spread you show:

| Number | What it says |
|---|---|
| **Mean** | the typical score of the method |
| **Standard deviation** (SD) | how much one run differs from another |
| **Standard error of the mean** (SE) | how precisely the mean itself is known: the standard deviation divided by $\sqrt{n}$, with $n$ runs ([Standard error][se]) |

![Left: ten runs of one method, scores between 0.76 and 0.85; the mean is 0.801, a wide band of plus or minus one standard deviation (0.028) holds most runs, and a narrow band of plus or minus one standard error (0.009) sits around the mean. Right: as runs are added up to 100, the standard deviation settles near the true spread of one run, while the standard error keeps shrinking towards zero](assets/mean-sd-se.png)

- **Left:** most single runs fall inside the standard deviation band; the standard error band is narrow, because it describes the mean of all ten, not any one run.
- **Right:** more runs don't make each run less noisy, so the standard deviation settles; they do pin down the mean, so the standard error keeps shrinking.

The two are easily confused ([Standard error][se]): $0.80 \pm 0.009$ (SE) and $0.80 \pm 0.028$ (SD) describe the same ten runs.

To compare spreads across metrics with different scales, divide the standard deviation by the mean: the **coefficient of variation**, a spread without units ([Coefficient of variation][cv]).

## Pitfalls

- **Varying only the initial weights shows only part of the noise.** Resampling the data was the largest source of variation in the study; the initial weights added less than half as much variance, about as much as the data order ([Bouthillier et al., 2021][bouthillier], Section 2.2, Figure 1). Vary the data split too when you can.
- **Significant is not important.** "With large enough sample size, any arbitrarily small difference can be made statistically significant" ([Bouthillier et al., 2021][bouthillier], Section 4.1).
- **Many comparisons, some lucky.** At a 5% bar, one comparison in twenty between equal methods looks significant by chance; with many comparisons, raise the bar for each ([Bouthillier et al., 2021][bouthillier], Section 6).
- **Few datasets.** Counting wins over datasets instead of seeds works the same way, but with 3 to 5 datasets the test is weak ([Bouthillier et al., 2021][bouthillier], Section 6).

## Key points

- A **method** is a recipe (data, architecture, hyperparameters, training procedure); each **run**, with its own seed, gives one trained model and one score.
- One run each can't tell a real difference from luck.
- **In practice:** change one ingredient, run A and B with the **same seeds**, report **mean ± standard deviation**, and **count the paired wins**.
- A is better only with **enough wins**: 5 of 5, 9 of 10, 15 of 20; and at least 3 in 4. Three seeds are never enough.
- Comparing means is the common practice, but it ignores the spread.

## Sources

- Bouthillier, X., et al. (2021), [Accounting for Variance in Machine Learning Benchmarks][bouthillier], arXiv:2103.03098 (v1): a benchmark score as a random variable (Section 2), the sources of variation and their size (Section 2.2, Figure 1), comparison rules, common practice and their error rates (Section 4.1, Figure 6), the 3-in-4 threshold (Section 5), multiple comparisons and few datasets (Section 6), pairing (Appendix C.2). Read on 2026-11-18.
- [Standard error (Wikipedia)][se]: the standard error of the mean, and how it differs from the standard deviation. Read on 2026-11-18.
- [Coefficient of variation (Wikipedia)][cv]: definition. Read on 2026-11-18.
- [lu2018learning](../../literature/lu2018learning.md): the sign test (p. 12).

[bouthillier]: https://arxiv.org/abs/2103.03098
[se]: https://en.wikipedia.org/wiki/Standard_error
[cv]: https://en.wikipedia.org/wiki/Coefficient_of_variation
