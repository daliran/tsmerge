"""Draw the figures of the protocol docs, in the folder above, here.

usage (from the repository root; matplotlib is in the project's dev dependencies):
    uv run python docs/research/method/protocol/assets/make_figures.py

The figures are schematic: proportions are illustrative, not those of a dataset. The
PNGs are committed next to this file; rerun it after changing a figure, and commit both.
"""

from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle

OUT = Path(__file__).resolve().parent
BLUE, ORANGE, GREEN, GRAY = "#1f77b4", "#ff7f0e", "#2ca02c", "#7f7f7f"
COLORS = {"train": (BLUE, 0.35), "val": (GREEN, 0.45), "test": (ORANGE, 0.5)}

plt.rcParams.update({"figure.dpi": 110, "font.size": 10})


def save(fig, name: str) -> None:
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {name}.png")


def bar(ax, y: float, parts: list[tuple[float, str, str]]) -> None:
    """One row of consecutive parts: (length, kind, label)."""
    x = 0.0
    for length, kind, label in parts:
        color, alpha = COLORS[kind]
        ax.add_patch(
            Rectangle(
                (x, y),
                length,
                0.6,
                facecolor=color,
                alpha=alpha,
                edgecolor="white",
                lw=1.5,
            )
        )
        if label:
            ax.text(
                x + length / 2, y + 0.3, label, ha="center", va="center", fontsize=8
            )
        x += length


def segment(name: str, length: float, val: float, test: float = 0.0) -> list:
    train = length - val - test
    parts = [(train, "train", name), (val, "val", "")]
    if test:
        parts.append((test, "test", ""))
    return parts


def segmented_split() -> None:
    """Three ways to split one series: the benchmark's single split, the segmented
    split (a base segment and N task segments, each with a held-out validation tail,
    and a test block at the end), and its variant with a test tail per segment."""
    fig, ax = plt.subplots(figsize=(11, 3.6))
    rows = [
        (
            2.0,
            "A. One split (the benchmark)",
            [(70, "train", "train"), (10, "val", "val"), (20, "test", "test")],
        ),
        (
            1.0,
            "B. Segmented split",
            segment("base", 32, 3.2)
            + segment("task 1", 16, 1.6)
            + segment("task 2", 16, 1.6)
            + segment("task 3", 16, 1.6)
            + [(20, "test", "test block")],
        ),
        (
            0.0,
            "C. Segmented, with a test tail per segment",
            segment("base", 32, 3.2, 3.2)
            + segment("task 1", 16, 1.6, 1.6)
            + segment("task 2", 16, 1.6, 1.6)
            + segment("task 3", 16, 1.6, 1.6)
            + [(20, "test", "test block")],
        ),
    ]
    for y, title, parts in rows:
        bar(ax, y, parts)
        ax.text(0, y + 0.72, title, fontsize=9, fontweight="bold")
    ax.annotate(
        "",
        xy=(100, -0.35),
        xytext=(0, -0.35),
        arrowprops={"arrowstyle": "->", "color": GRAY},
    )
    ax.text(50, -0.6, "time", ha="center", color=GRAY, fontsize=9)
    ax.set(xlim=(-1, 101), ylim=(-0.8, 2.9))
    ax.axis("off")
    ax.legend(
        handles=[
            Patch(color=BLUE, alpha=0.5, label="training part"),
            Patch(color=GREEN, alpha=0.6, label="validation tail (held out)"),
            Patch(color=ORANGE, alpha=0.6, label="test"),
        ],
        loc="upper right",
        bbox_to_anchor=(1.0, 1.08),
        ncol=3,
        frameon=False,
        fontsize=8,
    )
    save(fig, "segmented-split")


def scaling() -> None:
    """One channel whose level rises from one data dump to the next, scaled three ways:
    with a scaler learned on all segments (A), on the base segment only (B), and on
    each segment on its own (C)."""
    rng = np.random.default_rng(0)
    lengths, levels = [400, 200, 200, 200], [10.0, 12.0, 14.0, 16.0]
    names = ["base", "task 1", "task 2", "task 3"]
    parts = []
    for n, level in zip(lengths, levels, strict=True):
        t = np.arange(n)
        parts.append(level + np.sin(2 * np.pi * t / 50) + rng.normal(0, 0.4, n))
    x = np.concatenate(parts)
    edges = np.cumsum([0, *lengths])

    def standardize(values, mean, std):
        return (values - mean) / std

    all_scaled = standardize(x, x.mean(), x.std())
    base_scaled = standardize(x, parts[0].mean(), parts[0].std())
    seg_scaled = np.concatenate([standardize(p, p.mean(), p.std()) for p in parts])

    fig, axes = plt.subplots(4, 1, figsize=(11, 9), sharex=True)
    panels = [
        (x, "The raw channel: its level rises from one data dump to the next", "value"),
        (
            all_scaled,
            "A. Learned on all segments at once: the base segment sits below 0,"
            " its scale learned with later data",
            "scaled",
        ),
        (
            base_scaled,
            "B. Learned on the base segment only, then fixed: the base is centered"
            " on 0, the drift stays visible",
            "scaled",
        ),
        (
            seg_scaled,
            "C. Learned on each segment on its own: the drift disappears, and the raw"
            " value 14 (green) gets a different scaled value in each data dump",
            "scaled",
        ),
    ]
    for ax, (values, title, ylabel) in zip(axes, panels, strict=True):
        for k in range(len(lengths)):
            ax.axvspan(
                edges[k],
                edges[k + 1],
                color=BLUE if k == 0 else GRAY,
                alpha=0.10 if k == 0 else 0.05 + 0.04 * (k % 2),
            )
            mean = values[edges[k] : edges[k + 1]].mean()
            ax.hlines(mean, edges[k], edges[k + 1], color=ORANGE, lw=1.6)
        ax.plot(values, color=BLUE, lw=0.7)
        ax.axhline(0 if ylabel == "scaled" else np.nan, color="black", lw=0.6, ls=":")
        ax.set_title(title, loc="left", fontsize=10, fontweight="bold")
        ax.set_ylabel(ylabel)
    for k, name in enumerate(names):
        axes[0].text(
            (edges[k] + edges[k + 1]) / 2,
            axes[0].get_ylim()[1] * 0.98,
            name,
            ha="center",
            va="top",
            fontsize=9,
        )

    # the same raw value, scaled per segment, lands in different places
    raw = 14.0
    for k in range(1, 4):
        p = parts[k]
        y = (raw - p.mean()) / p.std()
        xm = (edges[k] + edges[k + 1]) / 2
        axes[3].plot(xm, y, "o", color=GREEN, ms=7, zorder=5)
        axes[3].text(xm + 8, y, f"{y:+.1f}", color=GREEN, fontsize=8, va="center")
    axes[3].set_ylim(-3.5, 3.2)
    axes[2].set_ylim(-3, 10)
    axes[1].set_ylim(-3.5, 3.5)
    axes[-1].set_xlabel("time (steps)")
    axes[0].legend(
        handles=[
            Patch(color=ORANGE, label="mean of each segment"),
            Patch(color=BLUE, alpha=0.3, label="base segment"),
        ],
        loc="lower right",
        frameon=False,
        fontsize=8,
    )
    fig.tight_layout()
    save(fig, "scaling")


def rolling_origin() -> None:
    """Three runs of the segmented split, each on a window of the same length ending at
    a different point of the series: the test block moves, everything else stays."""
    fig, ax = plt.subplots(figsize=(11, 3.4))
    for row, (start, end) in enumerate([(20, 100), (10, 90), (0, 80)]):
        y = 2 - row
        ax.add_patch(Rectangle((0, y), 100, 0.6, facecolor=GRAY, alpha=0.12, lw=0))
        parts = [(16, "train", "base")]
        parts += [(12, "train", f"dump {k}") for k in range(1, 5)]
        parts += [(16, "test", "test block")]
        x = start
        for length, kind, label in parts:
            color, alpha = COLORS[kind]
            ax.add_patch(
                Rectangle(
                    (x, y),
                    length,
                    0.6,
                    facecolor=color,
                    alpha=alpha,
                    edgecolor="white",
                    lw=1.5,
                )
            )
            ax.text(
                x + length / 2, y + 0.3, label, ha="center", va="center", fontsize=8
            )
            x += length
        ax.text(-1, y + 0.3, f"cut at {end}%", ha="right", va="center", fontsize=9)
    ax.annotate(
        "",
        xy=(100, -0.35),
        xytext=(0, -0.35),
        arrowprops={"arrowstyle": "->", "color": GRAY},
    )
    ax.text(50, -0.6, "the whole series, in time order", ha="center", color=GRAY)
    ax.set(xlim=(-14, 101), ylim=(-0.8, 2.75))
    ax.axis("off")
    ax.legend(
        handles=[
            Patch(color=BLUE, alpha=0.5, label="base segment and data dumps"),
            Patch(color=ORANGE, alpha=0.6, label="test block"),
            Patch(color=GRAY, alpha=0.25, label="not used in this run"),
        ],
        loc="upper right",
        bbox_to_anchor=(1.0, 1.1),
        ncol=3,
        frameon=False,
        fontsize=8,
    )
    save(fig, "rolling-origin")


if __name__ == "__main__":
    segmented_split()
    scaling()
    rolling_origin()
