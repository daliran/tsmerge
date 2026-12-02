"""Draw the figures of the models docs, in the folder above, into this one.

usage (from the repository root; matplotlib is in the project's dev dependencies):
    uv run python docs/research/knowledge/models/assets/make_figures.py

Every figure is synthetic and illustrative: made from simple formulas, with a fixed
random seed, so the same command always draws the same picture. The PNGs are committed
next to this file; rerun it after changing a figure, and commit both.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

OUT = Path(__file__).resolve().parent
RNG = np.random.default_rng(7)
BLUE, ORANGE, RED, GRAY = "#1f77b4", "#ff7f0e", "#d62728", "#7f7f7f"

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


def attention_on_series() -> None:
    """Self-attention on a daily rhythm: one step (the query) compares itself with
    every step (the keys) and weighs them by similarity. With tokens that encode
    the time of day, it attends to the same hour on the other days.

    The projections are set by hand, not learned: the picture shows what attention
    computes, not what a trained model would learn.
    """
    hours = np.arange(96)  # four days, hourly
    phase = 2 * np.pi * hours / 24
    series = np.sin(phase) + 0.15 * RNG.standard_normal(hours.size)
    tokens = np.stack([np.sin(phase), np.cos(phase)], axis=1)  # one vector per step
    query = 80
    sharpness = 4.0  # plays the role of the learned projections and the 1/sqrt(d)
    scores = sharpness * tokens @ tokens[query]
    weights = np.exp(scores - scores.max())
    weights /= weights.sum()

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(10, 5), sharex=True)
    top.plot(hours, series, color=BLUE, lw=1.2)
    top.scatter([query], [series[query]], color=RED, s=60, zorder=3)
    top.annotate(
        "query: step 80",
        (query, series[query]),
        xytext=(query - 22, series[query] + 0.9),
        arrowprops={"arrowstyle": "->", "color": RED},
        color=RED,
    )
    top.set(ylabel="value", yticks=[])
    top.set_title("An hourly series with a daily rhythm", loc="left", fontsize=10)

    bottom.bar(hours, weights, color=ORANGE, width=0.9)
    bottom.axvline(query, color=RED, lw=1, ls="--")
    bottom.set(xlabel="time step (hours)", ylabel="attention weight")
    bottom.set_title(
        "How much step 80 attends to each step: most to the same hour on other days",
        loc="left",
        fontsize=10,
    )
    for day in range(4):
        top.axvline(day * 24, color=GRAY, lw=0.5, alpha=0.5)
        bottom.axvline(day * 24, color=GRAY, lw=0.5, alpha=0.5)
    save(fig, "attention-on-series")


def small_image(rng: np.random.Generator | None = None) -> np.ndarray:
    """A 64x64 synthetic picture: sky, sun, a house and grass; RGB in [0, 1].

    The grain comes from `rng`, or from the module's RNG when none is given.
    """
    size = 64
    y, x = np.mgrid[0:size, 0:size] / size
    img = np.zeros((size, size, 3))
    img[:] = np.stack([0.45 + 0.3 * y, 0.65 + 0.2 * y, 0.95 - 0.1 * y], axis=-1)
    img[y > 0.68] = (0.30, 0.62, 0.25)
    img[(x - 0.8) ** 2 + (y - 0.18) ** 2 < 0.008] = (1.0, 0.85, 0.2)
    img[(x > 0.25) & (x < 0.5) & (y > 0.48) & (y < 0.75)] = (0.62, 0.42, 0.28)
    img[(y > 0.3) & (y < 0.48) & (np.abs(x - 0.375) < (y - 0.3) * 0.9)] = (
        0.75,
        0.15,
        0.12,
    )
    img[(x > 0.34) & (x < 0.41) & (y > 0.6) & (y < 0.75)] = (0.3, 0.18, 0.1)
    rng = RNG if rng is None else rng
    return np.clip(img + rng.normal(0, 0.02, img.shape), 0, 1)


def mae_masking() -> None:
    """Masking as a masked autoencoder does it: split the input into patches, hide
    75% of them at random, and keep the hidden ones as the target to reconstruct.
    Shown on an image and on a time series."""
    img = small_image()
    patch, grid = 8, 8  # 8x8 patches of 8x8 pixels
    n = grid * grid
    hidden = np.zeros(n, dtype=bool)
    hidden[RNG.choice(n, size=int(0.75 * n), replace=False)] = True
    masked, target = img.copy(), np.ones_like(img)
    for k in np.flatnonzero(hidden):
        r, c = divmod(k, grid)
        block = np.s_[r * patch : (r + 1) * patch, c * patch : (c + 1) * patch]
        masked[block] = 0.75
        target[block] = img[block]

    t = np.arange(96)
    series = (
        np.sin(2 * np.pi * t / 24)
        + 0.4 * np.sin(2 * np.pi * t / 8)
        + 0.1 * RNG.standard_normal(t.size)
    )
    seg = 12
    hidden_seg = np.zeros(t.size // seg, dtype=bool)
    hidden_seg[RNG.choice(hidden_seg.size, size=6, replace=False)] = True

    fig = plt.figure(figsize=(12, 6.2), layout="constrained")
    top, bottom = fig.subfigures(2, 1, height_ratios=[1.15, 1])
    axes = top.subplots(1, 3)
    for ax, im, title in zip(
        axes,
        [img, masked, target],
        [
            "The image, in 64 patches",
            "The input: 75% of the patches hidden",
            "The target: the hidden patches",
        ],
        strict=True,
    ):
        ax.imshow(im, interpolation="nearest")
        for k in range(1, grid):
            ax.axhline(k * patch - 0.5, color="white", lw=0.6)
            ax.axvline(k * patch - 0.5, color="white", lw=0.6)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(title, loc="left", fontsize=10)
        for spine in ax.spines.values():
            spine.set_visible(False)

    ax = bottom.subplots(1, 1)
    for i, h in enumerate(hidden_seg):
        span = slice(i * seg, (i + 1) * seg + 1)
        if h:
            ax.axvspan(i * seg, (i + 1) * seg, color=GRAY, alpha=0.2)
            ax.plot(t[span], series[span], color=ORANGE, lw=1.4, ls="--")
        else:
            ax.plot(t[span], series[span], color=BLUE, lw=1.6)
        ax.axvline(i * seg, color=GRAY, lw=0.5)
    ax.plot([], [], color=BLUE, lw=1.6, label="visible patches: the input")
    ax.plot([], [], color=ORANGE, lw=1.4, ls="--", label="hidden patches: the target")
    ax.legend(loc="upper right", frameon=False, fontsize=9, ncol=2)
    ax.set(xlabel="time step", yticks=[], ylim=(-2.2, 2.4))
    ax.set_title(
        "The same on a time series: 8 patches of 12 steps, 6 hidden",
        loc="left",
        fontsize=10,
    )
    fig.savefig(OUT / "mae-masking.png", facecolor="white")
    plt.close(fig)
    print("wrote mae-masking.png")


def attention_matrix() -> None:
    """The whole attention matrix of the daily-rhythm example: one row per query,
    one column per key. Left: every step sees every step (an encoder). Right: each
    step sees only itself and the steps before (a causal mask, as in a decoder).
    Hand-set projections, as in attention_on_series."""
    hours = np.arange(96)
    phase = 2 * np.pi * hours / 24
    tokens = np.stack([np.sin(phase), np.cos(phase)], axis=1)
    scores = 4.0 * tokens @ tokens.T
    causal = np.where(np.tril(np.ones_like(scores)) > 0, scores, -np.inf)
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
    for ax, s, title in [
        (axes[0], scores, "Every step sees every step"),
        (axes[1], causal, "Causal mask: only itself and the steps before"),
    ]:
        w = np.exp(s - s.max(axis=1, keepdims=True))
        w /= w.sum(axis=1, keepdims=True)
        # One color scale for both: the first causal rows, with few steps to share
        # the weight, would otherwise wash out the rest.
        ax.imshow(w, cmap="Oranges", interpolation="nearest", vmin=0, vmax=0.08)
        ax.set(xlabel="key: the step looked at", ylabel="query: the step looking")
        ax.set_xticks(range(0, 96, 24))
        ax.set_yticks(range(0, 96, 24))
        ax.set_title(title, loc="left", fontsize=10)
    save(fig, "attention-matrix")


def reconstruction_score() -> None:
    """From reconstruction to anomaly score, on a series with one anomaly. The
    reconstruction is drawn by hand as the plain daily rhythm: what a model that
    learned only normal behavior would rebuild. The squared error per step is
    averaged over a sliding window, and each window's mean goes to its center."""
    rng = np.random.default_rng(11)  # its own seed: the other figures don't change
    t = np.arange(144)
    rhythm = np.sin(2 * np.pi * t / 24)
    series = rhythm + 0.12 * rng.standard_normal(t.size)
    series[86:92] += 1.6  # the anomaly: a short bump the rhythm doesn't explain
    error = (series - rhythm) ** 2
    w = 12
    score = np.full(t.size, np.nan)
    for i in range(t.size - w + 1):
        score[i + w // 2] = error[i : i + w].mean()

    fig, axes = plt.subplots(3, 1, figsize=(10, 6.6), sharex=True)
    axes[0].plot(t, series, color=BLUE, lw=1.2, label="the data")
    axes[0].plot(t, rhythm, color=ORANGE, lw=1.4, ls="--", label="the reconstruction")
    axes[0].axvspan(86, 92, color=RED, alpha=0.15)
    axes[0].legend(
        frameon=False, fontsize=9, loc="lower right", bbox_to_anchor=(1, 1), ncol=2
    )
    axes[0].set(yticks=[])
    axes[0].set_title(
        "1. The model rebuilds the data; it rebuilds normal behavior well",
        loc="left",
        fontsize=10,
    )
    axes[1].bar(t, error, color=GRAY, width=0.9)
    axes[1].set(ylabel="squared error")
    axes[1].set_title(
        "2. The error at each step: (data - reconstruction)\u00b2",
        loc="left",
        fontsize=10,
    )
    axes[2].plot(t, score, color=RED, lw=1.6)
    axes[2].set(xlabel="time step", ylabel="score")
    axes[2].set_title(
        f"3. The anomaly score: the mean error over a window of {w} steps,"
        " given to the window's center",
        loc="left",
        fontsize=10,
    )
    save(fig, "reconstruction-score")


def box_blur(img: np.ndarray, times: int) -> np.ndarray:
    """Average each pixel with its 8 neighbors, `times` times."""
    for _ in range(times):
        padded = np.pad(img, ((1, 1), (1, 1), (0, 0)), mode="edge")
        img = (
            np.asarray(
                sum(
                    padded[
                        1 + dy : 1 + dy + img.shape[0], 1 + dx : 1 + dx + img.shape[1]
                    ]
                    for dy in (-1, 0, 1)
                    for dx in (-1, 0, 1)
                )
            )
            / 9
        )
    return img


def mae_reconstruction_images() -> None:
    """The reconstruction error on images, for a normal picture and one with a
    defect (a dark stain on the grass). The reconstruction is drawn by hand: the
    hidden patches are filled with a blurred copy of the normal picture, standing
    in for what a model that learned only normal pictures would rebuild."""
    rng = np.random.default_rng(21)  # its own seed: the other figures don't change
    normal = small_image(rng)
    defect = normal.copy()
    yy, xx = np.mgrid[0:64, 0:64]
    stain = (yy - 54) ** 2 / 20 + (xx - 46) ** 2 / 30 < 1
    defect[stain] = (0.15, 0.12, 0.1)

    patch, grid = 8, 8
    hidden = np.zeros((grid, grid), dtype=bool)
    hidden.flat[rng.choice(grid * grid, size=48, replace=False)] = True
    hidden[6, 5] = True  # the patch holding the stain is one of the hidden ones
    pixel_hidden = np.kron(hidden, np.ones((patch, patch))).astype(bool)
    rebuild = box_blur(normal, 2)  # what the model rebuilds: normal, a bit blurry

    rows = [("A normal picture", normal), ("A picture with a defect", defect)]
    fig = plt.figure(figsize=(13, 6.6), layout="constrained")
    for subfig, (title, img) in zip(fig.subfigures(2, 1), rows, strict=True):
        masked = img.copy()
        masked[pixel_hidden] = 0.75
        recon = np.where(pixel_hidden[..., None], rebuild, img)
        err = ((img - recon) ** 2).mean(axis=-1)
        err[~pixel_hidden] = np.nan  # visible patches are not scored
        # Mean error of each patch; visible patches have none (not scored).
        sq = np.nan_to_num(err).reshape(grid, patch, grid, patch).sum(axis=(1, 3))
        per_patch = np.where(hidden, sq / patch**2, np.nan)
        mse = np.nanmean(err)
        subfig.suptitle(
            f"{title}: error on the hidden patches = {mse:.4f}",
            x=0.01,
            ha="left",
            fontsize=10,
            fontweight="bold",
        )
        axes = subfig.subplots(1, 4)
        panels = [
            (img, "the picture", None),
            (masked, "the input: 75% hidden", None),
            (recon, "the rebuild of the hidden patches", None),
            (err, "squared error per pixel (hidden only)", "Reds"),
        ]
        for ax, (im, label, cmap) in zip(axes, panels, strict=True):
            if cmap:
                ax.imshow(im, cmap=cmap, vmin=0, vmax=0.25, interpolation="nearest")
            else:
                ax.imshow(im, interpolation="nearest")
            ax.set_title(label, loc="left", fontsize=9)
            ax.set_xticks([])
            ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_visible(False)
        worst = np.unravel_index(np.nanargmax(per_patch), per_patch.shape)
        axes[3].add_patch(
            Rectangle(
                (worst[1] * patch - 0.5, worst[0] * patch - 0.5),
                patch,
                patch,
                fill=False,
                ec="black",
                lw=1.5,
            )
        )
    fig.savefig(OUT / "mae-reconstruction-images.png", facecolor="white")
    plt.close(fig)
    print("wrote mae-reconstruction-images.png")


if __name__ == "__main__":
    attention_on_series()
    mae_masking()
    attention_matrix()
    reconstruction_score()
    mae_reconstruction_images()
