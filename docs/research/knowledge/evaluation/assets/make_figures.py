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


if __name__ == "__main__":
    roc_example()
    roc_pr_imbalance()
