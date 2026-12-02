"""Draw the figures of the time-series drift docs, in the folder above, into this one.

usage (from the repository root; matplotlib runs in a temporary uv environment, so it
is not a project dependency):
    uv run --no-project --with matplotlib==3.10.7 --with numpy python \
        docs/research/knowledge/time-series/drift/assets/make_figures.py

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
BLUE, ORANGE, GREEN, RED, GRAY = "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#7f7f7f"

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


def rolling(x: np.ndarray, width: int, fn) -> np.ndarray:
    out = np.full(x.size, np.nan)
    for i in range(width - 1, x.size):
        out[i] = fn(x[i - width + 1 : i + 1])
    return out


def lag_windows(x: np.ndarray, look_back: int, horizon: int, starts) -> tuple:
    feats = np.array([x[s : s + look_back] for s in starts])
    targets = np.array([x[s + look_back : s + look_back + horizon] for s in starts])
    return feats, targets


def what_changes() -> None:
    """Four hourly series of 40 days, and how a forecaster fitted on the first 15 days
    does on the rest. The forecaster is a linear map from the last 48 steps to the
    next 24 (least squares, small ridge), fitted once on windows inside days 1-15;
    its error is the mean squared error of the 24-step forecast made at each step.
    "Before" averages the forecasts made after the fitting period and ending before
    the change (days 16-20); "after", those whose input starts after the change.

    - stationary: noise around a fixed level;
    - trend and seasonality: not stationary, but the same rule all along;
    - level shift: the level jumps by 3 at day 21, a drift;
    - new rhythm: the daily rhythm (period 24) becomes a 16-step rhythm at day 21.
    """
    rng = np.random.default_rng(21)
    steps, change, fit_end, look_back, horizon = 960, 480, 360, 48, 24
    t = np.arange(steps)
    noise = 0.3 * rng.standard_normal((4, steps))
    daily = np.sin(2 * np.pi * t / 24)
    series = [
        ("Stationary: noise around a fixed level", noise[0]),
        (
            "Trend and seasonality: not stationary, same rule all along",
            0.01 * t + daily + noise[1],
        ),
        ("Level shift at day 21: drift", daily + 3.0 * (t >= change) + noise[2]),
        (
            "New rhythm at day 21 (period 24 → 16): drift",
            np.where(t < change, daily, np.sin(2 * np.pi * (t - change) / 16))
            + noise[3],
        ),
    ]
    fig, axes = plt.subplots(
        4, 2, figsize=(10.5, 8.6), gridspec_kw={"width_ratios": [1.6, 1]}
    )
    for row, (title, x) in enumerate(series):
        ax = axes[row, 0]
        ax.plot(t, x, color=GRAY, lw=0.8)
        ax.plot(
            t, rolling(x, 48, np.mean), color=BLUE, lw=2, label="mean, last 48 steps"
        )
        ax.axvline(change, color=RED, lw=0.8, ls=":")
        ax.set_title(title, loc="left", fontsize=10)
        ax.set_xlim(0, steps)
        train = np.arange(0, fit_end - look_back - horizon + 1)
        a, b = lag_windows(x, look_back, horizon, train)
        weights = np.linalg.solve(a.T @ a + 1e-1 * np.eye(look_back), a.T @ b)
        every = np.arange(0, steps - look_back - horizon + 1)
        fa, fb = lag_windows(x, look_back, horizon, every)
        err = np.mean((fa @ weights - fb) ** 2, axis=1)
        when = every + look_back  # the step at which each forecast is made
        ax = axes[row, 1]
        ax.axvspan(0, fit_end, color=GRAY, alpha=0.12)
        ax.plot(when, err, color=ORANGE, lw=1.2)
        ax.axvline(change, color=RED, lw=0.8, ls=":")
        ax.set_yscale("log")
        ax.set_ylim(0.03, 30)
        ax.set_xlim(0, steps)
        ax.set_ylabel("forecast MSE")
        before = err[(every >= fit_end) & (when + horizon <= change)].mean()
        after = err[every >= change].mean()
        ax.set_title(
            f"error: {before:.2f} before, {after:.2f} after", loc="left", fontsize=10
        )
        print(f"  what_changes row {row}: before {before:.3f}, after {after:.3f}")
    axes[0, 0].legend(loc="upper left", fontsize=8, frameon=False)
    axes[0, 1].text(20, 12, "fitted here", color=GRAY, fontsize=8)
    axes[-1, 0].set_xlabel("hour")
    axes[-1, 1].set_xlabel("hour at which the 24-step forecast is made")
    save(fig, "what-changes")


def smooth_noise(rng: np.random.Generator, steps: int, kernel: int) -> np.ndarray:
    raw = rng.standard_normal(steps + kernel)
    out = np.convolve(raw, np.ones(kernel) / kernel, mode="valid")[:steps]
    return out / out.std()


def temporal_vs_concept() -> None:
    """An outside driver x and a target y over 400 steps, with a change at step 200.
    Temporal shift: x moves to a higher level and a wider spread, and y = 2x + noise
    all along, so the points slide along the same line. Concept drift: x keeps its
    distribution, but y = 2x becomes y = -2x, so the line itself turns."""
    rng = np.random.default_rng(22)
    steps, change = 400, 200
    t = np.arange(steps)
    late = t >= change
    base = smooth_noise(rng, steps, 10)
    x_temporal = np.where(late, 4.0 + 2.0 * base, base)
    y_temporal = 2.0 * x_temporal + 0.4 * rng.standard_normal(steps)
    x_concept = base
    y_concept = np.where(late, -2.0, 2.0) * x_concept + 0.4 * rng.standard_normal(steps)
    rows = [
        ("Temporal shift: the values move, the rule stays", x_temporal, y_temporal),
        ("Concept drift: the values stay, the rule changes", x_concept, y_concept),
    ]
    fig, axes = plt.subplots(
        2, 2, figsize=(10.5, 6.4), gridspec_kw={"width_ratios": [1.7, 1]}
    )
    for row, (title, x, y) in enumerate(rows):
        ax = axes[row, 0]
        ax.plot(t, x, color=GREEN, lw=1, label="driver x")
        ax.plot(t, y, color=BLUE, lw=1, label="target y")
        ax.axvline(change, color=RED, lw=0.8, ls=":")
        ax.set_title(title, loc="left", fontsize=10)
        ax.legend(loc="upper left", fontsize=8, frameon=False, ncol=2)
        ax.set_xlim(0, steps)
        ax = axes[row, 1]
        ax.scatter(
            x[~late], y[~late], s=6, color=GRAY, alpha=0.6, label="steps 1\u2013200"
        )
        ax.scatter(
            x[late], y[late], s=6, color=ORANGE, alpha=0.6, label="steps 201\u2013400"
        )
        ax.set_xlabel("x")
        ax.set_ylabel("y")
        ax.set_title("y against x", loc="left", fontsize=10)
        ax.legend(loc="upper left", fontsize=8, frameon=False, markerscale=2)
    axes[1, 0].set_xlabel("time step")
    axes[0, 0].set_ylim(-6, 30)
    axes[1, 0].set_ylim(-9, 13)
    save(fig, "temporal-vs-concept")


def per_window_norm(w: np.ndarray, eps: float = 1e-5) -> tuple:
    """Mean and spread of each channel (column) of a window."""
    mean = w.mean(axis=0)
    std = np.sqrt(w.var(axis=0) + eps)
    return mean, std


def window_normalization() -> None:
    """A real forecaster with and without per-window normalization (the idea behind
    reversible instance normalization, without its learned scale and shift).

    The target y follows an outside driver x 6 steps later. The forecaster looks up
    the 5 training windows whose last 12 steps of x and y are closest to the current
    window's, and
    averages the 6 steps of y that followed them: a simple learned model that, like
    most networks, can only answer with what it saw in training. It is fitted once,
    on a training period at level 10 with spread 1, then used on three test periods:
    - like training;
    - temporal shift: x and y at level 30, with twice the spread; same rule;
    - concept drift: same level and spread, but y now moves opposite to x.
    Normalized version: each window's channels are standardized with the window's own
    mean and spread, the lookup and the answer are in that scale, and the answer is
    mapped back with the current window's mean and spread of y.
    """
    look_back, horizon, lag, steps, k_near, match = 48, 6, 6, 1200, 5, 12

    def make(level: float, spread: float, sign: float, seed_shift: int) -> np.ndarray:
        r = np.random.default_rng(23 + seed_shift)
        d = smooth_noise(r, steps + lag, 8)
        x = level + spread * d[lag:]
        y = level + sign * spread * d[:-lag] + 0.05 * spread * r.standard_normal(steps)
        return np.stack([x, y], axis=1)

    def windows(data: np.ndarray) -> tuple:
        starts = np.arange(0, steps - look_back - horizon + 1, 3)
        ins = np.array([data[s : s + look_back] for s in starts])
        outs = np.array(
            [data[s + look_back : s + look_back + horizon, 1] for s in starts]
        )
        return ins, outs

    def predict(memory_in, memory_out, ins: np.ndarray) -> np.ndarray:
        flat = memory_in[:, -match:].reshape(len(memory_in), -1)
        preds = []
        for w in ins[:, -match:].reshape(len(ins), -1):
            nearest = np.argsort(((flat - w) ** 2).sum(axis=1))[:k_near]
            preds.append(memory_out[nearest].mean(axis=0))
        return np.array(preds)

    def normalize(ins: np.ndarray) -> tuple:
        stats = [per_window_norm(w) for w in ins]
        means = np.array([m for m, _ in stats])
        stds = np.array([sd for _, sd in stats])
        return (ins - means[:, None, :]) / stds[:, None, :], means, stds

    train_in, train_out = windows(make(10.0, 1.0, 1.0, 0))
    norm_train, means, stds = normalize(train_in)
    norm_train_out = (train_out - means[:, 1:2]) / stds[:, 1:2]

    cases = [
        ("Like training (level 10, spread 1)", make(10.0, 1.0, 1.0, 1)),
        ("Temporal shift (level 30, spread 2, same rule)", make(30.0, 2.0, 1.0, 2)),
        ("Concept drift (y now moves opposite to x)", make(10.0, 1.0, -1.0, 3)),
    ]
    fig, axes = plt.subplots(3, 1, figsize=(9.5, 8.4))
    for ax, (title, data) in zip(axes, cases, strict=True):
        ins, outs = windows(data)
        raw = predict(train_in, train_out, ins)
        n_in, m, sd = normalize(ins)
        normed = predict(norm_train, norm_train_out, n_in) * sd[:, 1:2] + m[:, 1:2]
        mse_raw = float(np.mean((raw - outs) ** 2))
        mse_norm = float(np.mean((normed - outs) ** 2))
        k = 40  # one window to show
        ctx = np.arange(look_back)
        hor = np.arange(look_back, look_back + horizon)
        ax.plot(ctx, ins[k, :, 0], color=GREEN, lw=1, alpha=0.7, label="driver x")
        ax.plot(ctx, ins[k, :, 1], color=GRAY, lw=1.2, label="target y (given)")
        ax.plot(hor, outs[k], "k--", lw=1.2, label="y, what really happened")
        ax.plot(hor, raw[k], color=RED, lw=2, label=f"raw model: MSE {mse_raw:.2f}")
        ax.plot(
            hor,
            normed[k],
            color=BLUE,
            lw=2,
            label=f"per-window normalized: MSE {mse_norm:.2f}",
        )
        ax.axvline(look_back - 0.5, color=GRAY, lw=0.8, ls=":")
        ax.set_title(title, loc="left", fontsize=10)
        ax.set_xlim(0, look_back + horizon + 22)
        ax.legend(loc="center right", fontsize=8, frameon=False)
        print(f"  window_normalization {title}: raw {mse_raw:.3f}, norm {mse_norm:.3f}")
    axes[-1].set_xlabel("step in the window (0\u201347 given, 48\u201353 predicted)")
    save(fig, "window-normalization")


if __name__ == "__main__":
    what_changes()
    temporal_vs_concept()
    window_normalization()
