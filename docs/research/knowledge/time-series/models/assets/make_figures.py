"""Draw the figures of the time-series model docs, in the folder above, into this one.

usage (from the repository root; matplotlib runs in a temporary uv environment, so it
is not a project dependency):
    uv run --no-project --with matplotlib==3.10.7 --with numpy python \
        docs/research/knowledge/time-series/models/assets/make_figures.py

Every figure is synthetic and illustrative: made from simple formulas, with a fixed
random seed, so the same command always draws the same picture. One figure plots
numbers printed in a paper (benchmark_bars, from Figure 9 of the TSLib survey). The
PNGs are committed next to this file; rerun it after changing a figure, and commit both.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent
BLUE, ORANGE, GREEN, RED, GRAY = "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#7f7f7f"
PURPLE, BROWN = "#9467bd", "#8c564b"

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


def n_patches(length: int, patch: int, stride: int) -> int:
    """Number of patches with the last value repeated `stride` times at the end."""
    return (length - patch) // stride + 2


def patch_starts(length: int, patch: int, stride: int) -> list[int]:
    """0-based start of every patch, on the series padded with `stride` values."""
    return [k * stride for k in range(n_patches(length, patch, stride))]


def three_channels(steps: int, rng: np.random.Generator) -> np.ndarray:
    t = np.arange(steps)
    return np.stack(
        [
            np.sin(2 * np.pi * t / 24) + 0.15 * rng.standard_normal(steps),
            0.6 * np.cos(2 * np.pi * t / 32)
            + 0.02 * t
            + 0.1 * rng.standard_normal(steps),
            np.where((t // 12) % 2 == 0, 0.8, -0.8) + 0.1 * rng.standard_normal(steps),
        ]
    )


def token_kinds() -> None:
    """The same 3-channel, 64-step series cut into tokens three ways: one step of all
    channels (point-wise), a stretch of 16 steps of one channel every 8 steps
    (patch-wise), and a whole channel (series-wise). One token of each kind is
    highlighted."""
    rng = np.random.default_rng(11)
    steps, patch, stride = 64, 16, 8
    x = three_channels(steps, rng)
    offsets = [3.0, 0.0, -3.0]
    t = np.arange(steps)
    n = n_patches(steps, patch, stride)
    titles = [
        f"Point-wise: {steps} tokens, each one step of all 3 channels (3 values)",
        f"Patch-wise: 3 \u00d7 {n} = {3 * n} tokens, each 16 steps of one channel "
        "(bars: the patches of channel 2)",
        f"Series-wise: 3 tokens, each a whole channel ({steps} values)",
    ]
    fig, axes = plt.subplots(3, 1, figsize=(9, 8.2), sharex=True)
    for ax, title in zip(axes, titles, strict=True):
        for c in range(3):
            ax.plot(t, x[c] + offsets[c], color=GRAY, lw=1)
        ax.set_title(title, loc="left", fontsize=10)
        ax.set_yticks(offsets, ["channel 1", "channel 2", "channel 3"])
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.set_ylim(-4.6, 4.9)
        ax.set_xlim(-2, 88)
    # point-wise: one step across the channels
    ax = axes[0]
    for s in range(steps):
        ax.axvline(s, color=BLUE, lw=0.4, alpha=0.25)
    ax.axvspan(39.6, 40.4, color=BLUE, alpha=0.5)
    for c in range(3):
        ax.plot(40, x[c, 40] + offsets[c], "o", color=BLUE, ms=6)
    ax.text(
        74, offsets[1], "one token:\nstep 41,\nall channels", color=BLUE, va="center"
    )
    # patch-wise: the patches of channel 2 (every channel is cut the same way)
    ax = axes[1]
    padded = np.concatenate([x, np.repeat(x[:, -1:], stride, axis=1)], axis=1)
    for k, start in enumerate(patch_starts(steps, patch, stride)):
        y = offsets[1] - 1.15 - 0.25 * (k % 2)
        ax.plot([start, start + patch - 1], [y, y], color=ORANGE, lw=2)
    for c in range(3):
        ax.plot(
            np.arange(steps - 1, steps + stride),
            padded[c, steps - 1 :] + offsets[c],
            color=GRAY,
            lw=1,
            ls=":",
        )
    start = 24
    ax.plot(
        t[start : start + patch],
        x[1, start : start + patch] + offsets[1],
        color=ORANGE,
        lw=2.5,
    )
    ax.text(
        74,
        offsets[1],
        "one token:\nchannel 2,\nsteps 25\u201340",
        color=ORANGE,
        va="center",
    )
    # series-wise: one whole channel
    ax = axes[2]
    ax.plot(t, x[1] + offsets[1], color=GREEN, lw=2.5)
    ax.text(74, offsets[1], "one token:\nall of\nchannel 2", color=GREEN, va="center")
    axes[-1].set_xlabel("time step")
    save(fig, "token-kinds")


def patching_512() -> None:
    """PatchTST's patching on one channel of 512 steps, patch length 16, stride 8:
    the last value is repeated 8 times, giving 64 patches. Top: the whole series with
    every patch drawn as a bar under it (two rows, since patches overlap). Bottom: a
    zoom on the first 40 steps."""
    rng = np.random.default_rng(12)
    steps, patch, stride = 512, 16, 8
    t = np.arange(steps)
    x = (
        np.sin(2 * np.pi * t / 96)
        + 0.4 * np.sin(2 * np.pi * t / 24)
        + 0.15 * rng.standard_normal(steps)
    )
    starts = patch_starts(steps, patch, stride)
    fig, axes = plt.subplots(
        2, 1, figsize=(9.5, 6.4), gridspec_kw={"height_ratios": [1.2, 1]}
    )
    ax = axes[0]
    ax.plot(t + 1, x, color=BLUE, lw=1)
    ax.plot(
        np.arange(steps, steps + stride) + 1,
        np.repeat(x[-1], stride),
        color=GRAY,
        lw=1.5,
        ls=":",
    )
    for k, s in enumerate(starts):
        y = -2.0 - 0.3 * (k % 2)
        color = RED if k == len(starts) - 1 else ORANGE
        ax.plot([s + 1, s + patch], [y, y], color=color, lw=2.5, solid_capstyle="butt")
    ax.set_title(
        f"512 steps, patch length 16, stride 8: {len(starts)} patches "
        "(the last one, red, reaches into the padding)",
        loc="left",
        fontsize=10,
    )
    ax.set_xlim(-5, 530)
    ax.set_ylim(-2.6, 2.0)
    ax.set_xlabel("time step")
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax = axes[1]
    zoom = 40
    ax.plot(t[:zoom] + 1, x[:zoom], "o-", color=BLUE, lw=1, ms=3)
    for k, s in enumerate(starts[:4]):
        y = -1.8 - 0.35 * k
        ax.plot([s + 1, s + patch], [y, y], color=ORANGE, lw=3, solid_capstyle="butt")
        ax.text(
            s + patch + 0.6,
            y,
            f"patch {k + 1}: steps {s + 1}\u2013{s + patch}",
            va="center",
            fontsize=8.5,
        )
    ax.set_title(
        "Zoom on steps 1\u201340: each patch starts 8 steps after the previous one "
        "and shares 8 steps with it",
        loc="left",
        fontsize=10,
    )
    ax.set_xlim(0, 41)
    ax.set_ylim(-3.2, 2.0)
    ax.set_xlabel("time step")
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    save(fig, "patching-512")


def token_cost() -> None:
    """Number of tokens and of attention pairs (tokens squared) against the look-back
    length, for point-wise tokens, patches of 16 with stride 8, and one token per
    channel (7 or 862 channels)."""
    lengths = np.arange(96, 2049, 8)
    point = lengths
    patch = np.array([n_patches(int(n), 16, 8) for n in lengths])
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, power, label in zip(
        axes, [1, 2], ["tokens", "attention pairs"], strict=True
    ):
        ax.plot(lengths, point**power, color=BLUE, lw=2, label="point-wise: L")
        ax.plot(
            lengths, patch**power, color=ORANGE, lw=2, label="patch-wise: P=16, S=8"
        )
        ax.plot(
            lengths,
            np.full(lengths.size, 862**power),
            color=GREEN,
            lw=2,
            label="series-wise, 862 channels",
        )
        ax.plot(
            lengths,
            np.full(lengths.size, 7**power),
            color=GREEN,
            lw=2,
            ls="--",
            label="series-wise, 7 channels",
        )
        ax.axvline(512, color=GRAY, lw=0.8, ls=":")
        ax.set_yscale("log")
        ax.set_xlabel("look-back length L (steps)")
        ax.set_ylabel(f"number of {label} (log scale)")
    axes[0].set_title("Tokens", loc="left")
    axes[1].set_title("Attention pairs = tokens²", loc="left")
    for value, color in [(512, BLUE), (64, ORANGE)]:
        axes[0].annotate(
            f"{value}", (512, value), xytext=(560, value * 0.45), color=color
        )
    for value, color in [(262_144, BLUE), (4_096, ORANGE)]:
        axes[1].annotate(
            f"{value:,}", (512, value), xytext=(560, value * 0.25), color=color
        )
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4, fontsize=8.5, frameon=False)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / "token-cost.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote token-cost.png")


def model_lineage() -> None:
    """A timeline of representative deep forecasting models, one row per family,
    placed at the year of the paper as cited in the iTransformer and DLinear papers."""
    rows = [
        ("RNN", [("LSTNet", 2018), ("DeepAR", 2020)], PURPLE),
        ("CNN", [("TCN", 2018), ("SCINet", 2022), ("TimesNet", 2023)], BROWN),
        ("MLP / linear", [("N-BEATS", 2019), ("DLinear (preprint)", 2022.6)], GREEN),
        (
            "Transformer,\npoint-wise",
            [("LogTrans", 2019), ("Informer", 2021), ("Pyraformer", 2022)],
            BLUE,
        ),
        (
            "Transformer,\npatch-wise",
            [("Autoformer", 2021), ("PatchTST", 2023), ("Crossformer", 2023.4)],
            ORANGE,
        ),
        ("Transformer,\nseries-wise", [("iTransformer", 2024)], RED),
    ]
    fig, ax = plt.subplots(figsize=(9.5, 4.4))
    for i, (_family, models, color) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.axhline(y, color=color, lw=0.6, alpha=0.4)
        for name, year in models:
            ax.plot(year, y, "o", color=color, ms=9)
            below = name == "Crossformer"
            ax.text(
                year,
                y - 0.22 if below else y + 0.22,
                name,
                ha="center",
                va="top" if below else "bottom",
                fontsize=9,
            )
    ax.set_yticks(range(len(rows)), [r[0] for r in rows][::-1])
    ax.set_xticks(range(2018, 2025))
    ax.set_xlim(2017.4, 2024.6)
    ax.set_ylim(-0.9, len(rows) - 0.2)
    ax.axvspan(2022.4, 2022.8, color=GRAY, alpha=0.12)
    ax.text(
        2022.6,
        -0.8,
        "linear baselines\nchallenge transformers",
        ha="center",
        fontsize=8,
        color=GRAY,
    )
    ax.set_xlabel("year of the paper")
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    save(fig, "model-lineage")


def moving_average(x: np.ndarray, kernel: int) -> np.ndarray:
    """Centered moving average with the ends padded by repeating the edge values, as
    a series decomposition block does."""
    half = (kernel - 1) // 2
    padded = np.concatenate([np.repeat(x[:1], half), x, np.repeat(x[-1:], half)])
    return np.convolve(padded, np.ones(kernel) / kernel, mode="valid")


def dlinear_toy() -> None:
    """A real DLinear-style forecaster on a synthetic hourly series (trend + daily
    rhythm + noise): each input window is split by a 25-step moving average into
    trend and remainder, one linear map per part sends it to the horizon, and the two
    are summed. Fitted by least squares on the first 70% of the windows, then used on
    a window from the end of the series, next to repeating the last value."""
    rng = np.random.default_rng(13)
    steps, look_back, horizon, kernel = 2400, 96, 48, 25
    t = np.arange(steps)
    x = 0.004 * t + np.sin(2 * np.pi * t / 24) + 0.25 * rng.standard_normal(steps)
    starts = np.arange(0, steps - look_back - horizon + 1)
    feats, targets = [], []
    for s in starts:
        window = x[s : s + look_back]
        trend = moving_average(window, kernel)
        feats.append(np.concatenate([trend, window - trend]))
        targets.append(x[s + look_back : s + look_back + horizon])
    feats, targets = np.array(feats), np.array(targets)
    n_train = int(0.7 * len(starts))
    a, b = feats[:n_train], targets[:n_train]
    ridge = 1e-2 * np.eye(a.shape[1])
    weights = np.linalg.solve(a.T @ a + ridge, a.T @ b)
    s = starts[-1]
    window = x[s : s + look_back]
    trend = moving_average(window, kernel)
    forecast = np.concatenate([trend, window - trend]) @ weights
    truth = x[s + look_back : s + look_back + horizon]
    repeat = np.repeat(window[-1], horizon)
    mse_lin = float(np.mean((forecast - truth) ** 2))
    mse_rep = float(np.mean((repeat - truth) ** 2))
    ctx = np.arange(look_back)
    hor = np.arange(look_back, look_back + horizon)
    fig, axes = plt.subplots(
        3, 1, figsize=(9, 7), sharex=True, gridspec_kw={"height_ratios": [1, 1, 1.4]}
    )
    axes[0].plot(ctx, window, color=GRAY, lw=1, label="input window (96 steps)")
    axes[0].plot(ctx, trend, color=BLUE, lw=2, label="trend: moving average of 25")
    axes[0].set_title("1. Split the window: trend …", loc="left", fontsize=10)
    axes[1].plot(ctx, window - trend, color=ORANGE, lw=1.2, label="remainder")
    axes[1].set_title(
        "… and remainder (the window minus the trend)", loc="left", fontsize=10
    )
    ax = axes[2]
    ax.plot(ctx, window, color=GRAY, lw=1)
    ax.plot(hor, truth, color="black", lw=1, ls="--", label="what really happened")
    ax.plot(hor, forecast, color=GREEN, lw=2, label=f"DLinear-style: MSE {mse_lin:.2f}")
    ax.plot(
        hor, repeat, color=RED, lw=1.5, label=f"repeat last value: MSE {mse_rep:.2f}"
    )
    ax.axvline(look_back - 0.5, color=GRAY, lw=0.8, ls=":")
    ax.set_title(
        "2. One linear map per part, summed: the 48-step forecast",
        loc="left",
        fontsize=10,
    )
    ax.set_xlabel("step in the window (0\u201395 given, 96\u2013143 predicted)")
    for a_ in axes:
        a_.legend(loc="upper left", fontsize=8, frameon=False)
    axes[2].legend(loc="lower left", fontsize=8, frameon=False, ncol=3)
    axes[2].set_ylim(window.min() - 1.0, max(window.max(), truth.max()) + 0.3)
    print(f"  dlinear_toy: MSE linear {mse_lin:.3f}, repeat {mse_rep:.3f}")
    save(fig, "dlinear-toy")


def benchmark_bars() -> None:
    """Average long-term forecasting MSE of 13 models in the TSLib benchmark, as
    printed on the bars of Figure 9 of the survey (wang2026deep, p. 12): with the
    unified look-back of 96 steps, and with the look-back searched among 96, 192, 336
    and 512. Colored by backbone."""
    data = [
        ("iTransformer", "Transformer", 0.342, 0.317),
        ("PatchTST", "Transformer", 0.373, 0.305),
        ("Crossformer", "Transformer", 0.559, 0.490),
        ("Autoformer", "Transformer", 0.436, 0.436),
        ("Non-stationary Tr.", "Transformer", 0.427, 0.430),
        ("FEDformer", "Transformer", 0.403, 0.394),
        ("TimesNet", "CNN", 0.381, 0.362),
        ("SCINet", "CNN", 0.589, 0.369),
        ("Mamba", "RNN", 0.429, 0.386),
        ("DLinear", "MLP", 0.414, 0.332),
        ("N-BEATS", "MLP", 0.371, 0.313),
        ("TiDE", "MLP", 0.459, 0.352),
        ("StemGNN", "GNN", 0.442, 0.432),
    ]
    colors = {"Transformer": BLUE, "CNN": BROWN, "RNN": PURPLE, "MLP": GREEN}
    colors["GNN"] = GRAY
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.8), sharey=False)
    titles = ["Look-back fixed at 96 steps", "Look-back searched (96 to 512)"]
    for ax, col, title in zip(axes, [2, 3], titles, strict=True):
        rows = sorted(data, key=lambda r: r[col], reverse=True)
        names = [r[0] for r in rows]
        values = [r[col] for r in rows]
        ax.barh(names, values, color=[colors[r[1]] for r in rows])
        for i, v in enumerate(values):
            ax.text(v + 0.005, i, f"{v:.3f}", va="center", fontsize=8)
        ax.set_xlim(0, 0.68)
        ax.set_title(title, loc="left", fontsize=10)
        ax.set_xlabel("average MSE, lower is better")
        ax.tick_params(axis="y", length=0)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in colors.values()]
    fig.legend(
        handles, list(colors), loc="lower center", ncol=5, fontsize=9, frameon=False
    )
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "benchmark-bars.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote benchmark-bars.png")


if __name__ == "__main__":
    token_kinds()
    patching_512()
    token_cost()
    model_lineage()
    dlinear_toy()
    benchmark_bars()
