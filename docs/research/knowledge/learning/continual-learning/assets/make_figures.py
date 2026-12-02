"""Draw the figures of the continual-learning docs, in the folder above, into this one.

usage (from the repository root; matplotlib runs in a temporary uv environment, so it
is not a project dependency):
    uv run --no-project --with matplotlib==3.10.7 --with numpy python \
        docs/research/knowledge/learning/continual-learning/assets/make_figures.py

The synthetic figures are illustrative: made from simple formulas or small toy models,
each with its own fixed random seed, so the same command always draws the same picture
and adding a figure never changes the others. The figures with published numbers copy
them from the sources cited next to each. The PNGs are committed next to this file;
rerun it after changing a figure, and commit both.

To add a figure: write one function that ends with save(fig, "<name>"), give it its
own np.random.default_rng(<seed>) if it draws random numbers, call it at the bottom,
and add its line to README.md.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent
BLUE, ORANGE, GREEN, RED, PURPLE, GRAY = (
    "#1f77b4",
    "#ff7f0e",
    "#2ca02c",
    "#d62728",
    "#9467bd",
    "#7f7f7f",
)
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


# --- Shared toy models -------------------------------------------------------------


def sigmoid(z: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-z))


class TinyMLP:
    """A two-input network with one hidden layer of tanh units and one sigmoid
    output, trained by plain minibatch gradient descent on the cross-entropy loss."""

    def __init__(self, rng: np.random.Generator, hidden: int = 16) -> None:
        self.W1 = rng.normal(0, 0.5, (2, hidden))
        self.b1 = np.zeros(hidden)
        self.w2 = rng.normal(0, 0.5, hidden)
        self.b2 = 0.0

    def forward(self, X: np.ndarray):
        H = np.tanh(X @ self.W1 + self.b1)
        return H, sigmoid(H @ self.w2 + self.b2)

    def step(self, X: np.ndarray, y: np.ndarray, lr: float) -> None:
        H, out = self.forward(X)
        d = (out - y) / len(y)
        dH = np.outer(d, self.w2) * (1 - H**2)
        self.w2 -= lr * (H.T @ d)
        self.b2 -= lr * d.sum()
        self.W1 -= lr * (X.T @ dH)
        self.b1 -= lr * dH.sum(0)

    def accuracy(self, X: np.ndarray, y: np.ndarray) -> float:
        return float(((self.forward(X)[1] > 0.5) == y).mean())


def two_rule_task(rng: np.random.Generator, n: int, height: float, flip: bool):
    """Points spread left to right at a given height. The label says whether a
    point is right of the middle (flip=False) or left of it (flip=True)."""
    x1 = rng.uniform(-3, 3, n)
    x2 = rng.normal(height, 0.5, n)
    y = (x1 > 0).astype(float)
    return np.stack([x1, x2], 1), (1 - y if flip else y)


# --- continual-learning.md -----------------------------------------------------------


def cl_scenarios() -> None:
    """Published numbers: average test accuracy on split MNIST in the three
    scenarios, for the lower bound, one regularization method, one replay method
    and the upper bound (van de Ven and Tolias, arXiv:1904.07734, Table 4)."""
    scenarios = ["task-incremental", "domain-incremental", "class-incremental"]
    rows = [
        (
            "no protection: fine-tuning in sequence (lower bound)",
            RED,
            [87.19, 59.21, 19.90],
        ),
        ("regularization: EWC", ORANGE, [98.64, 63.95, 20.01]),
        ("replay: generated data, with distillation", GREEN, [99.61, 96.83, 91.79]),
        (
            "joint training on all tasks so far (upper bound)",
            BLUE,
            [99.66, 98.42, 97.94],
        ),
    ]
    x = np.arange(len(scenarios))
    width = 0.2
    fig, ax = plt.subplots(figsize=(10, 4.4))
    for k, (label, color, values) in enumerate(rows):
        bars = ax.bar(x + (k - 1.5) * width, values, width, color=color, label=label)
        for bar in bars:
            h = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                h + 1,
                f"{h:.0f}",
                ha="center",
                fontsize=8,
            )
    ax.set(xticks=x, xticklabels=scenarios, ylim=(0, 118), ylabel="accuracy (%)")
    ax.set_yticks([0, 20, 40, 60, 80, 100])
    ax.legend(frameon=False, fontsize=8.5, loc="upper right", ncol=2)
    ax.set_title(
        "Same tasks, three scenarios: split MNIST (van de Ven and Tolias, Table 4)",
        loc="left",
        fontsize=10,
    )
    save(fig, "cl-scenarios")


# --- forgetting.md -----------------------------------------------------------------


def forgetting_toy() -> None:
    """A toy network learns task A (right = 1, upper band), then task B (left = 1,
    lower band). Trained in sequence, it forgets A within a few dozen steps; trained
    on both at once, it solves both. Left: test accuracy during training. Right: the
    decision regions after A, after B, and after joint training."""
    rng = np.random.default_rng(11)  # its own seed: the other figures don't change
    XA, yA = two_rule_task(rng, 400, 1.5, flip=False)
    XB, yB = two_rule_task(rng, 400, -1.5, flip=True)
    TA = two_rule_task(rng, 2000, 1.5, flip=False)
    TB = two_rule_task(rng, 2000, -1.5, flip=True)
    steps, lr, batch = 300, 0.02, 32

    net = TinyMLP(np.random.default_rng(12))
    log_step, log_a, log_b = [0], [net.accuracy(*TA)], [net.accuracy(*TB)]
    snapshots = {}
    for phase, (X, y) in enumerate([(XA, yA), (XB, yB)]):
        for s in range(steps):
            idx = rng.integers(0, len(y), batch)
            net.step(X[idx], y[idx], lr)
            log_step.append(phase * steps + s + 1)
            log_a.append(net.accuracy(*TA))
            log_b.append(net.accuracy(*TB))
        snapshots[phase] = (
            net.W1.copy(),
            net.b1.copy(),
            net.w2.copy(),
            float(net.b2),
        )

    joint = TinyMLP(np.random.default_rng(12))
    XJ, yJ = np.concatenate([XA, XB]), np.concatenate([yA, yB])
    for _ in range(2 * steps):
        idx = rng.integers(0, len(yJ), batch)
        joint.step(XJ[idx], yJ[idx], lr)
    joint_a, joint_b = joint.accuracy(*TA), joint.accuracy(*TB)

    fig = plt.figure(figsize=(12, 4.3))
    grid = fig.add_gridspec(1, 4, width_ratios=[1.7, 1, 1, 1])
    ax = fig.add_subplot(grid[0])
    ax.axvspan(0, steps, color=BLUE, alpha=0.06)
    ax.axvspan(steps, 2 * steps, color=ORANGE, alpha=0.06)
    ax.plot(log_step, 100 * np.array(log_a), color=BLUE, lw=2, label="test on task A")
    ax.plot(log_step, 100 * np.array(log_b), color=ORANGE, lw=2, label="test on task B")
    ax.axhline(100 * joint_a, color=BLUE, ls=":", lw=1.2)
    ax.axhline(100 * joint_b, color=ORANGE, ls=":", lw=1.2)
    ax.text(
        2 * steps - 5,
        64,
        f"dotted: joint training on A and B\nreaches A {100 * joint_a:.0f}%, "
        f"B {100 * joint_b:.0f}%",
        ha="right",
        fontsize=8.5,
        color=GRAY,
    )
    ax.axhline(50, color=GRAY, lw=0.8, ls="--")
    ax.text(2 * steps - 5, 52, "chance", ha="right", fontsize=8, color=GRAY)
    ax.text(steps / 2, 104, "training on A", ha="center", fontsize=9, color=BLUE)
    ax.text(1.5 * steps, 104, "training on B", ha="center", fontsize=9, color=ORANGE)
    ax.set(xlabel="training step", ylabel="test accuracy (%)", ylim=(-5, 112))
    ax.legend(frameon=False, fontsize=8.5, loc="upper left", bbox_to_anchor=(0.02, 0.8))
    ax.set_title("Accuracy during training", loc="left", fontsize=10)

    g1, g2 = np.meshgrid(np.linspace(-3.5, 3.5, 200), np.linspace(-3.2, 3.2, 200))
    G = np.stack([g1.ravel(), g2.ravel()], 1)
    panels = [
        ("after A", snapshots[0]),
        ("after A, then B", snapshots[1]),
        (
            "joint (A and B mixed)",
            (joint.W1, joint.b1, joint.w2, joint.b2),
        ),
    ]
    for k, (title, (W1, b1, w2, b2)) in enumerate(panels):
        ax = fig.add_subplot(grid[k + 1])
        prob = sigmoid(np.tanh(G @ W1 + b1) @ w2 + b2).reshape(g1.shape)
        ax.contourf(
            g1, g2, prob > 0.5, levels=[-0.5, 0.5, 1.5], colors=[LIGHT, "#c6dbef"]
        )
        for X, y, marker in [(XA, yA, "o"), (XB, yB, "s")]:
            sub = slice(0, 60)
            ax.scatter(
                X[sub, 0],
                X[sub, 1],
                c=[GREEN if v else PURPLE for v in y[sub]],
                s=10,
                marker=marker,
                lw=0,
            )
        ax.text(-3.3, 2.6, "task A", fontsize=8)
        ax.text(-3.3, -2.9, "task B", fontsize=8)
        ax.set(xticks=[], yticks=[], xlim=(-3.5, 3.5), ylim=(-3.2, 3.2))
        ax.set_title(title, loc="left", fontsize=10)
    fig.text(
        0.66,
        -0.02,
        "points: green = label 1, purple = label 0;  "
        "shading: blue = the network answers 1, gray = it answers 0",
        ha="center",
        fontsize=8.5,
        color=GRAY,
    )
    save(fig, "forgetting-toy")


# --- plasticity.md -----------------------------------------------------------------


def plasticity_tradeoff() -> None:
    """A linear classifier learns task A (label = sign of x1), then task B (label =
    sign of x2) with a penalty lam/2 * |w - w_A|^2 that pulls it back towards the
    weights it had after A. Sweeping lam trades accuracy on A against accuracy on B."""
    rng = np.random.default_rng(21)  # its own seed: the other figures don't change

    def task(n, k):
        X = rng.normal(0, 1, (n, 2))
        return X, (X[:, k] > 0).astype(float)

    def train(w, X, y, lam=0.0, anchor=None, steps=3000):
        w = w.copy()
        lr = 0.5 / max(1.0, lam)
        for _ in range(steps):
            g = X.T @ (sigmoid(X @ w) - y) / len(y)
            if anchor is not None:
                g = g + lam * (w - anchor)
            w -= lr * g
        return w

    def acc(w, X, y):
        return float((((X @ w) > 0) == y).mean())

    XA, yA = task(500, 0)
    XB, yB = task(500, 1)
    TA, TB = task(4000, 0), task(4000, 1)
    wA = train(np.zeros(2), XA, yA)
    lams = np.concatenate([[0.0], np.logspace(-3, 2, 26)])
    old, new = [], []
    for lam in lams:
        w = train(wA, XB, yB, lam, wA)
        old.append(100 * acc(w, *TA))
        new.append(100 * acc(w, *TB))
    wJ = train(np.zeros(2), np.concatenate([XA, XB]), np.concatenate([yA, yB]))
    joint = (100 * acc(wJ, *TA), 100 * acc(wJ, *TB))

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1.4, 1]}
    )
    xs = np.where(lams == 0, 3e-4, lams)
    ax1.plot(xs, old, "o-", color=BLUE, ms=3.5, lw=2, label="old task A (stability)")
    ax1.plot(xs, new, "o-", color=ORANGE, ms=3.5, lw=2, label="new task B (plasticity)")
    ax1.set_xscale("log")
    ax1.set_xticks([3e-4, 1e-3, 1e-2, 1e-1, 1, 10, 100])
    ax1.set_xticklabels(["0", "0.001", "0.01", "0.1", "1", "10", "100"])
    ax1.axhline(50, color=GRAY, lw=0.8, ls="--")
    ax1.text(30, 46, "chance", fontsize=8, color=GRAY)
    ax1.set(
        xlabel="strength of the pull back to the old weights",
        ylabel="test accuracy after learning B (%)",
        ylim=(40, 105),
    )
    ax1.legend(frameon=False, fontsize=8.5, loc="center right")
    ax1.set_title("One knob, two goals", loc="left", fontsize=10)

    ax2.plot(new, old, "o-", color=PURPLE, ms=3.5, lw=1.5)
    ax2.annotate(
        "no pull:\nlearns B, forgets A",
        (new[0], old[0]),
        xytext=(66, 43),
        fontsize=8.5,
        arrowprops={"arrowstyle": "-", "color": GRAY},
    )
    ax2.annotate(
        "strong pull:\nkeeps A, can't learn B",
        (new[-1], old[-1]),
        xytext=(60, 97),
        fontsize=8.5,
        arrowprops={"arrowstyle": "-", "color": GRAY},
    )
    ax2.plot(*joint[::-1], "*", color=BLUE, ms=13)
    ax2.annotate(
        f"joint training\n(A {joint[0]:.0f}%, B {joint[1]:.0f}%)",
        joint[::-1],
        xytext=(joint[1] + 5, joint[0] + 6),
        fontsize=8.5,
        color=BLUE,
    )
    ax2.set(
        xlabel="accuracy on new task B (%)",
        ylabel="accuracy on old task A (%)",
        xlim=(40, 105),
        ylim=(40, 105),
    )
    ax2.set_title("The trade-off curve", loc="left", fontsize=10)
    save(fig, "plasticity-tradeoff")


def plasticity_gap() -> None:
    """Published numbers on 10-Split CIFAR-100 (li2025became, Tables 1 and 11):
    plain fine-tuning in sequence, a stable method (gradient projection, GPM), and
    the multi-task upper bound."""
    methods = [
        "fine-tuning\nin sequence",
        "stable method\n(GPM)",
        "multi-task\n(upper bound)",
    ]
    acc = [57.98, 71.81, 79.52]
    bwt = [-20.19, -0.11, None]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.9))
    bars = ax1.bar(methods, acc, color=[RED, GREEN, BLUE], width=0.6)
    for bar in bars:
        h = bar.get_height()
        ax1.text(
            bar.get_x() + bar.get_width() / 2, h + 1, f"{h}", ha="center", fontsize=9
        )
    ax1.hlines(71.81, 1.3, 2.3, color=GRAY, lw=0.8, ls="--")
    ax1.annotate(
        "",
        xy=(1.5, 79.52),
        xytext=(1.5, 71.81),
        arrowprops={"arrowstyle": "<->", "color": "black"},
    )
    ax1.text(1.5, 84, "7.71 points,\nnot forgetting", ha="center", fontsize=8.5)
    ax1.set(ylim=(0, 95), ylabel="average accuracy, ACC (%)")
    ax1.set_title("Accuracy at the end", loc="left", fontsize=10)

    shown = [b for b in bwt if b is not None]
    bars = ax2.bar(methods[:2], shown, color=[RED, GREEN], width=0.5)
    for bar, v in zip(bars, shown, strict=True):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            v - 1.6 if v < -1 else 0.6,
            f"{v}",
            ha="center",
            fontsize=9,
        )
    ax2.axhline(0, color="black", lw=0.8)
    ax2.set(ylim=(-24, 4), ylabel="backward transfer, BWT (points)")
    ax2.set_title("Forgetting (more negative = more)", loc="left", fontsize=10)
    fig.suptitle(
        "10-Split CIFAR-100 (li2025became, Tables 1 and 11)",
        x=0.01,
        ha="left",
        fontsize=9,
        color=GRAY,
    )
    save(fig, "plasticity-gap")


# --- transfer-matrix.md --------------------------------------------------------------

# A made-up accuracy matrix (%) for four tasks: row i = after learning task i,
# column j = test accuracy on task j. Values placed by hand for the worked example.
EXAMPLE_R = np.array(
    [
        [90, 40, 31, 33],
        [81, 88, 46, 38],
        [73, 80, 91, 49],
        [66, 76, 85, 89],
    ]
)
EXAMPLE_B = np.array([25, 25, 25, 25])  # accuracy of the untrained model (chance)


def transfer_matrix() -> None:
    """Heatmap of the example matrix, with the three regions marked: the diagonal
    (just learned), below it (remembered or forgotten), above it (not yet learned)."""
    R = EXAMPLE_R
    T = len(R)
    fig, ax = plt.subplots(figsize=(7.4, 5.6))
    im = ax.imshow(R, cmap="Blues", vmin=0, vmax=100)
    for i in range(T):
        for j in range(T):
            ax.text(
                j,
                i,
                f"{R[i, j]}",
                ha="center",
                va="center",
                fontsize=12,
                color="white" if R[i, j] > 60 else "black",
                fontweight="bold" if i == j else "normal",
            )
    for i in range(T):
        ax.add_patch(
            plt.Rectangle((i - 0.5, i - 0.5), 1, 1, fill=False, ec=ORANGE, lw=2.5)
        )
    for i in range(1, T):
        ax.add_patch(
            plt.Rectangle((i - 0.5, i - 1.5), 1, 1, fill=False, ec=GREEN, lw=2, ls="--")
        )
    ax.add_patch(
        plt.Rectangle((-0.5, 3 - 0.5), 3, 1, fill=False, ec=RED, lw=2.5, ls=":")
    )
    ax.set_xticks(range(T), [f"task {j + 1}" for j in range(T)])
    ax.set_yticks(range(T), [f"after task {i + 1}" for i in range(T)])
    ax.xaxis.set_ticks_position("top")
    ax.set_xlabel("tested on", labelpad=8)
    ax.xaxis.set_label_position("top")
    ax.set_ylabel("model")
    for side in ("top", "right"):
        ax.spines[side].set_visible(True)
    cbar = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.03)
    cbar.set_label("test accuracy (%)")
    ax.text(
        -0.5,
        T + 0.05,
        "orange: diagonal, each task just after learning it\n"
        "green dashed: each task one step before learning it (forward transfer)\n"
        "red dotted: last row, the final model (average accuracy, backward transfer)",
        fontsize=8.5,
        va="top",
    )
    save(fig, "transfer-matrix")


def transfer_curves() -> None:
    """The same matrix read column by column: each task's accuracy over time,
    dotted before the task is learned, solid after; and the average accuracy
    over the tasks seen so far."""
    R = EXAMPLE_R
    T = len(R)
    colors = [BLUE, ORANGE, GREEN, PURPLE]
    steps = np.arange(1, T + 1)
    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    for j in range(T):
        ax.plot(steps[: j + 1], R[: j + 1, j], ":", color=colors[j], lw=1.5)
        ax.plot(steps[j:], R[j:, j], "o-", color=colors[j], lw=2, label=f"task {j + 1}")
    seen = [R[k, : k + 1].mean() for k in range(T)]
    ax.plot(
        steps, seen, "s--", color="black", lw=1.2, ms=5, label="average of tasks so far"
    )
    for k, v in enumerate(seen):
        ax.text(steps[k] + 0.06, v + 1.5, f"{v:.1f}", fontsize=8)
    ax.axhline(EXAMPLE_B[0], color=GRAY, lw=0.8, ls="--")
    ax.text(
        1.02, EXAMPLE_B[0] + 1.5, "untrained model (chance)", fontsize=8, color=GRAY
    )
    ax.set(
        xticks=steps,
        xticklabels=[f"after task {k}" for k in steps],
        ylabel="test accuracy (%)",
        ylim=(15, 100),
    )
    ax.legend(frameon=False, fontsize=8.5, loc="lower right", ncol=2)
    ax.set_title(
        "Each column of the matrix as a curve: dotted before the task is learned,"
        " solid after",
        loc="left",
        fontsize=10,
    )
    save(fig, "transfer-curves")


# --- headroom.md -------------------------------------------------------------------


def headroom_example() -> None:
    """Published numbers: linear-probe accuracy after the 4th chunk, supervised
    training on ImageNet-100 (Hess et al., arXiv:2608.18803, Table 2), read as
    shares of the gap between fine-tuning in sequence and joint training."""
    lower, upper = 78.27, 83.68
    rows = [
        ("fine-tuning in sequence (lower)", lower, RED),
        ("replay, 3% of each chunk", 79.41, ORANGE),
        ("distillation (LwF)", 79.93, PURPLE),
        ("replay, 15% of each chunk", 80.55, ORANGE),
        ("replay, 30% of each chunk", 81.27, ORANGE),
        ("joint training (upper)", upper, BLUE),
    ]
    fig, ax = plt.subplots(figsize=(10, 4.2))
    y = np.arange(len(rows))[::-1]
    for yi, (_label, value, color) in zip(y, rows, strict=True):
        ax.barh(yi, value - 76, left=76, color=color, height=0.6)
        share = (value - lower) / (upper - lower)
        ax.text(
            value + 0.08,
            yi,
            f"{value:.2f}   closes {100 * share:.0f}% of the gap",
            va="center",
            fontsize=8.5,
        )
    ax.axvline(lower, color=RED, lw=0.8, ls="--")
    ax.axvline(upper, color=BLUE, lw=0.8, ls="--")
    ax.annotate(
        "",
        xy=(upper, len(rows) - 0.35),
        xytext=(lower, len(rows) - 0.35),
        arrowprops={"arrowstyle": "<->", "color": "black"},
    )
    ax.text(
        (lower + upper) / 2,
        len(rows) - 0.2,
        f"headroom: {upper - lower:.2f} points",
        ha="center",
        fontsize=9,
    )
    ax.set_yticks(y, [r[0] for r in rows])
    ax.set(xlim=(76, 87.5), ylim=(-0.6, len(rows) + 0.2), xlabel="accuracy (%)")
    ax.set_title(
        "ImageNet-100, after 4 chunks (Hess et al., Table 2)", loc="left", fontsize=10
    )
    save(fig, "headroom-example")


def headroom_noise() -> None:
    """Simulation: the same two strategies, closing 40% and 60% of the gap, with
    the same seed-to-seed noise (standard deviation 0.5 points), under a wide
    headroom (20 points) and a narrow one (1.5 points). Each dot is one seed's
    share of the gap closed."""
    rng = np.random.default_rng(41)  # its own seed: the other figures don't change
    sd, seeds = 0.5, 10
    cases = [
        ("wide headroom: 60 to 80", 60.0, 80.0),
        ("narrow headroom: 78.5 to 80", 78.5, 80.0),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for ax, (title, low, up) in zip(axes, cases, strict=True):
        lows = low + rng.normal(0, sd, seeds)
        ups = up + rng.normal(0, sd, seeds)
        for k, (_name, true_share, color) in enumerate(
            [("strategy A", 0.4, ORANGE), ("strategy B", 0.6, GREEN)]
        ):
            scores = low + true_share * (up - low) + rng.normal(0, sd, seeds)
            shares = 100 * (scores - lows) / (ups - lows)
            xs = k + rng.uniform(-0.12, 0.12, seeds)
            ax.scatter(xs, shares, color=color, s=22, zorder=3)
            ax.hlines(shares.mean(), k - 0.25, k + 0.25, color="black", lw=1.5)
            ax.text(
                k + 0.28,
                shares.mean(),
                f"mean {shares.mean():.0f}%\nSD {shares.std(ddof=1):.0f}%",
                va="center",
                fontsize=8,
            )
            ax.axhline(100 * true_share, color=color, lw=0.8, ls=":")
        ax.axhline(0, color=GRAY, lw=0.8)
        ax.axhline(100, color=GRAY, lw=0.8)
        ax.set_xticks([0, 1], ["strategy A\n(true 40%)", "strategy B\n(true 60%)"])
        ax.set_xlim(-0.5, 1.9)
        ax.set_title(title, loc="left", fontsize=10)
    axes[0].set_ylabel("share of the gap closed, per seed (%)")
    fig.suptitle(
        "Same strategies, same noise (SD 0.5 points), 10 seeds each",
        x=0.01,
        ha="left",
        fontsize=9,
        color=GRAY,
    )
    save(fig, "headroom-noise")


# --- co-observation.md ---------------------------------------------------------------


def coobservation_gaps() -> None:
    """Published numbers: linear-probe accuracy after the 4th chunk (Hess et al.,
    arXiv:2608.18803, Tables 1-4), split into the gaps the paper attributes to
    forgetting (ensemble - naive), co-observation (incremental joint - ensemble)
    and loss of plasticity (joint - incremental joint)."""
    settings = [
        ("supervised, CIFAR-100", 64.64, 70.39, 74.29, 75.18),
        ("supervised, ImageNet-100", 78.27, 80.55, 82.75, 83.68),
        ("self-supervised (Barlow Twins),\nImageNet-100", 69.25, 71.25, 73.50, 76.42),
        ("self-supervised (I-JEPA),\nImageNet-100", 53.83, 59.82, 62.64, 69.35),
    ]
    fig, ax = plt.subplots(figsize=(10.5, 4.4))
    y = np.arange(len(settings))[::-1]
    parts = [("forgetting", RED), ("co-observation", PURPLE), ("plasticity", ORANGE)]
    for yi, (_name, naive, ens, inc, joint) in zip(y, settings, strict=True):
        edges = [naive, ens, inc, joint]
        for k, (part, color) in enumerate(parts):
            width = edges[k + 1] - edges[k]
            ax.barh(
                yi,
                width,
                left=edges[k],
                color=color,
                height=0.55,
                label=part if yi == y[0] else None,
            )
            ax.text(
                edges[k] + width / 2,
                yi,
                f"{width:.1f}",
                ha="center",
                va="center",
                fontsize=8.5,
                color="white",
                fontweight="bold",
            )
        ax.text(naive - 0.4, yi, f"{naive:.1f}", ha="right", va="center", fontsize=8.5)
        ax.text(joint + 0.4, yi, f"{joint:.1f}", ha="left", va="center", fontsize=8.5)
    ax.set_yticks(y, [s[0] for s in settings])
    ax.set(xlim=(50, 87), xlabel="linear-probe accuracy after 4 chunks (%)")
    ax.legend(
        title="gap closed by removing…",
        title_fontsize=8.5,
        frameon=False,
        fontsize=8.5,
        loc="upper left",
    )
    ax.set_title(
        "From fine-tuning in sequence (left end) to joint training (right end)"
        " (Hess et al., Tables 1-4)",
        loc="left",
        fontsize=10,
    )
    save(fig, "coobservation-gaps")


def coobservation_replay() -> None:
    """Published numbers: supervised ImageNet-100 after the 4th chunk (Hess et al.,
    arXiv:2608.18803, Table 2): replay buffers of three sizes and distillation,
    against the ensemble (no forgetting) and incremental joint training."""
    rows = [
        ("fine-tuning in sequence", 78.27, RED),
        ("replay, 3% of each chunk", 79.41, ORANGE),
        ("distillation (LwF)", 79.93, PURPLE),
        ("replay, 15% of each chunk", 80.55, ORANGE),
        ("replay, 30% of each chunk", 81.27, ORANGE),
    ]
    ensemble, incremental = 80.55, 82.75
    fig, ax = plt.subplots(figsize=(9.5, 3.8))
    y = np.arange(len(rows))[::-1]
    for yi, (_label, value, color) in zip(y, rows, strict=True):
        ax.barh(yi, value - 77, left=77, color=color, height=0.6)
        ax.text(value + 0.08, yi, f"{value:.2f}", va="center", fontsize=8.5)
    ax.axvline(ensemble, color=GREEN, lw=1.5, ls="--")
    ax.text(
        ensemble + 0.06,
        len(rows) - 0.35,
        f"ensemble\n(no forgetting)\n{ensemble}",
        ha="left",
        fontsize=8,
        color=GREEN,
    )
    ax.axvline(incremental, color=BLUE, lw=1.5, ls="--")
    ax.text(
        incremental + 0.06,
        len(rows) - 0.35,
        f"incremental joint\n(all data so far)\n{incremental}",
        ha="left",
        fontsize=8,
        color=BLUE,
    )
    ax.set_yticks(y, [r[0] for r in rows])
    ax.set(
        xlim=(77, 84), ylim=(-0.6, len(rows) + 0.6), xlabel="linear-probe accuracy (%)"
    )
    ax.set_title(
        "Only large replay passes the no-forgetting line (Hess et al., Table 2)",
        loc="left",
        fontsize=10,
    )
    save(fig, "coobservation-replay")


# --- Shared toy of the strategy docs -------------------------------------------------
# sequential-fine-tuning.md, replay.md and regularization.md use the same toy: four
# tasks on points of a plane, one shared hidden layer and one output (head) per task.


class MultiHeadMLP:
    """A two-input network with one shared hidden layer of tanh units and one sigmoid
    output (head) per task, trained by plain minibatch gradient descent on the
    cross-entropy loss. With train_shared=False only the task's head is updated."""

    def __init__(self, rng: np.random.Generator, tasks: int, hidden: int = 12) -> None:
        self.W1 = rng.normal(0, 0.5, (2, hidden))
        self.b1 = np.zeros(hidden)
        self.w2 = rng.normal(0, 0.5, (tasks, hidden))
        self.b2 = np.zeros(tasks)

    def forward(self, X: np.ndarray, k: int):
        H = np.tanh(X @ self.W1 + self.b1)
        return H, sigmoid(H @ self.w2[k] + self.b2[k])

    def step(self, X, y, k: int, lr: float, train_shared: bool = True) -> None:
        H, out = self.forward(X, k)
        d = (out - y) / len(y)
        dH = np.outer(d, self.w2[k]) * (1 - H**2)
        self.w2[k] -= lr * (H.T @ d)
        self.b2[k] -= lr * d.sum()
        if train_shared:
            self.W1 -= lr * (X.T @ dH)
            self.b1 -= lr * dH.sum(0)

    def accuracy(self, X: np.ndarray, y: np.ndarray, k: int) -> float:
        return float(((self.forward(X, k)[1] > 0.5) == y).mean())


N_TASKS = 4


def band_task(rng: np.random.Generator, n: int, k: int, shift: bool = False):
    """Task k: the label is 1 inside a band through the middle of a square, tilted by
    45k degrees. By default every task uses the same square, from -2 to 2; with
    shift=True each task has its own quarter of the plane, a square half as wide."""
    if shift:
        center = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)][k], dtype=float)
        X, half_width = rng.uniform(-1, 1, (n, 2)) + center, 0.45
    else:
        center, half_width = np.zeros(2), 0.9
        X = rng.uniform(-2, 2, (n, 2))
    a = np.deg2rad(45 * k)
    u = np.array([np.cos(a), np.sin(a)])
    return X, (np.abs((X - center) @ u) < half_width).astype(float)


def head_fisher(net: MultiHeadMLP, X: np.ndarray, k: int):
    """Diagonal Fisher information of the shared layer for task k, with the labels
    drawn from the model's own predictions: mean of p(1 - p) (d logit / d weight)^2."""
    H, p = net.forward(X, k)
    g = (1 - H**2) * net.w2[k]
    v = p * (1 - p)
    return np.einsum("n,ni,nj->ij", v, X**2, g**2) / len(X), (v[:, None] * g**2).mean(0)


def run_sequence(
    seed: int,
    lr: float = 0.1,
    steps: int = 1500,
    freeze: bool = False,
    buffer: int = 0,
    ewc: float = 0.0,
    lwf: float = 0.0,
    shift: bool = False,
    log_every: int = 0,
):
    """Train one MultiHeadMLP on the four tasks in order, 500 training points each,
    batches of 32. The first task always gets lr 0.1 and 1500 steps; lr and steps set
    the later ones. Options, one per strategy:
    - freeze: after the first task, train only the new task's head;
    - buffer: size of a replay memory filled by reservoir sampling, from which a
      second batch of 32 old points is replayed at every step, each on its own head;
    - ewc: strength of the EWC penalty on the shared layer, one per earlier task, with
      its diagonal Fisher information (applied as a proximal step, which is stable for
      any strength);
    - lwf: weight of the distillation loss that keeps each old head's outputs, on the
      new task's inputs, close to those recorded before training on the new task.
    Returns the transfer matrix R (row: after task i; column: tested on task j) and,
    with log_every > 0, the test accuracy of every task along training."""
    rng = np.random.default_rng(seed)
    train = [band_task(rng, 500, k, shift) for k in range(N_TASKS)]
    test = [band_task(rng, 2000, k, shift) for k in range(N_TASKS)]
    net = MultiHeadMLP(np.random.default_rng(seed + 7), N_TASKS)
    R = np.zeros((N_TASKS, N_TASKS))
    memory_x, memory_y, memory_k, seen = [], [], [], 0
    anchors, log = [], []
    for k in range(N_TASKS):
        X, y = train[k]
        task_lr, task_steps = (0.1, 1500) if k == 0 else (lr, steps)
        targets = {j: net.forward(X, j)[1] for j in range(k)} if lwf else {}
        for s in range(task_steps):
            idx = rng.integers(0, len(y), 32)
            net.step(X[idx], y[idx], k, task_lr, train_shared=not (freeze and k > 0))
            if memory_x:
                pick = rng.integers(0, len(memory_x), 32)
                ks = np.array(memory_k)[pick]
                for j in np.unique(ks):
                    rows = pick[ks == j]
                    net.step(
                        np.array(memory_x)[rows],
                        np.array(memory_y)[rows],
                        j,
                        task_lr * len(rows) / 32,
                    )
            for F_W1, F_b1, W1_old, b1_old in anchors:
                c = task_lr * ewc * F_W1
                net.W1 = (net.W1 + c * W1_old) / (1 + c)
                c = task_lr * ewc * F_b1
                net.b1 = (net.b1 + c * b1_old) / (1 + c)
            for j, t in targets.items():
                net.step(X[idx], t[idx], j, task_lr * lwf)
            if log_every and s % log_every == 0:
                log.append([net.accuracy(*test[j], j) for j in range(N_TASKS)])
        R[k] = [net.accuracy(*test[j], j) for j in range(N_TASKS)]
        if ewc:
            anchors.append((*head_fisher(net, X, k), net.W1.copy(), net.b1.copy()))
        if buffer:
            for i in range(len(y)):  # reservoir sampling (Algorithm R)
                seen += 1
                if len(memory_x) < buffer:
                    memory_x.append(X[i])
                    memory_y.append(y[i])
                    memory_k.append(k)
                else:
                    slot = rng.integers(0, seen)
                    if slot < buffer:
                        memory_x[slot], memory_y[slot], memory_k[slot] = X[i], y[i], k
    return R, np.array(log)


def run_joint(seed: int, steps: int = 1500, shift: bool = False) -> np.ndarray:
    """Joint training on the same four tasks: every step trains on a batch of 8 points
    of each task, for as many steps as the sequence takes in total."""
    rng = np.random.default_rng(seed)
    train = [band_task(rng, 500, k, shift) for k in range(N_TASKS)]
    test = [band_task(rng, 2000, k, shift) for k in range(N_TASKS)]
    net = MultiHeadMLP(np.random.default_rng(seed + 7), N_TASKS)
    for _ in range(steps * N_TASKS):
        for k in range(N_TASKS):
            idx = rng.integers(0, 500, 8)
            net.step(train[k][0][idx], train[k][1][idx], k, 0.1)
    return np.array([net.accuracy(*test[j], j) for j in range(N_TASKS)])


def bwt(R: np.ndarray) -> float:
    return float(np.mean([R[-1, i] - R[i, i] for i in range(len(R) - 1)]))


# --- sequential-fine-tuning.md -----------------------------------------------------


def seqft_toy() -> None:
    """The strategy toy trained by plain sequential fine-tuning, five seeds. Left: the
    test accuracy of each task along the sequence, against joint training. Right: the
    knobs applied after the first task (learning rate, number of steps, freezing the
    shared layer): how well each new task is learned against how much the old ones
    drop by the end (minus the backward transfer)."""
    seeds = range(5)  # seeds of run_sequence; this figure draws no other randomness
    logs = np.mean([run_sequence(s, log_every=25)[1] for s in seeds], 0)
    joint = np.mean([run_joint(s) for s in seeds], 0)
    knobs = [  # label, settings, color, label offset in points
        ("lr 0.003", dict(lr=0.003), ORANGE, (-8, 4)),
        ("lr 0.01", dict(lr=0.01), ORANGE, (-8, 4)),
        ("lr 0.03", dict(lr=0.03), ORANGE, (-8, 4)),
        ("plain: lr 0.1, 1500 steps", dict(), RED, (-8, 4)),
        ("50 steps", dict(steps=50), GREEN, (8, -10)),
        ("150 steps", dict(steps=150), GREEN, (8, -10)),
        ("500 steps", dict(steps=500), GREEN, (8, -10)),
        ("frozen shared layer", dict(freeze=True), PURPLE, (8, -4)),
    ]
    points = []
    for label, kw, color, offset in knobs:
        R = np.mean([run_sequence(s, **kw)[0] for s in seeds], 0)
        points.append(
            (
                f"{label} (ACC {100 * R[-1].mean():.0f})",
                100 * np.diag(R)[1:].mean(),
                -100 * bwt(R),
                color,
                offset,
            )
        )

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(12.5, 4.6), gridspec_kw={"width_ratios": [1.45, 1]}
    )
    x = np.arange(len(logs)) * 25
    colors = [BLUE, ORANGE, GREEN, PURPLE]
    for k in range(N_TASKS):
        ax1.axvspan(k * 1500, (k + 1) * 1500, color=colors[k], alpha=0.05)
        ax1.text(
            k * 1500 + 750, 103, f"training on task {k + 1}", ha="center", fontsize=8.5
        )
        start = k * len(logs) // N_TASKS
        ax1.plot(
            x[start:],
            100 * logs[start:, k],
            color=colors[k],
            lw=2,
            label=f"task {k + 1}",
        )
    ax1.axhline(100 * joint.mean(), color="black", ls=":", lw=1.2)
    ax1.text(
        5950,
        44,
        f"joint training: {100 * joint.mean():.0f}% on average",
        ha="right",
        fontsize=8.5,
    )
    ax1.set(
        xlabel="training step",
        ylabel="test accuracy (%)",
        ylim=(40, 108),
        xlim=(0, 6000),
    )
    ax1.legend(frameon=False, fontsize=8.5, loc="lower left", ncol=4)
    ax1.set_title("Each task, from when it is learned", loc="left", fontsize=10)

    for label, new, lost, color, offset in points:
        ax2.plot(new, lost, "o", color=color, ms=7)
        ax2.annotate(
            label,
            (new, lost),
            xytext=offset,
            textcoords="offset points",
            fontsize=8,
            ha="right" if offset[0] < 0 else "left",
        )
    ax2.set(
        xlabel="new tasks: accuracy just after learning each (%)",
        ylabel="forgetting: old tasks' average drop (points)",
        xlim=(42, 104),
        ylim=(-2, 31),
    )
    ax2.text(
        43,
        29,
        f"ACC: average accuracy at the end; joint training {100 * joint.mean():.0f}",
        fontsize=8,
        color=GRAY,
    )
    ax2.set_title("The knobs: learn less, forget less", loc="left", fontsize=10)
    save(fig, "seqft-toy")


def seqft_published() -> None:
    """Published numbers. Left: the "single" model of Lopez-Paz and Ranzato
    (arXiv:1706.08840, Table 3) on MNIST Rotations, trained in sequence or on
    shuffled data, for 1, 2 and 5 passes per task. Right: continual fine-tuning
    against one fine-tuned model per task (tang2025merging, Table 1)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.3))
    epochs = ["1 pass", "2 passes", "5 passes"]
    seq_acc, seq_bwt = [53, 49, 43], [-8, -25, -40]
    shuffled = [83, 87, 89]
    x = np.arange(3)
    ax1.bar(x - 0.2, shuffled, 0.38, color=BLUE, label="all tasks shuffled together")
    ax1.bar(x + 0.2, seq_acc, 0.38, color=RED, label="tasks in sequence")
    for xi, a, b, s in zip(x, seq_acc, seq_bwt, shuffled, strict=True):
        ax1.text(xi - 0.2, s + 1.5, f"{s}", ha="center", fontsize=8.5)
        ax1.text(xi + 0.2, a + 1.5, f"{a}\nBWT {b}", ha="center", fontsize=8.5)
    ax1.set(xticks=x, xticklabels=epochs, ylim=(0, 105), ylabel="average accuracy (%)")
    ax1.legend(frameon=False, fontsize=8.5, loc="upper left", ncol=2)
    ax1.set_title(
        "More training per task, more forgetting (Lopez-Paz and Ranzato, Table 3)",
        loc="left",
        fontsize=10,
    )

    tasks = [8, 14, 20]
    models = [
        ("ViT-B/32", [79.8, 67.4, 62.6], [90.4, 89.3, 89.8], BLUE),
        ("ViT-B/16", [82.9, 72.2, 68.2], [92.4, 91.3, 91.6], GREEN),
        ("ViT-L/14", [90.0, 70.9, 77.7], [94.3, 93.4, 93.5], PURPLE),
    ]
    for name, cont, sep, color in models:
        ax2.plot(tasks, sep, "--", color=color, lw=1.2, marker="s", ms=4)
        ax2.plot(tasks, cont, "-", color=color, lw=2, marker="o", ms=5, label=name)
        for t, v in zip(tasks, cont, strict=True):
            ax2.text(t + 0.3, v - 2.6, f"{v}", fontsize=8, color=color)
    ax2.text(8.2, 96.5, "dashed: one fine-tuned model per task", fontsize=8.5)
    ax2.text(
        8.2, 54, "solid: one model fine-tuned on the tasks in sequence", fontsize=8.5
    )
    ax2.set(
        xticks=tasks,
        xlabel="number of tasks",
        ylabel="average accuracy (%)",
        ylim=(50, 100),
        xlim=(7, 22),
    )
    ax2.legend(frameon=False, fontsize=8.5, loc="center", bbox_to_anchor=(0.7, 0.66))
    ax2.set_title(
        "Image tasks with CLIP models (tang2025merging, Table 1)",
        loc="left",
        fontsize=10,
    )
    save(fig, "seqft-published")


# --- replay.md -----------------------------------------------------------------------


def replay_buffer() -> None:
    """Left: what a memory of 200 points holds after each of five tasks of 500
    points, when it keeps the most recent points or uses reservoir sampling. Right:
    the strategy toy with replay from a reservoir memory of growing size, five seeds:
    average accuracy and backward transfer (BWT) at the end, against joint
    training."""
    rng = np.random.default_rng(61)  # its own seed: the other figures don't change
    size, per_task, tasks = 200, 500, 5
    reservoir, seen, shares = [], 0, []
    for k in range(tasks):
        for _ in range(per_task):
            seen += 1
            if len(reservoir) < size:
                reservoir.append(k)
            else:
                slot = rng.integers(0, seen)
                if slot < size:
                    reservoir[slot] = k
        shares.append(np.bincount(reservoir, minlength=tasks) / size)
    shares = 100 * np.array(shares)

    sizes = [0, 10, 25, 50, 100, 250, 500, 1500]
    seeds = range(5)
    acc, back = [], []
    for m in sizes:
        Rs = [run_sequence(s, buffer=m)[0] for s in seeds]
        acc.append(100 * np.mean([R[-1].mean() for R in Rs]))
        back.append(100 * np.mean([bwt(R) for R in Rs]))
    joint = 100 * np.mean([run_joint(s).mean() for s in seeds])

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(12.5, 4.4), gridspec_kw={"width_ratios": [1, 1.25]}
    )
    colors = [BLUE, ORANGE, GREEN, PURPLE, RED]
    after = np.arange(1, tasks + 1)
    for side, offset in (("most recent", -0.2), ("reservoir", 0.2)):
        bottom = np.zeros(tasks)
        for k in range(tasks):
            if side == "most recent":
                part = np.where(after == k + 1, 100.0, 0.0)
            else:
                part = shares[:, k]
            ax1.bar(
                after + offset,
                part,
                0.36,
                bottom=bottom,
                color=colors[k],
                label=f"task {k + 1}" if side == "reservoir" else None,
                edgecolor="white",
                lw=0.5,
            )
            bottom += part
        for a in after:
            ax1.text(
                a + offset,
                102,
                "R" if side == "reservoir" else "M",
                ha="center",
                fontsize=8,
                color=GRAY,
            )
    ax1.set(
        xticks=after,
        xticklabels=[f"after\ntask {a}" for a in after],
        ylabel="share of the memory (%)",
        ylim=(0, 112),
    )
    ax1.legend(
        frameon=False,
        fontsize=8,
        loc="upper center",
        ncol=5,
        bbox_to_anchor=(0.5, -0.2),
    )
    ax1.set_title("Memory of 200: M most recent, R reservoir", loc="left", fontsize=10)

    xs = np.arange(len(sizes))
    ax2.plot(xs, acc, "o-", color=BLUE, lw=2)
    for xi, a, b in zip(xs, acc, back, strict=True):
        ax2.text(xi, a - 4.5, f"{a:.0f}\nBWT {round(b)}", ha="center", fontsize=8)
    ax2.axhline(joint, color="black", ls=":", lw=1.2)
    ax2.text(0, joint + 1, f"joint training {joint:.0f}%", fontsize=8.5)
    ax2.set(
        xticks=xs,
        xticklabels=[
            f"{m}\n({100 * m / 1500:.0f}%)" if m else "0\n(none)" for m in sizes
        ],
        xlabel="memory size, in points (share of the 1500 old points)",
        ylabel="average accuracy at the end (%)",
        ylim=(65, 103),
    )
    ax2.set_title(
        "Toy: the larger the memory, the less forgetting", loc="left", fontsize=10
    )
    save(fig, "replay-buffer")


def replay_published() -> None:
    """Published numbers. Left: average accuracy against the size of the memory on
    CIFAR-100 with 20 tasks, for GEM and iCaRL (Lopez-Paz and Ranzato,
    arXiv:1706.08840, Table 2). Right: final cumulative score on three DMLab tasks
    trained in a cycle, without and with replay (CLEAR), against separate and
    simultaneous training (Rolnick et al., arXiv:1811.11682, Figure 3)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.3))
    mem = [200, 1280, 2560, 5120]
    gem = [48.7, 57.9, 63.3, 65.4]
    icarl = [43.6, 49.4, 50.0, 50.8]
    ax1.plot(mem, gem, "o-", color=BLUE, lw=2, label="GEM")
    ax1.plot(mem, icarl, "s-", color=ORANGE, lw=2, label="iCaRL")
    for m, g, i in zip(mem, gem, icarl, strict=True):
        ax1.text(m, g + 1.2, f"{g}", ha="center", fontsize=8.5, color=BLUE)
        ax1.text(m, i - 3, f"{i}", ha="center", fontsize=8.5, color=ORANGE)
    ax1.set_xscale("log")
    ax1.set(
        xticks=mem,
        xticklabels=[str(m) for m in mem],
        xlabel="memory size (stored examples, all tasks)",
        ylabel="average accuracy (%)",
        ylim=(35, 72),
    )
    ax1.minorticks_off()
    ax1.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax1.set_title(
        "CIFAR-100, 20 tasks (Lopez-Paz and Ranzato, Table 2)", loc="left", fontsize=10
    )

    games = ["explore…", "rooms_collect…", "rooms_keys…"]
    rows = [
        ("separate networks", [29.24, 8.79, 19.91], GRAY),
        ("simultaneous", [32.35, 8.81, 20.56], BLUE),
        ("sequential, no replay", [17.99, 5.01, 10.87], RED),
        ("sequential, CLEAR", [31.40, 8.00, 18.13], GREEN),
        ("sequential, CLEAR, buffer 5M", [30.33, 8.00, 18.07], "#98df8a"),
    ]
    x = np.arange(len(games))
    width = 0.16
    for k, (label, values, color) in enumerate(rows):
        ax2.bar(x + (k - 2) * width, values, width, color=color, label=label)
    ax2.set(xticks=x, xticklabels=games, ylabel="final cumulative score", ylim=(0, 40))
    ax2.legend(frameon=False, fontsize=8, loc="upper right")
    ax2.set_title(
        "Three DMLab tasks in a cycle (Rolnick et al., Figure 3)",
        loc="left",
        fontsize=10,
    )
    save(fig, "replay-published")


# --- regularization.md ---------------------------------------------------------------


def regularization_ewc() -> None:
    """Logistic regression with two weights. Task A depends on weight 1 and hardly on
    weight 2 (its inputs barely vary along the second axis); task B depends mostly on
    weight 2. Starting from task A's solution, task B is learned by plain fine-tuning,
    with the same penalty on both weights (L2), or with the EWC penalty weighted by
    task A's Fisher information. Left: the losses and the three paths. Right: sweeping
    the penalty's strength, the extra loss on A against the extra loss on B."""
    rng = np.random.default_rng(71)  # its own seed: the other figures don't change
    n = 4000
    XA = rng.normal(0, 1, (n, 2)) * [1.5, 0.15]
    yA = (rng.random(n) < sigmoid(XA @ [3.0, 0.0])).astype(float)
    XB = rng.normal(0, 1, (n, 2))
    yB = (rng.random(n) < sigmoid(XB @ [0.0, 3.0])).astype(float)

    def loss(w, X, y):
        z = X @ w
        return float(np.mean(np.logaddexp(0, z) - y * z))

    def train(w, X, y, F=None, lam=0.0, steps=3000):
        w = w.copy()
        lr = 0.5 / max(1.0, lam * (F.max() if F is not None else 0.0))
        path = [w.copy()]
        for s in range(steps):
            g = X.T @ (sigmoid(X @ w) - y) / len(y)
            if F is not None:
                g = g + lam * F * (w - anchor)
            w -= lr * g
            if s % 10 == 0:
                path.append(w.copy())
        return w, np.array(path)

    anchor, _ = train(np.zeros(2), XA, yA, steps=5000)
    wB, _ = train(np.zeros(2), XB, yB, steps=5000)
    p = sigmoid(XA @ anchor)
    fisher = np.mean((p * (1 - p))[:, None] * XA**2, 0)
    base_a, base_b = loss(anchor, XA, yA), loss(wB, XB, yB)
    print(
        f"  task A at {anchor.round(2)}, Fisher {fisher.round(4)}; "
        f"task B at {wB.round(2)}"
    )

    runs = {
        "fine-tuning": train(anchor, XB, yB),
        "same penalty on both weights (L2), strength 1": train(
            anchor, XB, yB, np.ones(2), 1.0
        ),
        "EWC, strength 10": train(anchor, XB, yB, fisher, 10.0),
    }
    lams = np.logspace(-1, 3, 13)
    fronts = {}
    for name, F in (("L2", np.ones(2)), ("EWC", fisher)):
        fronts[name] = [
            (loss(w, XA, yA) - base_a, loss(w, XB, yB) - base_b)
            for w in (train(anchor, XB, yB, F, lam)[0] for lam in lams)
        ]
    ft_end = runs["fine-tuning"][0]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    g1, g2 = np.meshgrid(np.linspace(-1, 4, 120), np.linspace(-1, 4, 120))
    W = np.stack([g1.ravel(), g2.ravel()], 1)
    LA = np.array([loss(w, XA, yA) for w in W]).reshape(g1.shape) - base_a
    LB = np.array([loss(w, XB, yB) for w in W]).reshape(g1.shape) - base_b
    levels = [0.02, 0.1, 0.3, 0.6, 1.0]
    ca = ax1.contour(g1, g2, LA, levels=levels, colors=BLUE, linewidths=1)
    cb = ax1.contour(g1, g2, LB, levels=levels, colors=ORANGE, linewidths=1)
    ax1.clabel(ca, fontsize=7, fmt="%.2f")
    ax1.clabel(cb, fontsize=7, fmt="%.2f")
    for (name, (w, path)), color in zip(runs.items(), [RED, GRAY, GREEN], strict=True):
        ax1.plot(path[:, 0], path[:, 1], color=color, lw=2.2, label=name)
        ax1.plot(*w, "o", color=color, ms=6)
    ax1.plot(*anchor, "*", color=BLUE, ms=14)
    ax1.text(anchor[0] + 0.1, anchor[1] - 0.3, "after task A", color=BLUE, fontsize=9)
    ax1.plot(*wB, "*", color=ORANGE, ms=14)
    ax1.text(wB[0] - 0.9, wB[1] + 0.2, "best for task B", color=ORANGE, fontsize=9)
    ax1.set(xlabel="weight 1", ylabel="weight 2", xlim=(-1, 4), ylim=(-1, 4))
    ax1.set_aspect("equal")
    ax1.legend(frameon=False, fontsize=8, loc="lower right")
    ax1.set_title(
        "Extra loss over each task's best: A blue, B orange", loc="left", fontsize=10
    )

    for name, color in (("L2", GRAY), ("EWC", GREEN)):
        pts = np.array(fronts[name])
        ax2.plot(pts[:, 1], pts[:, 0], "o-", color=color, ms=4, lw=1.8, label=name)
    ax2.plot(
        loss(ft_end, XB, yB) - base_b,
        loss(ft_end, XA, yA) - base_a,
        "o",
        color=RED,
        ms=8,
        zorder=5,
    )
    ax2.annotate(
        "fine-tuning",
        (loss(ft_end, XB, yB) - base_b, loss(ft_end, XA, yA) - base_a),
        xytext=(8, -3),
        textcoords="offset points",
        fontsize=8.5,
        color=RED,
    )
    ax2.annotate(
        "strong penalty:\nB not learned",
        (fronts["L2"][-1][1], fronts["L2"][-1][0]),
        xytext=(-80, 30),
        textcoords="offset points",
        fontsize=8.5,
        arrowprops={"arrowstyle": "-", "color": GRAY},
    )
    ax2.set(
        xlabel="extra loss on new task B",
        ylabel="extra loss on old task A",
        xlim=(-0.05, 1.15),
        ylim=(-0.03, 0.6),
    )
    ax2.legend(
        frameon=False,
        fontsize=8.5,
        loc="upper right",
        title="penalty, strength 0.1 to 1000",
        title_fontsize=8.5,
    )
    ax2.set_title(
        "Lower left is better: EWC's curve is below L2's", loc="left", fontsize=10
    )
    save(fig, "regularization-ewc")


def regularization_toy() -> None:
    """The strategy toy, three seeds, with fine-tuning, EWC (strength 1) and LwF
    (distillation weight 1), against joint training: once with every task drawn from
    the same square, once with each task in its own quarter of the plane, so that the
    new task's inputs say little about the old tasks' inputs."""
    seeds = range(3)  # seeds of run_sequence and run_joint; nothing else is drawn
    methods = [
        ("fine-tuning", dict(), RED),
        ("EWC", dict(ewc=1.0), GREEN),
        ("LwF", dict(lwf=1.0), PURPLE),
    ]
    settings = [
        ("same inputs for every task", False),
        ("each task in its own region", True),
    ]
    acc, back, joint = {}, {}, {}
    for _, shift in settings:
        for name, kw, _ in methods:
            Rs = [run_sequence(s, shift=shift, **kw)[0] for s in seeds]
            acc[name, shift] = 100 * np.mean([R[-1].mean() for R in Rs])
            back[name, shift] = 100 * np.mean([bwt(R) for R in Rs])
        joint[shift] = 100 * np.mean([run_joint(s, shift=shift).mean() for s in seeds])

    fig, ax = plt.subplots(figsize=(10, 4.3))
    width = 0.2
    for g, (_title, shift) in enumerate(settings):
        for k, (name, _, color) in enumerate(methods):
            xk = g + (k - 1.5) * width
            ax.bar(
                xk, acc[name, shift], width, color=color, label=name if g == 0 else None
            )
            ax.text(
                xk,
                acc[name, shift] + 1,
                f"{acc[name, shift]:.0f}\nBWT {round(back[name, shift])}",
                ha="center",
                fontsize=8,
            )
        xj = g + 1.5 * width
        ax.bar(
            xj,
            joint[shift],
            width,
            color=BLUE,
            label="joint training" if g == 0 else None,
        )
        ax.text(xj, joint[shift] + 1, f"{joint[shift]:.0f}", ha="center", fontsize=8)
    ax.set_xticks([0, 1], [s[0] for s in settings])
    ax.set(ylabel="average accuracy at the end (%)", ylim=(40, 112))
    ax.legend(frameon=False, fontsize=8.5, loc="upper center", ncol=4)
    ax.set_title(
        "Toy, four tasks in sequence: distillation needs inputs that overlap",
        loc="left",
        fontsize=10,
    )
    save(fig, "regularization-toy")


# --- parameter-isolation.md ----------------------------------------------------------


def isolation_routing() -> None:
    """Left: published top-1 errors on three fine-grained image tasks added to one
    ImageNet-trained VGG-16 network (Mallya and Lazebnik, arXiv:1711.05769, Table 2).
    Right: a toy with two specialists, one per task, whose rules are opposite (task A:
    1 right of the middle; task B: 1 left of it), in two bands of the plane at a given
    distance. A router sends each test point to the specialist of the task whose
    training points are most likely to have produced it (one Gaussian per task, fitted
    on the height of the points); its accuracy is compared with an oracle that is told
    the task."""
    tasks = ["CUBS", "Stanford Cars", "Flowers"]
    rows = [
        (
            "only a new last layer per task (1 model, 562 MB)",
            [36.76, 56.42, 20.50],
            GRAY,
        ),
        ("LwF (1 model, 562 MB)", [30.42, 22.97, 15.21], PURPLE),
        ("PackNet (1 model with masks, 595 MB)", [24.95, 15.75, 9.75], GREEN),
        ("one network per task (4 models, 2,173 MB)", [22.57, 13.97, 8.65], BLUE),
    ]
    rng = np.random.default_rng(81)  # its own seed: the other figures don't change
    gaps = np.linspace(0, 4, 17)
    routed, oracle = [], []
    for gap in gaps:
        XA, yA = two_rule_task(rng, 400, gap / 2, flip=False)
        XB, yB = two_rule_task(rng, 400, -gap / 2, flip=True)
        TA, TB = (
            two_rule_task(rng, 2000, gap / 2, False),
            two_rule_task(rng, 2000, -gap / 2, True),
        )
        nets = []
        for X, y in ((XA, yA), (XB, yB)):
            net = TinyMLP(np.random.default_rng(82))
            for _ in range(600):
                idx = rng.integers(0, len(y), 32)
                net.step(X[idx], y[idx], 0.05)
            nets.append(net)
        stats = [(X[:, 1].mean(), X[:, 1].std()) for X in (XA, XB)]
        Xt = np.concatenate([TA[0], TB[0]])
        yt = np.concatenate([TA[1], TB[1]])
        true_task = np.repeat([0, 1], 2000)
        loglik = np.stack(
            [-np.log(s) - 0.5 * ((Xt[:, 1] - m) / s) ** 2 for m, s in stats], 1
        )
        route = loglik.argmax(1)
        preds = np.stack([n.forward(Xt)[1] > 0.5 for n in nets], 1)
        routed.append(100 * np.mean(preds[np.arange(len(yt)), route] == yt))
        oracle.append(100 * np.mean(preds[np.arange(len(yt)), true_task] == yt))

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13, 4.6), gridspec_kw={"width_ratios": [1.3, 1]}
    )
    x = np.arange(len(tasks))
    width = 0.2
    for k, (label, values, color) in enumerate(rows):
        bars = ax1.bar(x + (k - 1.5) * width, values, width, color=color, label=label)
        for bar, v in zip(bars, values, strict=True):
            ax1.text(
                bar.get_x() + bar.get_width() / 2,
                v + 0.8,
                f"{v:.0f}",
                ha="center",
                fontsize=8,
            )
    ax1.set(
        xticks=x,
        xticklabels=tasks,
        ylabel="top-1 error (%), lower is better",
        ylim=(0, 78),
    )
    ax1.legend(frameon=False, fontsize=8, loc="upper right")
    ax1.set_title(
        "Three tasks added to one network (Mallya and Lazebnik, Table 2)",
        loc="left",
        fontsize=10,
    )

    ax2.plot(gaps, oracle, "o-", color=BLUE, lw=2, ms=4, label="task given (oracle)")
    ax2.plot(
        gaps, routed, "s-", color=ORANGE, lw=2, ms=4, label="task guessed by a router"
    )
    ax2.axhline(50, color=GRAY, lw=0.8, ls="--")
    ax2.text(4, 51.5, "chance", ha="right", fontsize=8, color=GRAY)
    ax2.set(
        xlabel="distance between the two tasks' bands (spread of each: 0.5)",
        ylabel="test accuracy on both tasks (%)",
        ylim=(40, 104),
    )
    ax2.legend(frameon=False, fontsize=8.5, loc="lower right")
    ax2.set_title("Toy: two specialists with opposite rules", loc="left", fontsize=10)
    save(fig, "isolation-routing")


# --- interference.md -----------------------------------------------------------------


def interference_toy() -> None:
    """Three computations. Left: a quadratic loss for task A with curvature 1, its
    gradient (2, 1); one step of size 0.1 along task B's gradient, of the same length,
    at every angle to task A's: the change of task A's loss, exact and to first order.
    Middle: 300 pairs of random tasks on a small network at its random start; the
    cosine between the two tasks' gradients against the change of task A's loss after
    10 full-batch steps on task B. Right: the cost to task A of adding an update of
    length 2 at every angle to task A's own update (along weight 1), for a loss as
    curved in every direction and for one curved along weight 1 only."""
    gA = np.array([2.0, 1.0])
    eta = 0.1
    angles = np.linspace(0, 180, 181)
    base = np.arctan2(gA[1], gA[0])
    first, exact = [], []
    for a in np.deg2rad(angles):
        gB = np.linalg.norm(gA) * np.array([np.cos(base + a), np.sin(base + a)])
        step = -eta * gB
        first.append(gA @ step)
        exact.append(gA @ step + 0.5 * step @ step)

    rng = np.random.default_rng(91)  # its own seed: the other figures don't change
    X = rng.uniform(-2, 2, (1000, 2))

    def grad(net, y):
        H, out = net.forward(X)
        d = (out - y) / len(y)
        dH = np.outer(d, net.w2) * (1 - H**2)
        return np.concatenate([(X.T @ dH).ravel(), dH.sum(0), H.T @ d, [d.sum()]])

    def loss(net, y):
        out = np.clip(net.forward(X)[1], 1e-9, 1 - 1e-9)
        return float(-np.mean(y * np.log(out) + (1 - y) * np.log(1 - out)))

    def rule():
        a = rng.uniform(0, 2 * np.pi)
        u = np.array([np.cos(a), np.sin(a)])
        return ((X @ u) > rng.uniform(-0.5, 0.5)).astype(float)

    cosines, changes = [], []
    for t in range(300):
        net = TinyMLP(np.random.default_rng(1000 + t))
        yA, yB = rule(), rule()
        g1, g2 = grad(net, yA), grad(net, yB)
        cosines.append(g1 @ g2 / np.linalg.norm(g1) / np.linalg.norm(g2))
        before = loss(net, yA)
        for _ in range(10):
            net.step(X, yB, 0.1)
        changes.append(loss(net, yA) - before)
    cosines, changes = np.array(cosines), np.array(changes)
    agree = np.mean(np.sign(changes) == -np.sign(cosines))
    print(
        f"  correlation {np.corrcoef(cosines, changes)[0, 1]:.2f}, "
        f"sign agreement {100 * agree:.0f}%"
    )

    curvatures = {
        "curved in every direction": (1.0, 1.0),
        "curved along weight 1 only": (1.0, 0.05),
    }
    costs = {
        name: [
            0.5 * (h1 * (2 * np.cos(a)) ** 2 + h2 * (2 * np.sin(a)) ** 2)
            for a in np.deg2rad(angles)
        ]
        for name, (h1, h2) in curvatures.items()
    }

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.4))
    ax = axes[0]
    ax.axhline(0, color=GRAY, lw=0.8)
    ax.axvline(90, color=GRAY, lw=0.8, ls=":")
    ax.plot(angles, first, color=GRAY, lw=1.5, ls="--", label="first order: -0.1 gA·gB")
    ax.plot(angles, exact, color=PURPLE, lw=2, label="exact")
    ax.fill_between(angles, exact, 0, where=np.array(exact) < 0, color=GREEN, alpha=0.2)
    ax.fill_between(angles, exact, 0, where=np.array(exact) > 0, color=RED, alpha=0.2)
    ax.text(5, 0.12, "constructive:\nA improves", fontsize=8.5, color=GREEN)
    ax.text(105, -0.25, "destructive:\nA gets worse", fontsize=8.5, color=RED)
    ax.set(
        xlabel="angle between the two gradients (degrees)",
        ylabel="change of task A's loss",
        xticks=[0, 45, 90, 135, 180],
    )
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_title("One step on B, seen from A", loc="left", fontsize=10)

    ax = axes[1]
    ax.axhline(0, color=GRAY, lw=0.8)
    ax.axvline(0, color=GRAY, lw=0.8)
    ax.scatter(
        cosines, changes, s=12, color=np.where(changes < 0, GREEN, RED), alpha=0.7, lw=0
    )
    ax.set(
        xlabel="cosine between the gradients of A and B",
        ylabel="change of A's loss after 10 steps on B",
    )
    ax.set_title(
        f"300 task pairs, small network: sign right {100 * agree:.0f}%",
        loc="left",
        fontsize=10,
    )

    ax = axes[2]
    for (name, values), color in zip(costs.items(), [GRAY, BLUE], strict=True):
        ax.plot(angles, values, color=color, lw=2, label=name)
    ax.axvline(90, color=GRAY, lw=0.8, ls=":")
    ax.set(
        xlabel="angle between B's update and A's update (degrees)",
        ylabel="extra loss on A after adding B's update",
        xticks=[0, 45, 90, 135, 180],
        ylim=(-0.1, 2.6),
    )
    ax.legend(
        frameon=False,
        fontsize=8,
        loc="upper center",
        title="task A's loss is…",
        title_fontsize=8,
    )
    ax.set_title("Adding a finished update: curvature decides", loc="left", fontsize=10)
    save(fig, "interference-toy")


def interference_published() -> None:
    """Published numbers. Left: three DMLab tasks trained by separate networks,
    together, or in sequence (Rolnick et al., arXiv:1811.11682, Figure 3). Right:
    eight image task vectors added with all coefficients 1 or with the best
    coefficient, from ordinary fine-tuning, from fine-tuning a linearized model, and
    from the latter with a curvature penalty (TAK), against one fine-tuned model per
    task, for ViT-B/32 (porrello2026dataless, Table 1)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.3))
    games = ["explore…", "rooms_collect…", "rooms_keys…"]
    rows = [
        ("separate networks", [29.24, 8.79, 19.91], GRAY),
        ("one network, tasks together", [32.35, 8.81, 20.56], BLUE),
        ("one network, tasks in sequence", [17.99, 5.01, 10.87], RED),
    ]
    x = np.arange(len(games))
    width = 0.26
    for k, (label, values, color) in enumerate(rows):
        bars = ax1.bar(x + (k - 1) * width, values, width, color=color, label=label)
        for bar, v in zip(bars, values, strict=True):
            ax1.text(
                bar.get_x() + bar.get_width() / 2,
                v + 0.5,
                f"{v:.1f}",
                ha="center",
                fontsize=7.5,
            )
    ax1.set(xticks=x, xticklabels=games, ylabel="final cumulative score", ylim=(0, 40))
    ax1.legend(frameon=False, fontsize=8.5, loc="upper right")
    ax1.set_title(
        "Interference vs forgetting (Rolnick et al., Figure 3)", loc="left", fontsize=10
    )

    bars = [
        ("pre-trained model", 48.4, GRAY),
        ("8 added, ordinary\nfine-tuning, coefficients 1", 32.0, RED),
        ("8 added, ordinary\nfine-tuning, best coefficient", 73.5, ORANGE),
        ("8 added, linearized\nfine-tuning, coefficients 1", 76.7, PURPLE),
        ("8 added, linearized + curvature\npenalty (TAK), coefficients 1", 85.8, GREEN),
        ("one fine-tuned model\nper task", 90.9, BLUE),
    ]
    y = np.arange(len(bars))[::-1]
    for yi, (_label, v, color) in zip(y, bars, strict=True):
        ax2.barh(yi, v, color=color, height=0.6)
        ax2.text(v + 1, yi, f"{v}", va="center", fontsize=8.5)
    ax2.set_yticks(y, [b[0] for b in bars], fontsize=8.5)
    ax2.set(xlim=(0, 100), xlabel="average accuracy on the 8 tasks (%)")
    ax2.set_title(
        "Adding task vectors, ViT-B/32 (porrello2026dataless, Table 1)",
        loc="left",
        fontsize=10,
    )
    save(fig, "interference-published")


if __name__ == "__main__":
    cl_scenarios()
    forgetting_toy()
    plasticity_tradeoff()
    plasticity_gap()
    transfer_matrix()
    transfer_curves()
    headroom_example()
    headroom_noise()
    coobservation_gaps()
    coobservation_replay()
    seqft_toy()
    seqft_published()
    replay_buffer()
    replay_published()
    regularization_ewc()
    regularization_toy()
    isolation_routing()
    interference_toy()
    interference_published()
