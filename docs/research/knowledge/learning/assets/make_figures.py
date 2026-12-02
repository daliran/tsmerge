"""Draw the figures of the learning docs, in the folder above, into this one.

usage (from the repository root; matplotlib runs in a temporary uv environment, so it
is not a project dependency):
    uv run --no-project --with matplotlib==3.10.7 --with numpy python \
        docs/research/knowledge/learning/assets/make_figures.py

The synthetic figures are illustrative: made from simple formulas, with a fixed random
seed, so the same command always draws the same picture. The figures with published
numbers copy them from the verified literature notes, cited next to each. The PNGs are
committed next to this file; rerun it after changing a figure, and commit both.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parent
RNG = np.random.default_rng(7)
BLUE, ORANGE, GREEN, GRAY = "#1f77b4", "#ff7f0e", "#2ca02c", "#7f7f7f"
LIGHT = "#d9d9d9"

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


def pretext_tasks() -> None:
    """Self-supervised tasks on three kinds of data: hide part of the data, and
    train the model to fill it in. The hidden part is the label."""
    fig, (text_ax, img_ax, ts_ax) = plt.subplots(
        1, 3, figsize=(13, 3.6), gridspec_kw={"width_ratios": [1.3, 0.8, 1.3]}
    )

    words = ["The", "cat", "sat", "on", "the", "mat"]
    hidden = {2, 5}
    x = 0.02
    for k, w in enumerate(words):
        shown = "____" if k in hidden else w
        color = ORANGE if k in hidden else "black"
        text_ax.text(x, 0.62, shown, fontsize=14, color=color, family="monospace")
        x += 0.03 + 0.032 * max(len(w), 4)
    text_ax.text(0.02, 0.32, "to predict:  sat,  mat", fontsize=11, color=ORANGE)
    text_ax.axis("off")
    text_ax.set_title("Text: hide words, predict them", loc="left", fontsize=10)

    size, patch = 32, 8
    y, xx = np.mgrid[0:size, 0:size] / size
    img = np.zeros((size, size, 3))
    img[:] = np.stack([0.45 + 0.3 * y, 0.65 + 0.2 * y, 0.95 - 0.1 * y], axis=-1)
    img[y > 0.68] = (0.30, 0.62, 0.25)
    img[(xx > 0.25) & (xx < 0.5) & (y > 0.48) & (y < 0.75)] = (0.62, 0.42, 0.28)
    img[(y > 0.3) & (y < 0.48) & (np.abs(xx - 0.375) < (y - 0.3) * 0.9)] = (
        0.75,
        0.15,
        0.12,
    )
    for r, c in [(1, 1), (2, 2), (0, 3), (3, 0)]:
        img[r * patch : (r + 1) * patch, c * patch : (c + 1) * patch] = (
            1.0,
            0.85,
            0.65,
        )
    img_ax.imshow(img, interpolation="nearest")
    img_ax.set_xticks([])
    img_ax.set_yticks([])
    for spine in img_ax.spines.values():
        spine.set_visible(False)
    img_ax.set_title("Images: hide patches, predict them", loc="left", fontsize=10)

    t = np.arange(72)
    series = np.sin(2 * np.pi * t / 24) + 0.1 * RNG.standard_normal(t.size)
    cut = 54
    ts_ax.plot(t[: cut + 1], series[: cut + 1], color=BLUE, lw=1.6, label="seen")
    ts_ax.plot(t[cut:], series[cut:], color=ORANGE, lw=1.6, ls="--", label="to predict")
    ts_ax.axvspan(cut, t[-1], color=GRAY, alpha=0.15)
    ts_ax.set(xlabel="time", yticks=[])
    ts_ax.legend(frameon=False, fontsize=9, loc="lower left")
    ts_ax.set_title(
        "Time series: hide what comes next, predict it", loc="left", fontsize=10
    )
    save(fig, "pretext-tasks")


def pretraining_gains() -> None:
    """Published numbers: one large vision model (ViT-L) on ImageNet, trained from
    scratch, or pre-trained with a masked autoencoder and then adapted in two ways.
    From the he2022masked note (p. 4; Figure 5, p. 4, at 75% masking)."""
    labels = [
        "trained from scratch\non the labels",
        "pre-trained, then\nonly a new last layer\n(linear probing)",
        "pre-trained, then\nevery weight\n(full fine-tuning)",
    ]
    values = [82.5, 73.5, 84.9]
    colors = [GRAY, BLUE, ORANGE]
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.bar(labels, values, color=colors, width=0.55)
    for bar, v in zip(bars, values, strict=True):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.4, f"{v}%", ha="center")
    ax.set(ylim=(60, 90), ylabel="accuracy on ImageNet (%)")
    ax.set_title(
        "Same model, three ways to train it (he2022masked)", loc="left", fontsize=10
    )
    save(fig, "pretraining-gains")


def peft_options() -> None:
    """Which parts of a pre-trained model each kind of fine-tuning changes."""
    columns = [
        ("Full fine-tuning", ["train"] * 6, False),
        ("Partial: the last layers", ["frozen"] * 4 + ["train"] * 2, False),
        ("Linear probing: a new\nlast layer only", ["frozen"] * 5 + ["train"], False),
        ("Adapters or LoRA: small\nadded parts only", ["frozen"] * 6, True),
    ]
    fig, ax = plt.subplots(figsize=(12, 4.6))
    for c, (title, layers, added) in enumerate(columns):
        x0 = c * 3.0
        for k, state in enumerate(layers):
            y0 = k * 0.7
            color = ORANGE if state == "train" else LIGHT
            ax.add_patch(
                FancyBboxPatch(
                    (x0, y0),
                    2.0,
                    0.5,
                    boxstyle="round,pad=0.02,rounding_size=0.08",
                    color=color,
                    ec="black",
                    lw=0.8,
                )
            )
            if added:
                ax.add_patch(
                    FancyBboxPatch(
                        (x0 + 2.1, y0 + 0.08),
                        0.35,
                        0.34,
                        boxstyle="round,pad=0.02,rounding_size=0.05",
                        color=ORANGE,
                        ec="black",
                        lw=0.8,
                    )
                )
        ax.text(x0, 4.45, title, fontsize=10, fontweight="bold", va="bottom")
        ax.text(x0 + 1.0, -0.45, "input", ha="center", fontsize=8, color=GRAY)
    ax.add_patch(plt.Rectangle((0, -1.2), 0.3, 0.25, color=ORANGE, ec="black"))
    ax.text(0.4, -1.08, "trained", va="center", fontsize=9)
    ax.add_patch(plt.Rectangle((2.0, -1.2), 0.3, 0.25, color=LIGHT, ec="black"))
    ax.text(2.4, -1.08, "frozen: kept as pre-trained", va="center", fontsize=9)
    ax.set(xlim=(-0.2, 12), ylim=(-1.4, 5.2))
    ax.axis("off")
    save(fig, "peft-options")


def partial_finetuning() -> None:
    """Published numbers: accuracy as more of the last blocks of a pre-trained
    ViT-L are fine-tuned, from 0 (linear probing) to all 24. From the
    he2022masked note (Figure 9, p. 7)."""
    blocks = [0, 1, 2, 4, 6, 12, 18, 24]
    acc = [73.5, 81.0, 83.1, 84.2, 84.4, 84.6, 84.7, 84.9]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(blocks, acc, color=ORANGE, marker="o", lw=1.8)
    for b, a in zip(blocks, acc, strict=True):
        if b in (0, 1, 4, 24):
            ax.annotate(f"{a}%", (b, a), xytext=(6, -14), textcoords="offset points")
    ax.set(
        xticks=blocks,
        xlabel="number of last blocks fine-tuned (out of 24)",
        ylabel="accuracy on ImageNet (%)",
        ylim=(70, 87),
    )
    ax.set_title(
        "Tuning a few blocks gets most of the way (he2022masked)",
        loc="left",
        fontsize=10,
    )
    save(fig, "partial-finetuning")


def joint_gap() -> None:
    """Published numbers: joint training against the best continual method of
    each paper, on image benchmarks. From the verified literature notes."""
    cases = [
        ("ImageNet-R, 10 tasks\n(wang2026revitalizing)", 86.5, 83.2),
        ("average of 14 settings\n(anon2026quasi)", 87.38, 77.49),
        ("MiniImageNet, 20 tasks\n(li2025became)", 77.78, 70.06),
    ]
    x = np.arange(len(cases))
    fig, ax = plt.subplots(figsize=(9, 4.2))
    joint = [c[1] for c in cases]
    best = [c[2] for c in cases]
    b1 = ax.bar(
        x - 0.18, joint, 0.36, color=BLUE, label="joint training (all data at once)"
    )
    b2 = ax.bar(x + 0.18, best, 0.36, color=ORANGE, label="best continual method")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                h + 0.5,
                f"{h}",
                ha="center",
                fontsize=9,
            )
    ax.set(
        xticks=x,
        xticklabels=[c[0] for c in cases],
        ylim=(60, 95),
        ylabel="accuracy (%)",
    )
    ax.legend(frameon=False, fontsize=9, loc="upper right")
    ax.set_title("Joint training stays on top", loc="left", fontsize=10)
    save(fig, "joint-gap")


def pairs_from_series() -> None:
    """How one unlabeled series becomes many training examples, with no human
    labels: slide a window; the answer is the next value, or hidden steps."""
    rng = np.random.default_rng(31)  # its own seed: the other figures don't change
    t = np.arange(60)
    series = np.sin(2 * np.pi * t / 20) + 0.1 * rng.standard_normal(t.size)
    fig, (top, mid, bottom) = plt.subplots(3, 1, figsize=(10, 6.6), sharex=True)
    top.plot(t, series, color=BLUE, lw=1.4)
    top.set(yticks=[])
    top.set_title("One unlabeled series", loc="left", fontsize=10)
    for k, start in enumerate([5, 20, 35]):
        ctx = slice(start, start + 12)
        mid.plot(t[ctx], series[ctx] + 0 * k, color=BLUE, lw=1.6)
        mid.scatter([start + 12], [series[start + 12]], color=ORANGE, s=40, zorder=3)
        mid.axvspan(start, start + 12, color=GRAY, alpha=0.08)
    mid.scatter([], [], color=ORANGE, s=40, label="the answer: the next value")
    mid.plot([], [], color=BLUE, lw=1.6, label="the input: a window")
    mid.legend(
        frameon=False, fontsize=9, loc="lower right", bbox_to_anchor=(1, 1), ncol=2
    )
    mid.set(yticks=[])
    mid.set_title(
        "Task 1, predict what comes next: 3 examples", loc="left", fontsize=10
    )
    start = 20
    window = series[start : start + 24].copy()
    hidden = np.zeros(24, dtype=bool)
    hidden[[3, 4, 11, 12, 13, 19, 20]] = True
    tt = t[start : start + 24]
    bottom.plot(tt, np.where(hidden, np.nan, window), color=BLUE, lw=1.6, marker=".")
    bottom.scatter(tt[hidden], window[hidden], color=ORANGE, s=40, zorder=3)
    bottom.set(yticks=[], xlabel="time step")
    bottom.set_title(
        "Task 2, fill in the gaps: the hidden steps (orange) are the answer",
        loc="left",
        fontsize=10,
    )
    save(fig, "pairs-from-series")


def contrastive() -> None:
    """Contrastive learning in the space of representations: two altered views of
    the same example are pulled together, views of different examples pushed
    apart. Points placed by hand."""
    fig, (before, after) = plt.subplots(1, 2, figsize=(11, 4.6))
    colors = [BLUE, ORANGE, GREEN]
    names = ["photo of a cat", "photo of a car", "photo of a tree"]
    start = {
        0: [(0.2, 0.7), (0.75, 0.3)],
        1: [(0.3, 0.25), (0.65, 0.8)],
        2: [(0.5, 0.5), (0.15, 0.2)],
    }
    end = {
        0: [(0.18, 0.78), (0.24, 0.72)],
        1: [(0.78, 0.75), (0.84, 0.82)],
        2: [(0.55, 0.18), (0.48, 0.22)],
    }
    for ax, pts, title in [
        (before, start, "Before training: views of the same photo are far apart"),
        (after, end, "After: views of the same photo close, different photos apart"),
    ]:
        for k, c in enumerate(colors):
            (x1, y1), (x2, y2) = pts[k]
            ax.scatter([x1, x2], [y1, y2], color=c, s=90, zorder=3, label=names[k])
            ax.plot([x1, x2], [y1, y2], color=c, lw=1, ls="--", alpha=0.6)
        ax.set(xlim=(0, 1), ylim=(0, 1), xticks=[], yticks=[])
        ax.set_title(title, loc="left", fontsize=10)
    before.legend(frameon=False, fontsize=9, loc="upper right")
    after.annotate(
        "pulled together",
        (0.21, 0.75),
        xytext=(0.3, 0.92),
        arrowprops={"arrowstyle": "->"},
        fontsize=9,
    )
    after.annotate(
        "",
        (0.6, 0.72),
        xytext=(0.35, 0.72),
        arrowprops={"arrowstyle": "<->", "color": GRAY},
    )
    after.text(0.36, 0.66, "pushed apart", fontsize=9, color=GRAY)
    fig.text(
        0.01,
        -0.02,
        "Each photo appears twice, as two altered views (e.g. two different crops);"
        " the dashed line joins the two views.",
        fontsize=9,
        color=GRAY,
    )
    save(fig, "contrastive")


def transfer_gains() -> None:
    """Published numbers: pre-training with a masked autoencoder against
    supervised pre-training on labeled ImageNet, after fine-tuning on two other
    tasks, with the same large model (ViT-L). From the he2022masked note
    (Table 4 and Table 5, p. 8)."""
    tasks = [
        "object detection (COCO,\nbox average precision)",
        "segmentation (ADE20K,\nmean intersection over union)",
    ]
    supervised = [49.3, 49.9]
    mae = [53.3, 53.6]
    x = np.arange(2)
    fig, ax = plt.subplots(figsize=(8.5, 4))
    b1 = ax.bar(
        x - 0.18,
        supervised,
        0.36,
        color=GRAY,
        label="pre-trained with labels (supervised)",
    )
    b2 = ax.bar(
        x + 0.18,
        mae,
        0.36,
        color=ORANGE,
        label="pre-trained without labels (masked autoencoder)",
    )
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                h + 0.4,
                f"{h}",
                ha="center",
                fontsize=9,
            )
    ax.set(xticks=x, xticklabels=tasks, ylim=(40, 58), ylabel="score")
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.set_title(
        "Pre-training transfers to other tasks (he2022masked)", loc="left", fontsize=10
    )
    save(fig, "transfer-gains")


def peft_mechanics() -> None:
    """How an adapter and LoRA are built, with the sizes of one weight matrix
    of 1,024 x 1,024 and rank (or bottleneck) 8."""
    fig, (ad, lo) = plt.subplots(1, 2, figsize=(12, 4.8))
    # Adapter: down-project, non-linearity, up-project, plus a shortcut.
    boxes = [
        (0.1, "input\nvector\n(1,024)", LIGHT, 0.5),
        (0.32, "down\n1,024 → 8", ORANGE, 0.5),
        (0.52, "non-\nlinearity", ORANGE, 0.3),
        (0.7, "up\n8 → 1,024", ORANGE, 0.5),
    ]
    for x, label, color, h in boxes:
        ad.add_patch(
            FancyBboxPatch(
                (x, 0.5 - h / 2),
                0.14,
                h,
                boxstyle="round,pad=0.01",
                color=color,
                ec="black",
                lw=0.8,
            )
        )
        ad.text(x + 0.07, 0.5, label, ha="center", va="center", fontsize=8.5)
    for x0, x1 in [(0.24, 0.32), (0.46, 0.52), (0.66, 0.7), (0.84, 0.9)]:
        ad.annotate("", (x1, 0.5), xytext=(x0, 0.5), arrowprops={"arrowstyle": "->"})
    ad.text(0.92, 0.5, "+", fontsize=16, va="center")
    ad.annotate(
        "",
        (0.93, 0.56),
        xytext=(0.17, 0.78),
        arrowprops={
            "arrowstyle": "->",
            "connectionstyle": "arc3,rad=-0.25",
            "color": GRAY,
        },
    )
    ad.text(
        0.5,
        0.88,
        "shortcut: the input is added back",
        ha="center",
        fontsize=9,
        color=GRAY,
    )
    ad.text(
        0.5,
        0.1,
        "trained: 2 \u00d7 1,024 \u00d7 8 + 1,024 + 8 = 17,416 numbers per adapter",
        ha="center",
        fontsize=9,
    )
    ad.set(xlim=(0, 1), ylim=(0, 1))
    ad.axis("off")
    ad.set_title(
        "An adapter: a small bottleneck inside each layer", loc="left", fontsize=10
    )
    # LoRA: frozen W0 plus B (1024 x 8) times A (8 x 1024).
    lo.add_patch(plt.Rectangle((0.05, 0.2), 0.4, 0.6, color=LIGHT, ec="black"))
    lo.text(
        0.25,
        0.5,
        "W₀\n1,024 \u00d7 1,024\nfrozen\n1,048,576 numbers",
        ha="center",
        va="center",
        fontsize=9,
    )
    lo.text(0.5, 0.5, "+", fontsize=18, ha="center", va="center")
    lo.add_patch(plt.Rectangle((0.58, 0.2), 0.04, 0.6, color=ORANGE, ec="black"))
    lo.text(0.6, 0.15, "B\n1,024 \u00d7 8", ha="center", va="top", fontsize=8.5)
    lo.text(0.66, 0.5, "\u00d7", fontsize=14, ha="center", va="center")
    lo.add_patch(plt.Rectangle((0.7, 0.47), 0.26, 0.06, color=ORANGE, ec="black"))
    lo.text(0.83, 0.42, "A\n8 \u00d7 1,024", ha="center", va="top", fontsize=8.5)
    lo.text(
        0.5,
        0.92,
        "the change B \u00d7 A: trained, 16,384 numbers (1.6%)",
        ha="center",
        fontsize=9,
    )
    lo.set(xlim=(0, 1), ylim=(0, 1))
    lo.axis("off")
    lo.set_title(
        "LoRA: a low-rank change added to a frozen matrix", loc="left", fontsize=10
    )
    save(fig, "peft-mechanics")


def joint_cost() -> None:
    """Training cost over time, counted in chunks of data trained on: joint
    training retrains on everything at each new chunk; training in sequence
    trains only on the new chunk."""
    chunks = np.arange(1, 11)
    joint_total = np.cumsum(chunks)
    seq_total = chunks
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(
        chunks,
        joint_total,
        color=BLUE,
        marker="o",
        lw=1.8,
        label="joint training: retrain on all chunks so far",
    )
    ax.plot(
        chunks,
        seq_total,
        color=ORANGE,
        marker="o",
        lw=1.8,
        label="in sequence: train on the new chunk only",
    )
    ax.annotate(
        f"{joint_total[-1]}",
        (10, joint_total[-1]),
        xytext=(6, -4),
        textcoords="offset points",
    )
    ax.annotate(
        f"{seq_total[-1]}",
        (10, seq_total[-1]),
        xytext=(6, -4),
        textcoords="offset points",
    )
    ax.set(
        xticks=chunks,
        xlabel="number of chunks received",
        ylabel="chunks trained on, in total",
    )
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.set_title("The cost of always retraining on everything", loc="left", fontsize=10)
    save(fig, "joint-cost")


def tsfm_vs_baselines() -> None:
    """Published numbers: time-series foundation models used zero-shot for anomaly
    detection, against one-line baselines, mean VUS-PR over 350 series. From the
    anon2026when note (Table 8, p. 24)."""
    fig, ax = plt.subplots(figsize=(9, 4))
    labels = [
        "MOMENT-base\n(reconstruction)",
        "variance of a\nmoving window",
        "forecasting models,\n18 configurations",
        "squared difference\nfrom a local mean",
    ]
    x = np.array([0, 0.9, 2.3, 3.2])
    ax.bar(x[0], 0.412, 0.7, color=BLUE)
    ax.bar(x[1], 0.414, 0.7, color=GRAY)
    ax.bar(x[2], 0.310, 0.7, color=BLUE, alpha=0.35)
    ax.bar(x[2], 0.295, 0.7, color=BLUE)
    ax.bar(x[3], 0.284, 0.7, color=GRAY)
    for xi, v in [
        (x[0], "0.412"),
        (x[1], "0.414"),
        (x[2], "0.295 to 0.310"),
        (x[3], "0.284"),
    ]:
        h = {"0.412": 0.412, "0.414": 0.414, "0.284": 0.284}.get(v, 0.310)
        ax.text(xi, h + 0.01, v, ha="center", fontsize=9)
    ax.set(
        xticks=x,
        xticklabels=labels,
        ylim=(0, 0.5),
        ylabel="mean VUS-PR (higher is better)",
    )
    ax.text(
        0.45,
        0.47,
        "foundation model vs its one-liner",
        ha="center",
        fontsize=9,
        color=GRAY,
    )
    ax.text(
        2.75,
        0.47,
        "foundation models vs their one-liner",
        ha="center",
        fontsize=9,
        color=GRAY,
    )
    ax.set_title(
        "Zero-shot anomaly detection: no clear win (anon2026when)",
        loc="left",
        fontsize=10,
    )
    save(fig, "tsfm-vs-baselines")


def _valley_loss(x1, x2):
    """The toy loss of the training doc: a narrow valley, 0.1 x1² + 2 x2²."""
    return 0.1 * x1**2 + 2 * x2**2


def _valley_grad(p):
    return np.array([0.2 * p[0], 4 * p[1]])


def learning_rate() -> None:
    """The learning rate on two toy problems: gradient descent on a narrow valley
    with three constant learning rates; three schedules; and minibatch SGD on a
    small linear regression with a constant learning rate against a warmup then
    cosine decay from the same peak."""
    fig, (ax_lr, ax_sched, ax_noise) = plt.subplots(1, 3, figsize=(14, 4))

    steps = 60
    for lr, color, label in [
        (0.05, GRAY, "0.05: too low"),
        (0.45, BLUE, "0.45: good"),
        (0.52, ORANGE, "0.52: too high"),
    ]:
        p = np.array([-5.0, -2.0])
        losses = [_valley_loss(*p)]
        for _ in range(steps):
            p = p - lr * _valley_grad(p)
            losses.append(_valley_loss(*p))
        ax_lr.plot(losses, color=color, lw=1.8, label=f"learning rate {label}")
    ax_lr.set(
        yscale="log",
        ylim=(1e-3, 1e3),
        xlabel="step",
        ylabel="loss (log scale)",
    )
    ax_lr.legend(frameon=False, fontsize=8.5, loc="lower left")
    ax_lr.set_title("Gradient descent on 0.1 x₁² + 2 x₂²", loc="left", fontsize=10)

    total, peak, warm = 1000, 0.05, 50
    t = np.arange(total)
    constant = np.full(total, peak)
    step_decay = peak * np.where(t < 500, 1.0, np.where(t < 750, 0.1, 0.01))
    cosine = np.where(
        t < warm,
        peak * (t + 1) / warm,
        peak * 0.5 * (1 + np.cos(np.pi * (t - warm) / (total - warm))),
    )
    ax_sched.plot(t, constant, color=GRAY, lw=1.8, label="constant")
    ax_sched.plot(t, step_decay, color=GREEN, lw=1.8, label="step decay (\u00d7 0.1)")
    ax_sched.plot(t, cosine, color=BLUE, lw=1.8, label="warmup, then cosine")
    ax_sched.annotate(
        "warmup:\n50 steps",
        (warm, peak),
        xytext=(90, 0.036),
        fontsize=8.5,
        color=BLUE,
        arrowprops={"arrowstyle": "->", "color": BLUE, "lw": 0.8},
    )
    ax_sched.set(xlabel="step", ylabel="learning rate", ylim=(0, 0.06))
    ax_sched.legend(frameon=False, fontsize=8.5, loc="lower left")
    ax_sched.set_title("Three schedules, same peak", loc="left", fontsize=10)

    rng = np.random.default_rng(21)
    n, d, batch = 1000, 10, 10
    x = rng.normal(size=(n, d))
    y = x @ rng.normal(size=d) + rng.normal(0, 0.5, n)
    best = np.linalg.lstsq(x, y, rcond=None)[0]
    floor = np.mean((x @ best - y) ** 2)
    order_rng = np.random.default_rng(22)
    orders = [order_rng.permutation(n) for _ in range(total * batch // n)]
    batches = np.concatenate(orders).reshape(total, batch)
    for rates, color, label in [
        (constant, GRAY, "constant"),
        (cosine, BLUE, "warmup, then cosine"),
    ]:
        w = np.zeros(d)
        excess = []
        for k in range(total):
            xb, yb = x[batches[k]], y[batches[k]]
            w = w - rates[k] * 2 * xb.T @ (xb @ w - yb) / batch
            excess.append(np.mean((x @ w - y) ** 2) - floor)
        ax_noise.plot(t, excess, color=color, lw=1.2, label=label)
        ax_noise.annotate(
            f"{excess[-1]:.5f}",
            (total, excess[-1]),
            xytext=(4, -3),
            textcoords="offset points",
            fontsize=8.5,
            color=color,
        )
    ax_noise.set(
        yscale="log",
        xlabel="step (batches of 10)",
        ylabel="training loss above its minimum (log)",
    )
    ax_noise.legend(frameon=False, fontsize=8.5, loc="upper right")
    ax_noise.set_title("Minibatch SGD on a linear regression", loc="left", fontsize=10)
    save(fig, "learning-rate")


def optimizers() -> None:
    """Paths of SGD, SGD with momentum and Adam on the narrow valley, from the same
    start, with each optimizer's update rule computed by hand."""
    start, steps = np.array([-5.0, -2.0]), 40
    paths = {}

    p, path = start.copy(), [start.copy()]
    for _ in range(steps):
        p = p - 0.4 * _valley_grad(p)
        path.append(p.copy())
    paths["SGD, learning rate 0.4"] = (np.array(path), GRAY)

    p, v, path = start.copy(), np.zeros(2), [start.copy()]
    for _ in range(steps):
        v = 0.5 * v + _valley_grad(p)
        p = p - 0.4 * v
        path.append(p.copy())
    paths["momentum 0.5, learning rate 0.4"] = (np.array(path), BLUE)

    p, m, s, path = start.copy(), np.zeros(2), np.zeros(2), [start.copy()]
    for k in range(1, steps + 1):
        g = _valley_grad(p)
        m = 0.9 * m + 0.1 * g
        s = 0.999 * s + 0.001 * g**2
        p = p - 0.2 * (m / (1 - 0.9**k)) / (np.sqrt(s / (1 - 0.999**k)) + 1e-8)
        path.append(p.copy())
    paths["Adam, learning rate 0.2"] = (np.array(path), ORANGE)

    fig, (ax_path, ax_dist) = plt.subplots(
        1, 2, figsize=(13, 4.2), gridspec_kw={"width_ratios": [1.5, 1]}
    )
    g1, g2 = np.meshgrid(np.linspace(-5.5, 1.5, 200), np.linspace(-2.5, 2.5, 200))
    ax_path.contour(
        g1, g2, _valley_loss(g1, g2), levels=[0.1, 0.5, 1, 2, 4, 8], colors=LIGHT
    )
    for label, (path, color) in paths.items():
        ax_path.plot(path[:, 0], path[:, 1], color=color, lw=1.4, marker="o", ms=2.5)
        dist = np.linalg.norm(path, axis=1)
        ax_dist.plot(dist, color=color, lw=1.8, label=label)
    ax_path.plot(0, 0, marker="*", ms=12, color="black")
    ax_path.annotate("minimum", (0, 0), xytext=(6, 6), textcoords="offset points")
    ax_path.annotate("start", tuple(start), xytext=(6, -12), textcoords="offset points")
    ax_path.set(xlabel="x₁ (flat direction)", ylabel="x₂ (steep direction)")
    ax_path.set_aspect("equal")
    ax_path.set_title("40 steps on 0.1 x₁² + 2 x₂²", loc="left", fontsize=10)
    ax_dist.set(yscale="log", xlabel="step", ylabel="distance to the minimum (log)")
    ax_dist.legend(frameon=False, fontsize=8.5, loc="lower left")
    ax_dist.set_title("How fast each one gets there", loc="left", fontsize=10)
    save(fig, "optimizers")


def early_stopping() -> None:
    """A small network (one hidden layer of 64 units, trained with Adam) fitted to
    15 noisy points of a sine wave: the training and validation losses along
    training, the best epoch, where a patience rule stops, and the two fits."""
    rng = np.random.default_rng(4)
    n, n_val, hidden, epochs, lr = 15, 300, 64, 1000, 0.01
    patience, min_delta = 100, 0.001

    def truth(x):
        return np.sin(2 * np.pi * x)

    x_train, x_val = rng.uniform(0, 1, n), rng.uniform(0, 1, n_val)
    y_train = truth(x_train) + rng.normal(0, 0.3, n)
    y_val = truth(x_val) + rng.normal(0, 0.3, n_val)
    params = {
        "w1": rng.normal(0, 3, hidden),
        "b1": rng.normal(0, 1, hidden),
        "w2": rng.normal(0, 1 / np.sqrt(hidden), hidden),
        "b2": np.zeros(1),
    }
    mom = {k: np.zeros_like(v) for k, v in params.items()}
    sq = {k: np.zeros_like(v) for k, v in params.items()}

    def predict(x, p):
        z = np.tanh(np.outer(x, p["w1"]) + p["b1"])
        return z, z @ p["w2"] + p["b2"]

    train_loss, val_loss, snapshots = [], [], {}
    for epoch in range(1, epochs + 1):
        z, out = predict(x_train, params)
        r = 2 * (out - y_train) / n
        dz = np.outer(r, params["w2"]) * (1 - z**2)
        grads = {"w2": z.T @ r, "b2": np.array([r.sum()])}
        grads["w1"], grads["b1"] = x_train @ dz, dz.sum(0)
        for k in params:
            mom[k] = 0.9 * mom[k] + 0.1 * grads[k]
            sq[k] = 0.999 * sq[k] + 0.001 * grads[k] ** 2
            m_hat, s_hat = mom[k] / (1 - 0.9**epoch), sq[k] / (1 - 0.999**epoch)
            params[k] = params[k] - lr * m_hat / (np.sqrt(s_hat) + 1e-8)
        train_loss.append(np.mean((predict(x_train, params)[1] - y_train) ** 2))
        val_loss.append(np.mean((predict(x_val, params)[1] - y_val) ** 2))
        snapshots[epoch] = {k: v.copy() for k, v in params.items()}

    # The patience rule of D2L Section 4.5: stop once the validation loss has not
    # beaten its best by more than min_delta for `patience` epochs, then keep the
    # epoch with the lowest validation loss so far.
    record, last_gain, stop_epoch = np.inf, 0, epochs
    for epoch, loss in enumerate(val_loss, start=1):
        if loss < record - min_delta:
            record, last_gain = loss, epoch
        elif epoch - last_gain >= patience:
            stop_epoch = epoch
            break
    best_epoch = int(np.argmin(val_loss[:stop_epoch])) + 1

    fig, (ax_curve, ax_fit) = plt.subplots(
        1, 2, figsize=(13, 4.2), gridspec_kw={"width_ratios": [1.4, 1]}
    )
    epochs_axis = np.arange(1, epochs + 1)
    ax_curve.plot(epochs_axis, train_loss, color=BLUE, lw=1.8, label="training loss")
    ax_curve.plot(epochs_axis, val_loss, color=ORANGE, lw=1.8, label="validation loss")
    ax_curve.axvspan(last_gain, stop_epoch, color=LIGHT, alpha=0.6, lw=0)
    ax_curve.axvline(best_epoch, color=GREEN, lw=1.2, ls="--")
    ax_curve.axvline(stop_epoch, color=GRAY, lw=1.2, ls="--")
    ax_curve.annotate(
        f"best epoch {best_epoch}\n(validation {val_loss[best_epoch - 1]:.3f})",
        (best_epoch, 0.5),
        xytext=(-6, 0),
        textcoords="offset points",
        ha="right",
        fontsize=8.5,
        color=GREEN,
    )
    ax_curve.annotate(
        f"stop at {stop_epoch}:\n{patience} epochs without\nimproving by {min_delta}",
        (stop_epoch, 0.5),
        xytext=(6, 0),
        textcoords="offset points",
        fontsize=8.5,
        color=GRAY,
    )
    ax_curve.annotate(
        f"epoch {epochs}: validation {val_loss[-1]:.3f}",
        (epochs, val_loss[-1]),
        xytext=(-4, 8),
        textcoords="offset points",
        ha="right",
        fontsize=8.5,
        color=ORANGE,
    )
    ax_curve.set(xlabel="epoch", ylabel="mean squared error", ylim=(0, 0.6))
    ax_curve.legend(frameon=False, fontsize=8.5, loc="upper right")
    ax_curve.set_title("Training against validation loss", loc="left", fontsize=10)

    grid = np.linspace(0, 1, 300)
    ax_fit.plot(grid, truth(grid), color=LIGHT, lw=3, label="true curve")
    ax_fit.scatter(x_train, y_train, color="black", s=14, zorder=3, label="training")
    for epoch, color, label in [
        (best_epoch, GREEN, f"best checkpoint (epoch {best_epoch})"),
        (epochs, ORANGE, f"last epoch ({epochs})"),
    ]:
        fit = predict(grid, snapshots[epoch])[1]
        ax_fit.plot(grid, fit, color=color, lw=1.6, label=label)
    ax_fit.set(xlabel="input", ylabel="output", ylim=(-2, 2))
    ax_fit.legend(frameon=False, fontsize=8, loc="lower left")
    ax_fit.set_title("The two fits", loc="left", fontsize=10)
    save(fig, "early-stopping")


def weight_decay() -> None:
    """Weight decay with AdamW, computed with the update rule of the PyTorch AdamW
    documentation (learning rate 0.001, weight decay 0.1). Left: a weight whose
    gradient is always zero shrinks, while one left out of the optimizer does not.
    Right: an L2 penalty inside Adam decays a weight with small gradients far faster
    than one with large gradients; AdamW decays both at the same rate."""
    lr, decay, steps = 1e-3, 0.1, 10_000
    t = np.arange(steps + 1)

    def adam(grad_scale, coupled, rng):
        w, m, s, out = 1.0, 0.0, 0.0, [1.0]
        for k in range(1, steps + 1):
            g = grad_scale * rng.normal()
            if coupled:
                g = g + decay * w
            else:
                w = w * (1 - lr * decay)
            m = 0.9 * m + 0.1 * g
            s = 0.999 * s + 0.001 * g**2
            w = w - lr * (m / (1 - 0.9**k)) / (np.sqrt(s / (1 - 0.999**k)) + 1e-8)
            out.append(w)
        return np.array(out)

    fig, (ax_frozen, ax_l2) = plt.subplots(1, 2, figsize=(13, 4.2))
    ax_frozen.plot(
        t,
        np.ones_like(t, dtype=float),
        color=GREEN,
        lw=1.8,
        label="left out of the optimizer (or gradient None)",
    )
    ax_frozen.plot(
        t,
        (1 - lr * decay) ** t,
        color=ORANGE,
        lw=1.8,
        label="in the optimizer, gradient always 0",
    )
    ax_frozen.annotate(
        f"{(1 - lr * decay) ** steps:.2f}",
        (steps, (1 - lr * decay) ** steps),
        xytext=(4, -3),
        textcoords="offset points",
        fontsize=8.5,
        color=ORANGE,
    )
    ax_frozen.set(xlabel="step", ylabel="weight value", ylim=(0, 1.1))
    ax_frozen.legend(frameon=False, fontsize=8.5, loc="lower left")
    ax_frozen.set_title(
        "A weight meant to stay frozen, under AdamW", loc="left", fontsize=10
    )

    for seed, scale, coupled, color, ls, label in [
        (31, 0.01, True, ORANGE, "-", "Adam + L2, small gradients (0.01)"),
        (32, 10.0, True, BLUE, "-", "Adam + L2, large gradients (10)"),
        (33, 0.01, False, ORANGE, "--", "AdamW, small gradients (0.01)"),
        (34, 10.0, False, BLUE, "--", "AdamW, large gradients (10)"),
    ]:
        path = adam(scale, coupled, np.random.default_rng(seed))
        ax_l2.plot(t, path, color=color, ls=ls, lw=1.6, label=label)
    ax_l2.plot(
        t,
        (1 - lr * decay) ** t,
        color=GRAY,
        ls=":",
        lw=1.6,
        label="decay alone: 0.9999 per step",
    )
    ax_l2.set(xlabel="step", ylabel="weight value", ylim=(-0.2, 1.4))
    ax_l2.legend(frameon=False, fontsize=8, loc="upper right", ncol=2)
    ax_l2.set_title("L2 in the loss against decoupled decay", loc="left", fontsize=10)
    save(fig, "weight-decay")


if __name__ == "__main__":
    pretext_tasks()
    pretraining_gains()
    peft_options()
    partial_finetuning()
    joint_gap()
    pairs_from_series()
    contrastive()
    transfer_gains()
    peft_mechanics()
    joint_cost()
    tsfm_vs_baselines()
    learning_rate()
    optimizers()
    early_stopping()
    weight_decay()
