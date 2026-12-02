"""Draw the figures of the drift docs, in the folder above, into this one.

usage (from the repository root; matplotlib is in the project's dev dependencies):
    uv run python docs/research/knowledge/drift/assets/make_figures.py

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
BLUE, ORANGE, RED, GRAY = "#1f77b4", "#ff7f0e", "#d62728", "#7f7f7f"
GREEN = "#2ca02c"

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


def kinds_of_shift() -> None:
    """Before and after, on two-feature data with two classes split by a line:
    covariate shift moves the points, label shift changes how many of each class
    there are, concept drift moves the line."""

    def cloud(center, n):
        return RNG.normal(center, 0.55, size=(n, 2))

    def draw(ax, pos, neg, slope, title, line_color):
        ax.scatter(*neg.T, s=12, color=BLUE, alpha=0.7, label="class 0")
        ax.scatter(*pos.T, s=12, color=ORANGE, alpha=0.7, label="class 1")
        x = np.linspace(-2, 4, 2)
        ax.plot(x, 1 + slope * (x - 1), color=line_color, lw=2)
        ax.set(xlim=(-2, 4), ylim=(-2, 4), xticks=[], yticks=[], title=title)
        ax.title.set_fontsize(9)

    before_neg, before_pos = cloud((0, 0), 60), cloud((2, 2), 60)
    cases = [
        (
            "Covariate shift: the inputs move,\nthe rule stays",
            cloud((1, -0.6), 60),
            cloud((3, 1.4), 60),
            -1,
        ),
        (
            "Label shift: class 1 becomes rarer,\neach class looks the same",
            cloud((0, 0), 100),
            cloud((2, 2), 20),
            -1,
        ),
        (
            "Concept drift: the inputs stay,\nthe rule changes",
            before_neg,
            before_pos,
            -0.25,
        ),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.6))
    draw(
        axes[0],
        before_pos,
        before_neg,
        -1,
        "Before: what the model\nlearned from",
        GRAY,
    )
    for ax, (title, neg, pos, slope) in zip(axes[1:], cases, strict=True):
        if slope != -1:
            # Concept drift: the same points, now labeled by the new rule.
            points = np.vstack([neg, pos])
            above = points[:, 1] > 1 + slope * (points[:, 0] - 1)
            neg, pos = points[~above], points[above]
            x = np.linspace(-2, 4, 2)
            ax.plot(x, 1 - (x - 1), color=GRAY, lw=1.5, ls="--")
        draw(ax, pos, neg, slope, title, RED if slope != -1 else GRAY)
    axes[0].legend(loc="upper left", fontsize=8, frameon=False)
    save(fig, "kinds-of-shift")


def drift_types() -> None:
    """The four ways a change unfolds over time, on the level of a signal."""
    t = np.arange(400)
    old, new = 0.0, 3.0
    sudden = np.where(t < 200, old, new)
    # Gradual: the new concept shows up more and more often, the old one less.
    p_new = np.clip((t - 120) / 160, 0, 1)
    gradual = np.where(RNG.random(t.size) < p_new, new, old)
    incremental = old + (new - old) * np.clip((t - 120) / 160, 0, 1)
    recurring = np.where((t >= 140) & (t < 280), new, old)
    cases = [
        (
            "Sudden: the new concept replaces the old one at once"
            " (a new product launched)",
            sudden,
        ),
        (
            "Gradual: old and new alternate, the new more and more often"
            " (new kinds of spam)",
            gradual,
        ),
        (
            "Incremental: the old concept slowly turns into the new one"
            " (a camera lens wearing out)",
            incremental,
        ),
        (
            "Recurring: an old concept comes back (the Christmas season, every year)",
            recurring,
        ),
    ]
    fig, axes = plt.subplots(4, 1, figsize=(10, 7), sharex=True)
    for ax, (title, level) in zip(axes, cases, strict=True):
        y = level + 0.35 * RNG.standard_normal(t.size)
        ax.plot(t, y, color=BLUE, lw=0.8)
        ax.plot(t, level, color=RED, lw=1.5, alpha=0.8)
        ax.set_yticks([old, new], ["old\nconcept", "new\nconcept"])
        ax.set_title(title, loc="left", fontsize=10)
    axes[-1].set_xlabel("time")
    save(fig, "drift-types")


def drift_detection() -> None:
    """A fixed reference window against a sliding recent window: their difference
    crosses the alarm threshold some time after the change."""
    t = np.arange(500)
    change = 300
    y = np.where(t < change, 0.0, 1.0) + 0.6 * RNG.standard_normal(t.size)
    hist = slice(0, 150)
    width = 60
    stat = np.full(t.size, np.nan)
    for end in range(width, t.size):
        stat[end] = abs(y[end - width : end].mean() - y[hist].mean())
    threshold = 0.5
    alarm = int(np.argmax(stat > threshold))

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(10, 5.2), sharex=True)
    top.plot(t, y, color=BLUE, lw=0.8)
    top.axvspan(0, 150, color=GRAY, alpha=0.2)
    top.text(75, 2.4, "reference window", ha="center", fontsize=9)
    top.axvspan(alarm - width, alarm, color=ORANGE, alpha=0.25)
    top.text(alarm - width / 2, 2.4, "recent window", ha="center", fontsize=9)
    top.axvline(change, color=RED, ls="--", lw=1)
    top.text(change + 4, -2.1, "the change", color=RED, fontsize=9)
    top.set(
        ylim=(-2.4, 2.9),
        yticks=[],
        title="A monitored quantity, e.g. a feature's average"
        " or the model's error rate",
    )
    top.title.set_fontsize(10)

    bottom.plot(t, stat, color=BLUE, lw=1.2)
    bottom.axhline(threshold, color=GRAY, ls="--", lw=1)
    bottom.text(5, threshold + 0.05, "alarm threshold", fontsize=9, color=GRAY)
    bottom.axvline(change, color=RED, ls="--", lw=1)
    bottom.axvline(alarm, color=ORANGE, lw=1.5)
    bottom.annotate(
        "",
        xy=(alarm, 1.05),
        xytext=(change, 1.05),
        arrowprops={"arrowstyle": "<->", "color": "black"},
    )
    bottom.text((change + alarm) / 2, 1.12, "delay", ha="center", fontsize=9)
    bottom.set(
        xlabel="time",
        ylabel="difference of the means",
        ylim=(0, 1.35),
        title="Their difference, recomputed as the recent window slides",
    )
    bottom.title.set_fontsize(10)
    save(fig, "drift-detection")


def scene(winter: bool = False, seed: int = 0, building: str = "house") -> np.ndarray:
    """A small synthetic photo: sky, sun, a building, and grass or snow; RGB in [0, 1].

    `building` is "house", "shed" (small, low, no door) or "none".
    """
    size = 48
    y, x = np.mgrid[0:size, 0:size] / size
    img = np.zeros((size, size, 3))
    img[:] = np.stack([0.45 + 0.3 * y, 0.65 + 0.2 * y, 0.95 - 0.1 * y], axis=-1)  # sky
    ground = y > 0.68
    img[ground] = (0.93, 0.95, 0.98) if winter else (0.30, 0.62, 0.25)
    sun = (x - 0.8) ** 2 + (y - 0.18) ** 2 < 0.008
    img[sun] = (1.0, 0.85, 0.2)
    if building == "house":
        wall = (x > 0.25) & (x < 0.5) & (y > 0.48) & (y < 0.75)
        img[wall] = (0.62, 0.42, 0.28)
        roof = (y > 0.3) & (y < 0.48) & (np.abs(x - 0.375) < (y - 0.3) * 0.9)
        img[roof] = (0.75, 0.15, 0.12)
        door = (x > 0.34) & (x < 0.41) & (y > 0.6) & (y < 0.75)
        img[door] = (0.3, 0.18, 0.1)
    elif building == "shed":
        wall = (x > 0.3) & (x < 0.45) & (y > 0.62) & (y < 0.75)
        img[wall] = (0.62, 0.42, 0.28)
        roof = (y > 0.54) & (y < 0.62) & (np.abs(x - 0.375) < (y - 0.54) * 1.2)
        img[roof] = (0.75, 0.15, 0.12)
    noise = np.random.default_rng(seed).normal(0, 0.03, img.shape)  # photo grain
    return np.clip(img + noise, 0, 1)


def blur(img: np.ndarray, times: int) -> np.ndarray:
    """Average each pixel with its neighbors, `times` times: a softer lens each time."""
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


def new_camera(img: np.ndarray) -> np.ndarray:
    """A different camera: warmer, faded colors."""
    gray = img.mean(axis=-1, keepdims=True)
    warm = 0.55 * img + 0.45 * gray * np.array([1.25, 1.0, 0.7])
    return np.clip(warm + 0.08, 0, 1)


def drawing(img: np.ndarray) -> np.ndarray:
    """A sketch of the same scene: dark outlines on white paper."""
    gray = img.mean(axis=-1)
    gy, gx = np.gradient(gray)
    edges = np.clip(np.hypot(gx, gy) * 6, 0, 1)
    sketch = 1 - edges
    return np.repeat(sketch[..., None], 3, axis=-1)


def drift_types_images() -> None:
    """The four shapes of drift on images instead of a signal: each row is one
    shape, each column one moment in time."""
    steps = 8
    gradual_new = [0, 0, 1, 0, 1, 0, 1, 1]  # the new kind more and more often
    seasons = [0, 0, 1, 1, 0, 0, 1, 1]  # summer, winter, summer again
    rows = [
        (
            "Sudden: the camera is replaced, and the colors change at once",
            [
                new_camera(scene(seed=i)) if i >= 4 else scene(seed=i)
                for i in range(steps)
            ],
        ),
        (
            "Gradual: drawings appear among the photos, more and more often",
            [
                drawing(scene(seed=i)) if gradual_new[i] else scene(seed=i)
                for i in range(steps)
            ],
        ),
        (
            "Incremental: the lens wears out, and every image is a bit blurrier",
            [blur(scene(seed=i), [0, 0, 1, 2, 3, 4, 5, 6][i]) for i in range(steps)],
        ),
        (
            "Recurring: summer, winter, then summer again",
            [scene(winter=bool(seasons[i]), seed=i) for i in range(steps)],
        ),
    ]
    # One subfigure per row, so each row can carry its own title.
    fig = plt.figure(figsize=(12, 7), layout="constrained")
    for subfig, (title, images) in zip(fig.subfigures(len(rows), 1), rows, strict=True):
        subfig.suptitle(title, x=0.01, ha="left", fontsize=10, fontweight="bold")
        for c, (ax, img) in enumerate(
            zip(subfig.subplots(1, steps), images, strict=True)
        ):
            ax.imshow(img, interpolation="nearest")
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_xlabel(f"time {c + 1}", fontsize=8)
            for spine in ax.spines.values():
                spine.set_visible(False)
    # Saved directly: the constrained layout already places everything.
    fig.savefig(OUT / "drift-types-images.png", facecolor="white")
    plt.close(fig)
    print("wrote drift-types-images.png")


def drift_types_shopping() -> None:
    """The four shapes of drift on table data: what share of a shop's sales goes
    to each kind of product, quarter by quarter over two years."""
    quarters = np.arange(1, 9)
    # Shares of: everyday items, a new gadget, Christmas decorations.
    old, new = np.array([0.8, 0.0, 0.2]), np.array([0.5, 0.4, 0.1])
    christmas = np.array([0.55, 0.0, 0.45])
    gradual_new = [0, 0, 1, 0, 1, 0, 1, 1]
    slide = np.clip((quarters - 2) / 5, 0, 1)
    cases = [
        (
            "Sudden: a new gadget is launched in quarter 5",
            [new if q >= 5 else old for q in quarters],
        ),
        (
            "Gradual: quarters like the new ones, more and more often",
            [new if g else old for g in gradual_new],
        ),
        (
            "Incremental: the gadget's share grows a little every quarter",
            [old + (new - old) * s for s in slide],
        ),
        (
            "Recurring: the Christmas quarter comes back every year",
            [christmas if q in (4, 8) else old for q in quarters],
        ),
    ]
    names = ["everyday items", "the new gadget", "Christmas decorations"]
    colors = [GRAY, ORANGE, RED]
    fig, axes = plt.subplots(2, 2, figsize=(11, 6.4), sharey=True, layout="constrained")
    for ax, (title, shares) in zip(axes.flat, cases, strict=True):
        shares = np.array(shares)
        bottom = np.zeros(quarters.size)
        for k in range(3):
            ax.bar(
                quarters,
                shares[:, k],
                bottom=bottom,
                color=colors[k],
                width=0.75,
                label=names[k],
            )
            bottom += shares[:, k]
        ax.set(xticks=quarters, ylim=(0, 1), xlabel="quarter", ylabel="share of sales")
        ax.set_title(title, loc="left", fontsize=10)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside upper center", ncol=3, frameon=False)
    # Saved directly: the constrained layout already places everything.
    fig.savefig(OUT / "drift-types-shopping.png", facecolor="white")
    plt.close(fig)
    print("wrote drift-types-shopping.png")


def shift_images() -> None:
    """The three kinds of shift on images, for the question "is there a house?":
    the labeled examples the model learned from, and the new data it meets."""
    yes, no = "house", "no house"
    photos = [
        scene(seed=i, building=b)
        for i, b in enumerate(["house", "none", "house", "none"])
    ]
    rows = [
        (
            "Covariate shift: the same scenes arrive as drawings;"
            " the rule for the label is the same",
            photos,
            [yes, no, yes, no],
            [drawing(p) for p in photos],
            [yes, no, yes, no],
        ),
        (
            "Label shift: each image looks like before, but houses become rare",
            photos,
            [yes, no, yes, no],
            [
                scene(seed=10 + i, building=b)
                for i, b in enumerate(["none", "none", "house", "none"])
            ],
            [no, no, yes, no],
        ),
        (
            "Concept drift: the same images, but a small shed now counts as a house",
            [
                scene(seed=20 + i, building=b)
                for i, b in enumerate(["house", "shed", "none", "shed"])
            ],
            [yes, no, no, no],
            [
                scene(seed=20 + i, building=b)
                for i, b in enumerate(["house", "shed", "none", "shed"])
            ],
            [yes, yes, no, yes],
        ),
    ]
    fig = plt.figure(figsize=(12, 7.4), layout="constrained")
    for subfig, (title, before, before_labels, after, after_labels) in zip(
        fig.subfigures(len(rows), 1), rows, strict=True
    ):
        subfig.suptitle(title, x=0.01, ha="left", fontsize=10, fontweight="bold")
        axes = subfig.subplots(1, 9, width_ratios=[1, 1, 1, 1, 0.5, 1, 1, 1, 1])
        images = [*before, None, *after]
        labels = [*before_labels, None, *after_labels]
        for c, (ax, img, label) in enumerate(zip(axes, images, labels, strict=True)):
            for spine in ax.spines.values():
                spine.set_visible(False)
            ax.set_xticks([])
            ax.set_yticks([])
            if img is None:
                ax.text(0.5, 0.5, "→", ha="center", va="center", fontsize=22)
                ax.set_facecolor("none")
                continue
            ax.imshow(img, interpolation="nearest")
            ax.set_xlabel(
                label,
                fontsize=9,
                color=ORANGE if label == yes else BLUE,
                fontweight="bold",
            )
            if c in (0, 5):
                ax.set_title(
                    "learned from" if c == 0 else "new data",
                    loc="left",
                    fontsize=9,
                    color=GRAY,
                )
    fig.savefig(OUT / "shift-images.png", facecolor="white")
    plt.close(fig)
    print("wrote shift-images.png")


def error_based_detection() -> None:
    """Watching the model's error rate: a warning when it rises clearly above its
    best level (about 2 standard deviations), a drift alarm when it rises further
    (about 3). The error rate jumps from 10% to 30% at step 600."""
    rng = np.random.default_rng(51)  # its own seed: the other figures don't change
    n, change = 1000, 600
    p_true = np.where(np.arange(n) < change, 0.10, 0.30)
    errors = rng.random(n) < p_true
    steps = np.arange(1, n + 1)
    rate = np.cumsum(errors) / steps
    sd = np.sqrt(rate * (1 - rate) / steps)
    best, best_sd = np.inf, 0.0
    warn_level = np.full(n, np.nan)
    drift_level = np.full(n, np.nan)
    warning = drift = None
    for i in range(30, n):  # wait for a few errors before trusting the rate
        if rate[i] + sd[i] < best + best_sd:
            best, best_sd = rate[i], sd[i]
        warn_level[i] = best + 2 * best_sd
        drift_level[i] = best + 3 * best_sd
        if warning is None and rate[i] + sd[i] > warn_level[i] and i > change:
            warning = i
        if drift is None and rate[i] + sd[i] > drift_level[i] and i > change:
            drift = i
    assert warning is not None and drift is not None  # both fire in this example
    fig, ax = plt.subplots(figsize=(10, 4.2))
    shown = steps >= 50  # the first steps are too few to estimate a rate
    ax.plot(steps[shown], rate[shown], color=BLUE, lw=1.6, label="error rate so far")
    ax.plot(
        steps[shown],
        warn_level[shown],
        color=ORANGE,
        lw=1.2,
        ls="--",
        label="warning level",
    )
    ax.plot(
        steps[shown],
        drift_level[shown],
        color=RED,
        lw=1.2,
        ls="--",
        label="drift level",
    )
    ax.axvline(change, color=GRAY, lw=1)
    ax.text(change - 5, 0.03, "the change", color=GRAY, fontsize=9, ha="right")
    for step, color, label in [(warning, ORANGE, "warning"), (drift, RED, "drift")]:
        ax.axvline(step, color=color, lw=1.5)
        ax.text(step + 5, 0.03, label, color=color, fontsize=9)
    ax.set(xlabel="item", ylabel="error rate", ylim=(0, 0.25), xlim=(0, 1010))
    ax.legend(frameon=False, fontsize=9, loc="lower left")
    ax.set_title(
        "The model's error rate, its warning and drift levels", loc="left", fontsize=10
    )
    save(fig, "error-based-detection")


def responses_simulation() -> None:
    """A toy comparison of four responses to drift. The quantity to predict has a
    level that changes: concept A (level 0) for periods 1-4, B (level 3) for 5-8,
    A again for 9-12. Each "model" predicts the average of the data it was trained
    on; its error on a period is the mean squared error on that period's data."""
    rng = np.random.default_rng(61)  # its own seed: the other figures don't change
    levels = [0] * 4 + [3] * 4 + [0] * 4
    data = [lv + rng.standard_normal(200) for lv in levels]
    periods = np.arange(1, 13)

    def err(pred, k):
        return float(np.mean((data[k] - pred) ** 2))

    nothing, window, everything, several = [], [], [], []
    for k in range(1, 12):  # predict period k+1 from periods up to k
        nothing.append(err(data[0].mean(), k))
        window.append(err(np.concatenate(data[max(0, k - 2) : k]).mean(), k))
        everything.append(err(np.concatenate(data[:k]).mean(), k))
        stored = [d.mean() for d in data[:k]]  # one model per past period
        best = min(
            stored, key=lambda m: err(m, k - 1)
        )  # the one best on the last period
        several.append(err(best, k))
    fig, (top, bottom) = plt.subplots(
        2, 1, figsize=(10, 6), sharex=True, gridspec_kw={"height_ratios": [1, 1.6]}
    )
    top.step(periods, levels, where="mid", color=GRAY, lw=2)
    top.set(yticks=[0, 3], yticklabels=["A", "B"], ylabel="concept")
    top.set_title("The concept: A, then B, then A again", loc="left", fontsize=10)
    x = periods[1:]
    for ys, color, label in [
        (nothing, GRAY, "do nothing: keep the model of period 1"),
        (window, BLUE, "retrain on the last 2 periods"),
        (everything, ORANGE, "retrain on all periods so far"),
        (several, GREEN, "keep one model per period, use the best on the last"),
    ]:
        bottom.plot(x, ys, color=color, marker="o", lw=1.6, label=label)
    bottom.set(xticks=periods, xlabel="period", ylabel="error on the period")
    bottom.legend(
        frameon=False,
        fontsize=8.5,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.18),
        ncol=2,
    )
    bottom.set_title(
        "Each response, scored on the next period", loc="left", fontsize=10
    )
    save(fig, "responses-simulation")


if __name__ == "__main__":
    kinds_of_shift()
    drift_types()
    drift_detection()
    drift_types_images()
    drift_types_shopping()
    shift_images()
    error_based_detection()
    responses_simulation()
