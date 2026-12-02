"""Draw the figures of the time-series learning docs (folder above) into this one.

usage (from the repository root; matplotlib runs in a temporary uv environment, so it
is not a project dependency):
    uv run --no-project --with matplotlib==3.10.7 --with numpy python \
        docs/research/knowledge/time-series/learning/assets/make_figures.py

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
PURPLE = "#9467bd"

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


# --- A series made of regimes -------------------------------------------------------
# Each regime is a second-order autoregressive process, x_t = a1 x_{t-1} + a2 x_{t-2}
# + noise, that oscillates with its own period. The series runs on without a break
# from one regime to the next, so consecutive periods are correlated.

REGIMES = {"A": 24, "B": 8, "C": 4}  # regime -> oscillation period, in steps
REGIME_COLORS = {"A": BLUE, "B": ORANGE, "C": GREEN}


def ar2_coefficients(period: int, radius: float = 0.95) -> tuple:
    return 2 * radius * np.cos(2 * np.pi / period), -(radius**2)


def regime_series(order: list, length: int, rng) -> np.ndarray:
    x = np.zeros(len(order) * length + 2)
    for k, name in enumerate(order):
        a1, a2 = ar2_coefficients(REGIMES[name])
        for t in range(2 + k * length, 2 + (k + 1) * length):
            x[t] = a1 * x[t - 1] + a2 * x[t - 2] + rng.normal(0, 0.3)
    return x[2:]


def windows(x: np.ndarray, look_back: int) -> tuple:
    """All look-back windows inside x and the value that follows each one."""
    feats = np.array([x[s : s + look_back] for s in range(x.size - look_back)])
    return feats, x[look_back:]


def gradient_steps(w, feats, targets, steps: int, lr: float):
    """Plain gradient descent on the mean squared error of a linear forecaster."""
    for _ in range(steps):
        w = w - lr * 2 * feats.T @ (feats @ w - targets) / targets.size
    return w


def mse(w, feats, targets) -> float:
    return float(np.mean((feats @ w - targets) ** 2))


def chunked_run(seed: int) -> dict:
    """Four periods with regimes A, B, A, C, learned one period at a time.

    Each period has 800 steps: the first 640 for training, the last 160 held out.
    Windows are cut inside each part, never across a boundary. The model is a linear
    forecaster of the next step from the last 8. Three strategies:
    - sequential fine-tuning: 300 gradient steps on the new period, from the
      current weights;
    - replay: the same, with 100 stored windows from every earlier period added;
    - joint training: least squares on the training parts of all periods so far.
    Returns the transfer matrices of mean squared error (row: after period k;
    column: held-out part of period j).
    """
    rng = np.random.default_rng(seed)
    order, length, train_len, look_back = ["A", "B", "A", "C"], 800, 640, 8
    x = regime_series(order, length, rng)
    train, test = [], []
    for k in range(len(order)):
        part = x[k * length : (k + 1) * length]
        train.append(windows(part[:train_len], look_back))
        test.append(windows(part[train_len:], look_back))

    results = {}
    for method in ("sequential", "replay", "joint"):
        w = np.zeros(look_back)
        memory_f, memory_t = np.empty((0, look_back)), np.empty(0)
        matrix = np.zeros((len(order), len(order)))
        before = []  # error on each new period's held-out part, before training on it
        for k in range(len(order)):
            before.append(mse(w, *test[k]))
            f, t = train[k]
            if method == "joint":
                all_f = np.vstack([train[i][0] for i in range(k + 1)])
                all_t = np.concatenate([train[i][1] for i in range(k + 1)])
                w = np.linalg.lstsq(all_f, all_t, rcond=None)[0]
            else:
                if method == "replay" and memory_t.size:
                    f, t = np.vstack([f, memory_f]), np.concatenate([t, memory_t])
                w = gradient_steps(w, f, t, steps=300, lr=0.02)
                keep = rng.choice(train[k][1].size, 100, replace=False)
                memory_f = np.vstack([memory_f, train[k][0][keep]])
                memory_t = np.concatenate([memory_t, train[k][1][keep]])
            matrix[k] = [mse(w, *test[j]) for j in range(len(order))]
        results[method] = {"matrix": matrix, "before": np.array(before)}
    results.update(order=order, series=x, length=length, train_len=train_len)
    return results


def settings() -> None:
    """Three ways a series becomes a continual-learning problem, drawn on synthetic
    series: one long series cut into periods; several series arriving one after
    another; a stream learned one step at a time."""
    rng = np.random.default_rng(1)
    fig, axes = plt.subplots(3, 1, figsize=(9.5, 7.2))

    # (a) one long series, four consecutive periods
    ax = axes[0]
    t = np.arange(800)
    level = np.repeat([0.0, 1.5, 0.5, 2.5], 200)
    period = np.repeat([24, 24, 12, 24], 200)
    x = level + np.sin(2 * np.pi * t / period) + rng.normal(0, 0.25, t.size)
    for k in range(4):
        ax.axvspan(
            k * 200,
            (k + 1) * 200,
            color=[BLUE, ORANGE, GREEN, PURPLE][k],
            alpha=0.12,
            lw=0,
        )
        ax.text(k * 200 + 100, 4.1, f"period {k + 1} = task {k + 1}", ha="center")
    ax.plot(t, x, color="black", lw=0.7)
    ax.set_ylim(-1.8, 4.8)
    ax.set_title(
        "(a) One series cut into consecutive periods: domain-incremental "
        "(data-incremental if the periods look alike)",
        loc="left",
        fontsize=10,
    )
    ax.set_xlabel("time step")

    # (b) several series, one after another
    ax = axes[1]
    names = ["series 1 (building A)", "series 2 (building B)", "series 3 (building C)"]
    shapes = [(24, 1.0, 0.0), (12, 0.6, 1.0), (48, 1.4, -0.5)]
    for k, (p_, amp, lev) in enumerate(shapes):
        tt = np.arange(250)
        y = lev + amp * np.sin(2 * np.pi * tt / p_) + rng.normal(0, 0.2, tt.size)
        start = k * 280
        ax.axvspan(start, start + 250, color=[BLUE, ORANGE, GREEN][k], alpha=0.12, lw=0)
        ax.plot(start + tt, y, color="black", lw=0.7)
        ax.text(start + 125, 2.4, names[k], ha="center")
    ax.set_ylim(-2.4, 3.0)
    ax.set_xticks([])
    ax.set_title(
        "(b) Several series or datasets, one after another: domain-incremental, "
        "or task-incremental if the series is named at test time",
        loc="left",
        fontsize=10,
    )
    ax.set_xlabel("order of arrival")

    # (c) online: predict each new step, then learn from it
    ax = axes[2]
    t = np.arange(120)
    y = np.sin(2 * np.pi * t / 24) + rng.normal(0, 0.15, t.size)
    now = 96
    ax.plot(t[: now + 1], y[: now + 1], color="black", lw=0.9)
    ax.plot(t[now:], y[now:], color=GRAY, lw=0.9, ls=":")
    ax.axvspan(now - 24, now, color=BLUE, alpha=0.15, lw=0)
    ax.text(now - 12, 1.55, "look-back", ha="center", color=BLUE)
    ax.scatter([now + 1], [y[now + 1]], color=RED, zorder=3)
    ax.annotate(
        "1. predict the next step\n2. see it, record the error\n"
        "3. learn from it, move on",
        xy=(now + 1, y[now + 1]),
        xytext=(now - 60, -1.45),
        fontsize=9,
        va="top",
        arrowprops={"arrowstyle": "->", "color": RED},
    )
    ax.set_ylim(-3.4, 2.0)
    ax.set_xlim(0, 135)
    ax.set_title(
        "(c) A stream learned step by step (online): no task boundaries, task-free",
        loc="left",
        fontsize=10,
    )
    ax.set_xlabel("time step")
    save(fig, "settings")


def regimes_transfer() -> None:
    """The regimes series and the transfer matrices of the chunked run."""
    res = chunked_run(7)
    x, length, train_len = res["series"], res["length"], res["train_len"]
    fig = plt.figure(figsize=(10, 6.6))
    grid = fig.add_gridspec(2, 3, height_ratios=[1, 1.35])
    ax = fig.add_subplot(grid[0, :])
    for k, name in enumerate(res["order"]):
        s = k * length
        ax.axvspan(s, s + train_len, color=REGIME_COLORS[name], alpha=0.12, lw=0)
        ax.axvspan(
            s + train_len, s + length, color=REGIME_COLORS[name], alpha=0.35, lw=0
        )
        ax.text(s + length / 2, 7.2, f"period {k + 1}: regime {name}", ha="center")
    ax.plot(np.arange(x.size), x, color="black", lw=0.4)
    ax.set_ylim(-8, 8.8)
    ax.set_xlim(0, x.size)
    ax.set_xlabel("time step (light: training part; dark: held-out part)")
    ax.set_title("A series whose regime changes, and comes back", loc="left")

    titles = {
        "sequential": "Sequential fine-tuning",
        "replay": "Replay",
        "joint": "Joint training",
    }
    for i, m in enumerate(("sequential", "replay", "joint")):
        ax = fig.add_subplot(grid[1, i])
        mat = res[m]["matrix"]
        ax.imshow(np.log10(mat), cmap="Reds", vmin=-1.2, vmax=1.0)
        for r in range(4):
            for c in range(4):
                v = mat[r, c]
                ax.text(
                    c,
                    r,
                    f"{v:.2f}",
                    ha="center",
                    va="center",
                    fontsize=9,
                    color="white" if np.log10(v) > 0.2 else "black",
                )
        labels = [f"{k + 1}:{n}" for k, n in enumerate(res["order"])]
        ax.set_xticks(range(4), labels)
        ax.set_yticks(range(4), [f"after {k + 1}" for k in range(4)])
        ax.set_xlabel("tested on period")
        ax.set_title(f"{titles[m]}\nlast row mean {mat[3].mean():.2f}", fontsize=10)
        for side in ("top", "right"):
            ax.spines[side].set_visible(True)
    save(fig, "regimes-transfer")


def three_questions() -> None:
    """The chunked run scored three ways: the last period's held-out part (one final
    test block); each period's held-out part before training on it (test-then-train,
    prequential at the level of periods); the final model on every period (the mean
    of the transfer matrix's last row)."""
    res = chunked_run(7)
    methods = ("sequential", "replay", "joint")
    names = ("Sequential fine-tuning", "Replay", "Joint training")
    scores = {
        "Final test block\n(last period only)": [
            res[m]["matrix"][3, 3] for m in methods
        ],
        "Prequential\n(each period before\ntraining on it)": [
            res[m]["before"][1:].mean() for m in methods
        ],
        "Every period\n(transfer matrix,\nlast row)": [
            res[m]["matrix"][3].mean() for m in methods
        ],
    }
    fig, ax = plt.subplots(figsize=(9, 4.2))
    width = 0.26
    for i, (name, color) in enumerate(zip(names, (RED, BLUE, GREEN), strict=True)):
        vals = [v[i] for v in scores.values()]
        pos = np.arange(3) + (i - 1) * width
        ax.bar(pos, vals, width, color=color, label=name)
        for p_, v in zip(pos, vals, strict=True):
            ax.text(p_, v * 1.08, f"{v:.2f}", ha="center", fontsize=8.5)
    ax.set_yscale("log")
    ax.set_ylim(0.05, 12)
    ax.set_xticks(range(3), list(scores))
    ax.set_ylabel("mean squared error (log scale, lower is better)")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title(
        "Same three runs, scored three ways: the final block flips the ranking",
        loc="left",
    )
    save(fig, "three-questions")


def chunk_normalization() -> None:
    """Left: four chunks whose level and spread rise, scaled with the first chunk's
    mean and standard deviation; later chunks leave the range seen in training.
    Right: near a chunk boundary, windows of 24 steps cut with stride 1; the 23 that
    contain steps of both chunks are marked."""
    rng = np.random.default_rng(3)
    n = 300
    levels, spreads = [0.0, 2.0, 4.0, 6.0], [1.0, 1.5, 2.0, 2.5]
    x = np.concatenate(
        [lv + sp * rng.normal(0, 1, n) for lv, sp in zip(levels, spreads, strict=True)]
    )
    mu, sd = x[:n].mean(), x[:n].std()
    z = (x - mu) / sd
    fig, axes = plt.subplots(
        1, 2, figsize=(10.5, 3.8), gridspec_kw={"width_ratios": [1.4, 1]}
    )
    ax = axes[0]
    ax.axhspan(-3, 3, color=GRAY, alpha=0.15, lw=0)
    ax.plot(np.arange(z.size), z, color="black", lw=0.4)
    for k in range(4):
        seg = z[k * n : (k + 1) * n]
        out = np.mean(np.abs(seg) > 3) * 100
        mean = round(float(seg.mean()), 1) + 0.0  # + 0.0 turns -0.0 into 0.0
        ax.hlines(seg.mean(), k * n, (k + 1) * n, color=RED, lw=2)
        ax.text(
            k * n + n / 2,
            15.5,
            f"chunk {k + 1}\nmean {mean:.1f}\n{out:.0f}% beyond ±3",
            ha="center",
            fontsize=8.5,
        )
        if k:
            ax.axvline(k * n, color=GRAY, lw=0.8, ls="--")
    ax.set_ylim(-5, 20)
    ax.set_xlabel("time step")
    ax.set_ylabel("value scaled with chunk 1's statistics")
    ax.set_title("Statistics fixed on the first chunk", loc="left")

    ax = axes[1]
    w, b = 24, 40
    t = np.arange(80)
    y = np.where(t < b, 0.0, 3.0) + np.sin(2 * np.pi * t / 12) * 0.6
    ax.plot(t, y, color="black", lw=1)
    ax.axvline(b, color=GRAY, ls="--", lw=0.8)
    ax.text(b - 1, 4.9, "chunk k | chunk k+1", ha="center", fontsize=9)
    starts = range(b - w - 3, b + 3)
    for i, s in enumerate(starts):
        crosses = s < b < s + w
        ax.hlines(-1.4 - 0.16 * i, s, s + w - 1, color=RED if crosses else BLUE, lw=1.6)
    ax.set_ylim(-6.6, 5.6)
    ax.set_yticks([])
    ax.set_xlabel("time step")
    ax.set_title("Windows near a boundary (red: they cross it)", loc="left")
    save(fig, "chunk-normalization")


def report_numbers() -> None:
    """Print the numbers of the chunked run that the doc quotes."""
    res = chunked_run(7)
    np.set_printoptions(precision=3, suppress=True)
    for m in ("sequential", "replay", "joint"):
        print(m)
        print(res[m]["matrix"])
        print("before", res[m]["before"], "prequential", res[m]["before"][1:].mean())
        print("last row mean", res[m]["matrix"][3].mean())


if __name__ == "__main__":
    settings()
    regimes_transfer()
    three_questions()
    chunk_normalization()
    report_numbers()
