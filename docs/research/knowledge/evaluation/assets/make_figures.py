"""Draw the figures of the evaluation docs, in the folder above, into this one.

usage (from the repository root; matplotlib runs in a temporary uv environment, so it
is not a project dependency):
    uv run --no-project --with matplotlib==3.10.7 --with numpy python \
        docs/research/knowledge/evaluation/assets/make_figures.py

Every figure is synthetic and illustrative: made from simple formulas, with a fixed
random seed, so the same command always draws the same picture. The PNGs are committed
next to this file; rerun it after changing a figure, and commit both.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parent
RNG = np.random.default_rng(7)
BLUE, ORANGE, GRAY = "#1f77b4", "#ff7f0e", "#7f7f7f"

plt.rcParams.update(
    {
        "figure.dpi": 110,
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titleweight": "bold",
    }
)


def save(fig, name: str) -> None:
    fig.tight_layout()
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {name}.png")


def curves(pos: np.ndarray, neg: np.ndarray):
    """ROC and precision-recall points, lowering the threshold one score at a time.

    Returns (fpr, tpr, recall, precision), each starting from the threshold above
    every score. Equal scores are passed together, so ties give one diagonal step.
    """
    scores = np.concatenate([pos, neg])
    labels = np.concatenate([np.ones(pos.size), np.zeros(neg.size)])
    order = np.argsort(-scores, kind="stable")
    scores, labels = scores[order], labels[order]
    last_of_each_value = np.r_[np.diff(scores) != 0, True]
    tp = np.cumsum(labels)[last_of_each_value]
    fp = np.cumsum(1 - labels)[last_of_each_value]
    tpr, fpr = np.r_[0, tp / pos.size], np.r_[0, fp / neg.size]
    precision = np.r_[1, tp / (tp + fp)]
    return fpr, tpr, tpr, precision


def auroc(fpr: np.ndarray, tpr: np.ndarray) -> float:
    return float(np.trapezoid(tpr, fpr))


def average_precision(recall: np.ndarray, precision: np.ndarray) -> float:
    """sum_n (R_n - R_{n-1}) P_n: each precision weighted by the recall it adds."""
    return float(np.sum(np.diff(recall) * precision[1:]))


def roc_example() -> None:
    """The ROC curve of the doc's six-score example, with its area shaded."""
    pos = np.array([0.9, 0.7, 0.4])
    neg = np.array([0.8, 0.3, 0.2])
    fpr, tpr, _, _ = curves(pos, neg)
    thresholds = ["above all", "0.9", "0.8", "0.7", "0.4", "0.3", "0.2"]

    fig, ax = plt.subplots(figsize=(5.2, 4.8))
    ax.fill_between(fpr, tpr, step=None, color=BLUE, alpha=0.15)
    ax.plot(
        fpr,
        tpr,
        color=BLUE,
        lw=2,
        marker="o",
        label=f"model (AUROC = {auroc(fpr, tpr):.2f})",
    )
    ax.plot([0, 1], [0, 1], color=GRAY, ls="--", label="random guessing (0.50)")
    offsets = [(6, -12), (-28, 4), (6, -12), (-26, 4), (6, -12), (6, -12), (-40, -14)]
    for x, y, label, off in zip(fpr, tpr, thresholds, offsets, strict=True):
        ax.annotate(label, (x, y), textcoords="offset points", xytext=off, fontsize=8)
    ax.set_xlabel("false positive rate")
    ax.set_ylabel("true positive rate (recall)")
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.05)
    ax.set_aspect("equal")
    ax.legend(loc="lower right", fontsize=8, frameon=False)
    ax.set_title("Lowering the threshold, one score at a time", loc="left", fontsize=10)
    save(fig, "roc-example")


def roc_pr_imbalance() -> None:
    """The same model on balanced data and with ten times as many negatives:
    the ROC curves match, the precision-recall curves don't. Each negative is
    repeated ten times, so only the share of positives changes, not the scores."""
    pos = RNG.normal(1.5, 1.0, 300)
    neg = RNG.normal(0.0, 1.0, 300)
    cases = [
        ("1 positive : 1 negative", neg),
        ("1 positive : 10 negatives", np.tile(neg, 10)),
    ]
    fig, (roc_ax, pr_ax) = plt.subplots(1, 2, figsize=(10, 4.6))
    for (label, negatives), color in zip(cases, [BLUE, ORANGE], strict=True):
        fpr, tpr, recall, precision = curves(pos, negatives)
        share = pos.size / (pos.size + negatives.size)
        # The balanced curve is drawn wide and the other dashed on top, so both show.
        wide = color == BLUE
        roc_ax.plot(
            fpr,
            tpr,
            color=color,
            lw=5 if wide else 1.6,
            alpha=0.45 if wide else 1,
            ls="-" if wide else "--",
            label=f"{label}: AUROC = {auroc(fpr, tpr):.2f}",
        )
        pr_ax.plot(
            recall,
            precision,
            color=color,
            lw=1.8,
            drawstyle="steps-post",
            label=f"{label}: AP = {average_precision(recall, precision):.2f}",
        )
        pr_ax.axhline(
            share, color=color, ls="--", lw=1, label=f"random guessing ({share:.2f})"
        )
    roc_ax.plot(
        [0, 1], [0, 1], color=GRAY, ls="--", lw=1, label="random guessing (0.50)"
    )
    roc_ax.set(xlabel="false positive rate", ylabel="true positive rate (recall)")
    roc_ax.set_title("ROC: the two curves are the same", loc="left", fontsize=10)
    pr_ax.set(xlabel="recall", ylabel="precision", ylim=(0, 1.02))
    pr_ax.set_title("Precision-recall: they don't", loc="left", fontsize=10)
    roc_ax.set_xlim(0, 1)
    pr_ax.set_xlim(0, 1)
    roc_ax.legend(fontsize=8, frameon=False, loc="lower right")
    pr_ax.legend(fontsize=8, frameon=False, loc="lower left", bbox_to_anchor=(0, 0.12))
    save(fig, "roc-pr-imbalance")


def paired_runs() -> None:
    """Two methods run with the same ten seeds: seen as two clouds the scores
    overlap, seen seed by seed one method wins almost every time."""
    rng = np.random.default_rng(3)  # its own seed: the other figures don't change
    seeds = np.arange(1, 11)
    shared = rng.normal(0.0, 0.02, seeds.size)  # what a seed does to both methods
    a = 0.80 + shared + rng.normal(0.0, 0.004, seeds.size)
    b = 0.795 + shared + rng.normal(0.0, 0.004, seeds.size)
    diff = a - b
    wins = int(np.sum(diff > 0))

    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.2))
    for x, (scores, color) in enumerate([(a, BLUE), (b, ORANGE)]):
        left.scatter(np.full(scores.size, x), scores, color=color, s=30, zorder=3)
        left.errorbar(
            x + 0.18,
            scores.mean(),
            yerr=scores.std(ddof=1),
            fmt="o",
            color="black",
            capsize=4,
        )
        left.text(x + 0.25, scores.mean(), f"mean {scores.mean():.3f}", fontsize=8)
    for i in range(seeds.size):
        left.plot([0, 1], [a[i], b[i]], color=GRAY, lw=0.6, alpha=0.6, zorder=1)
    left.set(xticks=[0, 1], xticklabels=["method A", "method B"], xlim=(-0.4, 1.8))
    left.set_ylabel("score (higher is better)")
    left.set_title("Side by side: the spreads overlap", loc="left", fontsize=10)

    right.bar(seeds, diff, color=[BLUE if d > 0 else ORANGE for d in diff])
    right.axhline(0, color="black", lw=0.8)
    right.set(xticks=seeds, xlabel="seed", ylabel="score of A minus score of B")
    right.set_title(
        f"Seed by seed: A wins {wins} of {seeds.size}", loc="left", fontsize=10
    )
    save(fig, "paired-runs")


def mean_sd_se() -> None:
    """One method run with ten seeds: the mean, the standard deviation (how far
    a run strays) and the standard error (how far the mean may be off); then, as
    runs are added, the standard deviation settles while the standard error
    shrinks."""
    rng = np.random.default_rng(5)  # its own seed: the other figures don't change
    true_mean, true_sd = 0.80, 0.03
    runs = rng.normal(true_mean, true_sd, 10)
    mean, sd = runs.mean(), runs.std(ddof=1)
    se = sd / np.sqrt(runs.size)

    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.4))
    x = np.arange(1, runs.size + 1)
    left.axhspan(mean - sd, mean + sd, color=BLUE, alpha=0.12)
    left.axhspan(mean - se, mean + se, color=BLUE, alpha=0.35)
    left.axhline(mean, color="black", lw=1.2)
    left.scatter(x, runs, color=BLUE, s=36, zorder=3)
    left.text(10.7, mean, f"mean {mean:.3f}", va="center", fontsize=9)
    left.text(10.7, mean + sd, f"+1 SD ({sd:.3f})", va="center", fontsize=9)
    left.text(10.7, mean - sd, "-1 SD", va="center", fontsize=9)
    left.text(10.7, mean + 1.4 * se, f"±1 SE ({se:.3f})", va="center", fontsize=9)
    left.set(xticks=x, xlim=(0.3, 13.5), xlabel="run (seed)", ylabel="score")
    left.set_title("Ten runs of one method", loc="left", fontsize=10)

    many = rng.normal(true_mean, true_sd, 100)
    ns = np.arange(2, many.size + 1)
    sds = np.array([many[:n].std(ddof=1) for n in ns])
    right.plot(ns, sds, color=BLUE, lw=1.6, label="standard deviation (SD)")
    right.plot(ns, sds / np.sqrt(ns), color=ORANGE, lw=1.6, label="standard error (SE)")
    right.axhline(true_sd, color=GRAY, ls="--", lw=1)
    right.text(100, true_sd + 0.001, "true spread of one run", ha="right", fontsize=8)
    right.set(xlabel="number of runs", ylabel="spread", ylim=(0, 0.045))
    right.legend(frameon=False, fontsize=9, loc="center right")
    right.set_title(
        "More runs: SD settles, SE keeps shrinking", loc="left", fontsize=10
    )
    save(fig, "mean-sd-se")


def four_cases() -> None:
    """Forty items, ten real positives on the left and thirty real negatives on
    the right; the box holds what the model called positive. Precision and
    recall are counted from the picture."""
    pos = np.array([(x, y) for x in (0.5, 1.2) for y in (0.5, 1.3, 2.1, 2.9, 3.7)])
    neg = np.array(
        [
            (x, y)
            for x in (2.3, 3.0, 3.7, 4.4, 5.1, 5.8)
            for y in (0.5, 1.3, 2.1, 2.9, 3.7)
        ]
    )
    # What the model called positive: a box over two columns of each class.
    x0, x1, y0, y1 = 0.15, 2.65, 0.9, 4.05

    def inside_box(points):
        return (
            (points[:, 0] > x0)
            & (points[:, 0] < x1)
            & (points[:, 1] > y0)
            & (points[:, 1] < y1)
        )

    called_pos, called_neg = inside_box(pos), inside_box(neg)
    tp, fn = int(called_pos.sum()), int((~called_pos).sum())
    fp, tn = int(called_neg.sum()), int((~called_neg).sum())

    fig, (ax, text) = plt.subplots(
        1, 2, figsize=(11, 4.6), gridspec_kw={"width_ratios": [1.6, 1]}
    )
    ax.axvspan(0, 1.75, color=ORANGE, alpha=0.12)
    ax.axvspan(1.75, 6.3, color=BLUE, alpha=0.08)
    ax.text(0.85, 4.75, "real positives", ha="center", fontsize=9)
    ax.text(4.05, 4.75, "real negatives", ha="center", fontsize=9)
    for points, inside, color in [(pos, called_pos, ORANGE), (neg, called_neg, BLUE)]:
        ax.scatter(*points[inside].T, s=70, color=color, edgecolor="black", zorder=3)
        ax.scatter(*points[~inside].T, s=70, facecolor="white", edgecolor=color, lw=1.5)
    ax.add_patch(
        FancyBboxPatch(
            (x0, y0),
            x1 - x0,
            y1 - y0,
            boxstyle="round,pad=0.05,rounding_size=0.3",
            fill=False,
            color="black",
            lw=1.8,
        )
    )
    ax.text((x0 + x1) / 2, y1 + 0.18, "called positive", ha="center", fontsize=9)
    ax.set(xlim=(0, 6.3), ylim=(0.1, 5.0), xticks=[], yticks=[], aspect="equal")
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.set_title(
        "Filled: called positive · hollow: called negative", loc="left", fontsize=10
    )

    precision, recall = tp / (tp + fp), tp / (tp + fn)
    f1 = 2 * precision * recall / (precision + recall)
    accuracy = (tp + tn) / (tp + tn + fp + fn)
    lines = [
        f"true positives   tp = {tp}   (filled orange)",
        f"false positives  fp = {fp}   (filled blue)",
        f"false negatives  fn = {fn}   (hollow orange)",
        f"true negatives   tn = {tn}  (hollow blue)",
        "",
        f"precision = tp / (tp + fp) = {tp}/{tp + fp} = {precision:.2f}",
        f"recall    = tp / (tp + fn) = {tp}/{tp + fn} = {recall:.2f}",
        f"F1        = {f1:.2f}",
        f"accuracy  = (tp + tn) / all = {tp + tn}/{tp + tn + fp + fn} = {accuracy:.2f}",
    ]
    text.text(0, 0.95, "\n".join(lines), va="top", family="monospace", fontsize=9.5)
    text.axis("off")
    save(fig, "four-cases")


def threshold_tradeoff() -> None:
    """Scores of positives and negatives overlap; moving the threshold trades
    precision against recall."""
    rng = np.random.default_rng(11)  # its own seed: the other figures don't change
    pos = rng.normal(2.0, 1.0, 400)
    neg = rng.normal(0.0, 1.0, 400)
    shown = 1.2

    thresholds = np.linspace(-1.5, 4, 300)
    tp = np.array([(pos >= t).sum() for t in thresholds])
    fp = np.array([(neg >= t).sum() for t in thresholds])
    called = tp + fp
    precision = np.where(called > 0, tp / np.maximum(called, 1), np.nan)
    recall = tp / pos.size
    f1 = 2 * precision * recall / (precision + recall)

    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.2))
    bins = np.linspace(-3.5, 5.5, 40)
    left.hist(neg, bins=bins, color=BLUE, alpha=0.6, label="real negatives")
    left.hist(pos, bins=bins, color=ORANGE, alpha=0.6, label="real positives")
    left.axvline(shown, color="black", lw=1.5)
    left.text(shown + 0.1, left.get_ylim()[1] * 0.92, "threshold", fontsize=9)
    left.text(shown + 0.1, left.get_ylim()[1] * 0.83, "called positive →", fontsize=9)
    left.set(xlabel="score", ylabel="number of items", yticks=[])
    left.legend(frameon=False, fontsize=9, loc="upper left")
    left.set_title("The scores of the two classes overlap", loc="left", fontsize=10)

    right.plot(thresholds, precision, color=BLUE, lw=1.8, label="precision")
    right.plot(thresholds, recall, color=ORANGE, lw=1.8, label="recall")
    right.plot(thresholds, f1, color=GRAY, lw=1.4, ls="--", label="F1")
    right.axvline(shown, color="black", lw=1.5)
    right.set(xlabel="threshold", ylabel="value", ylim=(0, 1.03))
    right.legend(frameon=False, fontsize=9, loc="lower left")
    right.set_title(
        "Raising the threshold: precision up, recall down", loc="left", fontsize=10
    )
    save(fig, "threshold-tradeoff")


def auroc_pairs() -> None:
    """The six items of the AUROC example on a score line, colored by their real
    class; then every positive-negative pair, won when the positive scores higher."""
    pos = [0.9, 0.7, 0.4]
    neg = [0.8, 0.3, 0.2]
    green, red = "#2ca02c", "#d62728"

    fig, (line, grid) = plt.subplots(
        1, 2, figsize=(12, 3.6), gridspec_kw={"width_ratios": [1.5, 1]}
    )
    line.axhline(0, color=GRAY, lw=1, zorder=1)
    for s in pos:
        line.scatter(s, 0, s=260, color=ORANGE, edgecolor="black", zorder=3)
        line.text(s, 0.13, f"{s}", ha="center", fontsize=10)
    for s in neg:
        line.scatter(s, 0, s=260, color=BLUE, edgecolor="black", zorder=3)
        line.text(s, 0.13, f"{s}", ha="center", fontsize=10)
    line.scatter([], [], s=120, color=ORANGE, edgecolor="black", label="real positive")
    line.scatter([], [], s=120, color=BLUE, edgecolor="black", label="real negative")
    line.annotate(
        "",
        xy=(1.0, -0.22),
        xytext=(0.1, -0.22),
        arrowprops={"arrowstyle": "->", "color": GRAY},
    )
    line.text(
        0.55,
        -0.32,
        "score given by the model (higher: more likely positive)",
        ha="center",
        fontsize=9,
        color=GRAY,
    )
    line.set(xlim=(0.05, 1.05), ylim=(-0.4, 0.35), yticks=[], xticks=[])
    for side in ("left", "bottom"):
        line.spines[side].set_visible(False)
    line.legend(loc="upper left", frameon=False, fontsize=9, ncol=2)
    line.set_title("Six items on the score line", loc="left", fontsize=10)

    for i, p in enumerate(pos):
        for j, n in enumerate(neg):
            won = p > n
            grid.add_patch(
                plt.Rectangle((j, 2 - i), 1, 1, color=green if won else red, alpha=0.3)
            )
            grid.text(
                j + 0.5,
                2 - i + 0.5,
                f"{p} vs {n}\n{'won' if won else 'lost'}",
                ha="center",
                va="center",
                fontsize=9,
            )
    grid.set(
        xlim=(0, 3),
        ylim=(0, 3),
        xticks=[0.5, 1.5, 2.5],
        xticklabels=[f"negative {n}" for n in neg],
        yticks=[2.5, 1.5, 0.5],
        yticklabels=[f"positive {p}" for p in pos],
        aspect="equal",
    )
    grid.tick_params(length=0, labelsize=9)
    wins = sum(p > n for p in pos for n in neg)
    grid.set_title(
        f"Every pair: the positive won {wins} of 9 → AUROC = {wins}/9 ≈ {wins / 9:.2f}",
        loc="left",
        fontsize=10,
    )
    save(fig, "auroc-pairs")


def mae_vs_rmse() -> None:
    """Two sets of ten errors with the same MAE: spread evenly, or one big miss.
    RMSE tells them apart."""
    even = np.ones(10)
    one_big = np.zeros(10)
    one_big[6] = 10
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, errs, title in [
        (axes[0], even, "Ten errors of 1"),
        (axes[1], one_big, "Nine errors of 0, one of 10"),
    ]:
        mae = np.abs(errs).mean()
        rmse = np.sqrt((errs**2).mean())
        ax.bar(np.arange(1, 11), errs, color=ORANGE, width=0.7)
        ax.set(xticks=np.arange(1, 11), xlabel="prediction", ylim=(0, 11))
        ax.set_title(
            f"{title}: MAE = {mae:.2f}, RMSE = {rmse:.2f}", loc="left", fontsize=10
        )
    axes[0].set_ylabel("size of the error")
    save(fig, "mae-vs-rmse")


def mape_problems() -> None:
    """The two weak spots of the MAPE: true values near zero blow it up, and
    forecasts that are too high cost more than forecasts that are too low."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4))
    true = np.array([100, 50, 10, 2, 0.5])
    err = 1.0
    pct = 100 * err / true
    left.bar([f"{v:g}" for v in true], pct, color=ORANGE)
    for i, v in enumerate(pct):
        left.text(i, v * 1.15, f"{v:g}%", ha="center", fontsize=9)
    left.set(
        yscale="log",
        ylim=(0.5, 800),
        xlabel="true value (the error is always 1)",
        ylabel="percentage error (log scale)",
    )
    left.set_title(
        "The same error of 1, as the true value nears 0", loc="left", fontsize=10
    )
    cases = ["true value 150", "true value 50"]
    vals = [100 * 50 / 150, 100 * 50 / 50]
    right.bar(cases, vals, color=[BLUE, ORANGE], width=0.5)
    for i, v in enumerate(vals):
        right.text(i, v + 2, f"{v:.0f}%", ha="center", fontsize=9)
    right.set(ylim=(0, 120), ylabel="percentage error")
    right.set_title(
        "Forecast 100, off by 50 both times: too low vs too high",
        loc="left",
        fontsize=10,
    )
    save(fig, "mape-problems")


def mase_example() -> None:
    """MASE: the model's average error on new data, divided by the average error
    of the naive forecast (each value predicted as the previous one) on the
    training data."""
    rng = np.random.default_rng(41)  # its own seed: the other figures don't change
    t = np.arange(80)
    y = 10 + 3 * np.sin(2 * np.pi * t / 20) + 0.6 * rng.standard_normal(t.size)
    split = 60
    naive_err = np.abs(np.diff(y[:split])).mean()
    model = 10 + 3 * np.sin(2 * np.pi * t[split:] / 20)  # a model that knows the rhythm
    model_err = np.abs(y[split:] - model).mean()
    mase = model_err / naive_err
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(t[:split], y[:split], color=BLUE, lw=1.4, label="training data")
    ax.plot(
        t[1:split],
        y[: split - 1],
        color=GRAY,
        lw=1,
        ls="--",
        label=f"naive forecast on training data: average error {naive_err:.2f}",
    )
    ax.plot(t[split:], y[split:], color=BLUE, lw=1.4, alpha=0.5, label="new data")
    ax.plot(
        t[split:],
        model,
        color=ORANGE,
        lw=1.8,
        label=f"the model on new data: average error {model_err:.2f}",
    )
    ax.axvline(split, color="black", lw=0.8)
    ax.set(xlabel="time step", yticks=[])
    ax.legend(frameon=False, fontsize=8.5, loc="lower left")
    ax.set_title(
        f"MASE = {model_err:.2f} / {naive_err:.2f} = {mase:.2f}:"
        " below 1, the model beats the naive forecast",
        loc="left",
        fontsize=10,
    )
    save(fig, "mase-example")


def auprc_example() -> None:
    """The precision-recall curve of the six-score example, with average
    precision as rectangles: each rise in recall times the precision there."""
    recall = [0, 1 / 3, 1 / 3, 2 / 3, 1, 1, 1]
    precision = [1, 1, 1 / 2, 2 / 3, 3 / 4, 3 / 5, 1 / 2]
    labels = ["", "0.9", "0.8", "0.7", "0.4", "0.3", "0.2"]
    fig, ax = plt.subplots(figsize=(6, 4.6))
    for r0, r1, pr in [(0, 1 / 3, 1), (1 / 3, 2 / 3, 2 / 3), (2 / 3, 1, 3 / 4)]:
        ax.add_patch(plt.Rectangle((r0, 0), r1 - r0, pr, color=ORANGE, alpha=0.25))
        ax.text((r0 + r1) / 2, 0.22, f"1/3 \u00d7 {pr:.2f}", ha="center", fontsize=8.5)
    # Points only: joining them with straight lines would overstate the area.
    ax.scatter(recall[1:], precision[1:], color=BLUE, s=40, zorder=3)
    for r, pr, lab in zip(recall[1:], precision[1:], labels[1:], strict=True):
        ax.annotate(lab, (r, pr), xytext=(6, 4), textcoords="offset points", fontsize=8)
    ax.axhline(0.5, color=GRAY, ls="--", lw=1)
    ax.text(
        1.07,
        0.47,
        "random\nguessing\n0.5",
        fontsize=8,
        color=GRAY,
        ha="right",
        va="top",
    )
    ax.set(xlim=(0, 1.08), ylim=(0, 1.08), xlabel="recall", ylabel="precision")
    ax.set_title(
        "Average precision = 0.33 + 0.22 + 0.25 \u2248 0.81", loc="left", fontsize=10
    )
    save(fig, "auprc-example")


# --- Model selection ----------------------------------------------------------------

GREEN, PURPLE, RED = "#2ca02c", "#9467bd", "#d62728"


def selection_optimism() -> None:
    """Configurations that are all equally good (true accuracy 0.80), each scored on
    a validation set and a test set of 200 items. Picking the best one by its score
    and reporting that same score is optimistic, more so the more configurations are
    tried; reporting the winner's score on data not used to pick it is not."""
    rng = np.random.default_rng(21)  # its own seed: the other figures don't change
    p, n, reps = 0.80, 200, 4000
    ks = np.array([1, 2, 5, 10, 20, 50, 100])

    fig, (left, right) = plt.subplots(
        1, 2, figsize=(11, 4.4), gridspec_kw={"width_ratios": [1, 1.25]}
    )
    k_demo = 50
    test = rng.binomial(n, p, k_demo) / n
    fresh = rng.binomial(n, p, k_demo) / n
    best = int(np.argmax(test))
    jitter = rng.uniform(-0.12, 0.12, k_demo)
    left.scatter(jitter, test, color=GRAY, s=18, alpha=0.7)
    left.scatter(jitter[best], test[best], color=ORANGE, s=60, zorder=3)
    left.scatter(1 + jitter[best], fresh[best], color=BLUE, s=60, zorder=3)
    left.plot(
        [jitter[best], 1 + jitter[best]],
        [test[best], fresh[best]],
        color=GRAY,
        ls=":",
        lw=1,
    )
    left.axhline(p, color="black", lw=1, ls="--")
    left.text(1.45, p + 0.002, "true accuracy\nof every one", fontsize=8, va="bottom")
    left.annotate(
        f"best of {k_demo}: {test[best]:.3f}",
        (jitter[best], test[best]),
        xytext=(12, 2),
        textcoords="offset points",
        fontsize=8.5,
        color=ORANGE,
    )
    left.annotate(
        f"same model, new test set: {fresh[best]:.3f}",
        (1 + jitter[best], fresh[best]),
        xytext=(-40, -16),
        textcoords="offset points",
        fontsize=8.5,
        color=BLUE,
    )
    left.set(
        xticks=[0, 1],
        xticklabels=[
            f"{k_demo} configurations\non one test set",
            "the winner\nre-tested",
        ],
        xlim=(-0.5, 1.9),
        ylabel="accuracy measured on 200 items",
    )
    left.set_title("Picking the best by its test score", loc="left", fontsize=10)

    on_test, on_val, val_then_test = [], [], []
    for k in ks:
        val = rng.binomial(n, p, (reps, k)) / n
        tst = rng.binomial(n, p, (reps, k)) / n
        on_test.append(tst.max(axis=1).mean())
        on_val.append(val.max(axis=1).mean())
        pick = val.argmax(axis=1)
        val_then_test.append(tst[np.arange(reps), pick].mean())
    right.plot(
        ks, on_test, "o-", color=ORANGE, label="chosen on test, reported on test"
    )
    right.plot(
        ks,
        on_val,
        "s--",
        color=ORANGE,
        alpha=0.55,
        label="chosen on validation, reported on validation",
    )
    right.plot(
        ks,
        val_then_test,
        "o-",
        color=BLUE,
        label="chosen on validation, reported on test",
    )
    right.axhline(p, color="black", lw=1, ls="--")
    for k, v in zip(ks, on_test, strict=True):
        if k in (1, 10, 100):
            right.annotate(
                f"{v:.3f}",
                (k, v),
                xytext=(0, 7),
                textcoords="offset points",
                ha="center",
                fontsize=8,
                color=ORANGE,
            )
    right.set(
        xscale="log",
        xlabel="configurations tried",
        ylabel="reported accuracy (average of 4,000 repeats)",
        ylim=(0.79, 0.88),
    )
    right.set_xticks(ks, [str(k) for k in ks])
    right.legend(frameon=False, fontsize=8.5, loc="upper left")
    right.set_title("The more you try, the more optimistic", loc="left", fontsize=10)
    save(fig, "selection-optimism")
    print(
        f"  demo: best of {k_demo} on test {test[best]:.3f}, "
        f"re-tested {fresh[best]:.3f}"
    )
    first5 = test[:5]
    print(
        f"  first five test scores {np.round(first5, 3)}, "
        f"fresh {np.round(fresh[:5], 3)}"
    )
    for k, a, b, c in zip(ks, on_test, on_val, val_then_test, strict=True):
        print(
            f"  K={k}: test-picked {a:.4f}, val-picked on val {b:.4f}, on test {c:.4f}"
        )


def grid_vs_random() -> None:
    """Nine trials of a search over two settings, of which only one matters: a grid
    tries the important one at three values, random search at nine."""
    rng = np.random.default_rng(22)  # its own seed: the other figures don't change

    def g(x):
        return np.exp(-((x - 0.62) ** 2) / (2 * 0.1**2))

    grid = np.array(
        [(x, y) for x in (1 / 6, 3 / 6, 5 / 6) for y in (1 / 6, 3 / 6, 5 / 6)]
    )
    rand = rng.uniform(0, 1, (9, 2))
    xs = np.linspace(0, 1, 400)
    fig = plt.figure(figsize=(10, 5.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 2.6])
    for col, (name, pts, color) in enumerate(
        [("Grid search", grid, ORANGE), ("Random search", rand, BLUE)]
    ):
        top = fig.add_subplot(gs[0, col])
        main = fig.add_subplot(gs[1, col])
        top.plot(xs, g(xs), color="black", lw=1.2)
        for x in pts[:, 0]:
            top.plot([x, x], [0, g(x)], color=color, lw=1)
            top.scatter([x], [g(x)], color=color, s=18, zorder=3)
        best = g(pts[:, 0]).max()
        distinct = len(np.unique(np.round(pts[:, 0], 6)))
        top.set_title(
            f"{name}: {distinct} values tried, best score {best:.2f}",
            loc="left",
            fontsize=10,
        )
        top.set(xlim=(0, 1), yticks=[0, 1], ylim=(0, 1.15), ylabel="score")
        top.tick_params(labelbottom=False)
        main.scatter(pts[:, 0], pts[:, 1], color=color, s=50, zorder=3, clip_on=False)
        main.set(
            xlim=(0, 1),
            ylim=(0, 1),
            xlabel="important setting",
            ylabel="unimportant setting" if col == 0 else "",
        )
        print(f"  {name}: best score {best:.3f} from {distinct} distinct values")
    save(fig, "grid-vs-random")
    many = g(rng.uniform(0, 1, (10000, 9))).max(axis=1)
    grid_best = g(grid[:, 0]).max()
    print(
        f"  random search over 10,000 repeats: mean best {many.mean():.2f}, "
        f"beats the grid in {np.mean(many > grid_best):.0%}"
    )


def nested_cv() -> None:
    """Nested cross-validation: an outer loop of five folds scores the whole
    procedure; inside each outer training part, an inner loop of four folds chooses
    the configuration."""
    fig, ax = plt.subplots(figsize=(10, 5.0))
    k_out, k_in = 5, 4
    w = 1.6
    for r in range(k_out):
        y = 8.5 - r * 0.8
        for c in range(k_out):
            test = c == r
            ax.add_patch(
                plt.Rectangle(
                    (c * w, y),
                    w * 0.96,
                    0.6,
                    facecolor=ORANGE if test else BLUE,
                    alpha=0.85 if test else 0.35,
                    edgecolor="white",
                )
            )
        ax.text(-0.15, y + 0.3, f"outer split {r + 1}", ha="right", va="center")
    ax.text(0, 9.35, "Outer loop: score the procedure", fontweight="bold")
    # inner loop of outer split 1: its training part (folds 2-5) is split again
    x0, span = w, (k_out - 1) * w
    ax.annotate(
        "",
        xy=(x0 + span / 2, 4.1),
        xytext=(x0 + span / 2, 8.45),
        arrowprops=dict(arrowstyle="->", color=GRAY),
    )
    ax.text(0, 3.55, "Inner loop, inside outer split 1: choose", fontweight="bold")
    for r in range(k_in):
        y = 2.6 - r * 0.8
        for c in range(k_in):
            val = c == r
            ax.add_patch(
                plt.Rectangle(
                    (x0 + c * span / k_in, y),
                    span / k_in * 0.96,
                    0.6,
                    facecolor=GREEN if val else BLUE,
                    alpha=0.85 if val else 0.35,
                    edgecolor="white",
                )
            )
        ax.text(x0 - 0.15, y + 0.3, f"inner split {r + 1}", ha="right", va="center")
    notes = [
        (BLUE, 0.35, "training"),
        (GREEN, 0.85, "validation: compare configurations"),
        (ORANGE, 0.85, "test: score the chosen one, once"),
    ]
    for i, (color, alpha, label) in enumerate(notes):
        ax.add_patch(
            plt.Rectangle(
                (k_out * w + 0.5, 8.6 - i * 0.7), 0.4, 0.4, facecolor=color, alpha=alpha
            )
        )
        ax.text(k_out * w + 1.05, 8.8 - i * 0.7, label, va="center", fontsize=9)
    ax.text(
        k_out * w + 0.5,
        6.2,
        "For each outer split:\n"
        "1. run the inner loop on its\n    training part only;\n"
        "2. retrain the winner on that\n    whole training part;\n"
        "3. score it on the outer test fold.\n"
        "Report the average of the five\nouter scores.",
        va="top",
        fontsize=9,
    )
    ax.set(xlim=(-2.2, k_out * w + 5.2), ylim=(-0.2, 9.8))
    ax.axis("off")
    save(fig, "nested-cv")


def threshold_rules() -> None:
    """Four ways to set an anomaly threshold on the same detector, judged by F1 on
    one test set: a percentile of normal validation scores (no labels), an assumed
    contamination rate (no labels), the best F1 on a labeled validation set, and the
    best F1 on the test set itself (an oracle)."""
    rng = np.random.default_rng(36)  # its own seed: the other figures don't change

    def sample(n, share):
        k = round(n * share)
        scores = np.r_[rng.normal(0, 1, n - k), rng.normal(2.6, 1, k)]
        labels = np.r_[np.zeros(n - k, bool), np.ones(k, bool)]
        return scores, labels

    def f1_at(scores, labels, t):
        flags = scores >= t
        tp = np.sum(flags & labels)
        fp = np.sum(flags & ~labels)
        fn = np.sum(~flags & labels)
        return 0.0 if tp == 0 else 2 * tp / (2 * tp + fp + fn)

    share = 0.02
    normal_val = rng.normal(0, 1, 5000)  # validation data known to be normal
    val_s, val_y = sample(5000, share)  # labeled validation data
    test_s, test_y = sample(5000, share)
    ts = np.linspace(0, 5, 501)
    f1_test = np.array([f1_at(test_s, test_y, t) for t in ts])
    f1_val = np.array([f1_at(val_s, val_y, t) for t in ts])
    rules = [
        ("99th percentile of normal validation scores", np.percentile(normal_val, 99)),
        (
            f"assumed contamination {share:.0%} (top 2% of validation scores)",
            np.percentile(val_s, 100 * (1 - share)),
        ),
        ("best F1 on labeled validation data", ts[np.argmax(f1_val)]),
        ("best F1 on the test set (oracle)", ts[np.argmax(f1_test)]),
    ]
    colors = [GREEN, PURPLE, BLUE, ORANGE]

    fig, (left, right) = plt.subplots(1, 2, figsize=(11.5, 4.4))
    bins = np.linspace(-4, 6.5, 64)
    left.hist(test_s[~test_y], bins=bins, color=GRAY, alpha=0.6, label="normal")
    left.hist(test_s[test_y], bins=bins, color=RED, alpha=0.8, label="anomalous")
    left.set_yscale("log")
    for (_name, t), c in zip(rules, colors, strict=True):
        left.axvline(t, color=c, lw=1.6)
    left.set(xlabel="anomaly score", ylabel="test items (log scale)")
    left.legend(frameon=False, fontsize=8.5, loc="upper right")
    left.set_title(
        f"Test scores: {test_y.sum()} anomalies among {test_y.size:,} items;\n"
        "lines: the four thresholds, colors as on the right",
        loc="left",
        fontsize=10,
    )
    right.plot(ts, f1_test, color="black", lw=1.2)
    printed = []
    for (name, t), c in zip(rules, colors, strict=True):
        v = f1_at(test_s, test_y, t)
        right.scatter([t], [v], color=c, s=55, zorder=3, label=f"{name}: {v:.2f}")
        printed.append((name, t, v))
    right.set(xlabel="threshold", ylabel="F1 on the test set", ylim=(0, 1))
    right.legend(frameon=False, fontsize=8, loc="upper left")
    right.set_title("Test F1 for each threshold", loc="left", fontsize=10)
    save(fig, "threshold-rules")
    for name, t, v in printed:
        print(f"  {name}: threshold {t:.2f}, test F1 {v:.3f}")
    for wrong in (0.005, 0.05):
        t = np.percentile(val_s, 100 * (1 - wrong))
        print(
            f"  assumed {wrong:.1%}: threshold {t:.2f}, "
            f"test F1 {f1_at(test_s, test_y, t):.3f}"
        )

    # how optimistic is the oracle? choose on one test set, score on a fresh one
    oracle, fresh_scores = [], []
    for _ in range(300):
        s1, y1 = sample(5000, share)
        s2, y2 = sample(5000, share)
        f = np.array([f1_at(s1, y1, t) for t in ts])
        t_best = ts[np.argmax(f)]
        oracle.append(f.max())
        fresh_scores.append(f1_at(s2, y2, t_best))
    oracle, fresh_scores = np.array(oracle), np.array(fresh_scores)
    print(
        f"  oracle F1 {oracle.mean():.3f} vs same threshold on fresh test "
        f"{fresh_scores.mean():.3f} (300 repeats)"
    )


if __name__ == "__main__":
    roc_example()
    roc_pr_imbalance()
    paired_runs()
    mean_sd_se()
    four_cases()
    threshold_tradeoff()
    auroc_pairs()
    mae_vs_rmse()
    mape_problems()
    mase_example()
    auprc_example()
    selection_optimism()
    grid_vs_random()
    nested_cv()
    threshold_rules()
