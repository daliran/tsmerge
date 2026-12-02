"""Draw the figures of the time-series evaluation docs, in the folder above, here.

usage (from the repository root; matplotlib runs in a temporary uv environment, so it
is not a project dependency):
    uv run --no-project --with matplotlib==3.10.7 --with numpy python \
        docs/research/knowledge/time-series/evaluation/assets/make_figures.py

Every figure is synthetic and illustrative: made from simple formulas, with a fixed
random seed, so the same command always draws the same picture. The PNGs are committed
next to this file; rerun it after changing a figure, and commit both.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch

OUT = Path(__file__).resolve().parent
BLUE, ORANGE, RED, GRAY, GREEN = "#1f77b4", "#ff7f0e", "#d62728", "#7f7f7f", "#2ca02c"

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


# --- Forecast evaluation ------------------------------------------------------------


def forecast_rolling_windows() -> None:
    """How a benchmark scores a forecaster on the test period: a forecasting window
    (look-back, then horizon) slides through the test period one step at a time; the
    model is trained once and never updated; the errors of every window are averaged.
    """
    rng = np.random.default_rng(1)
    n = 200
    t = np.arange(n)
    series = np.sin(2 * np.pi * t / 24) + 0.2 * rng.standard_normal(n)
    train_end, val_end = 120, 150
    look, hor = 24, 12

    fig, (top, bottom) = plt.subplots(
        2, 1, figsize=(10, 5.2), sharex=True, height_ratios=[1, 1.5]
    )
    top.plot(t, series, color=GRAY, lw=1)
    top.axvspan(0, train_end, color=BLUE, alpha=0.08)
    top.axvspan(train_end, val_end, color=GREEN, alpha=0.08)
    top.axvspan(val_end, n, color=ORANGE, alpha=0.1)
    for x, label in [
        (train_end / 2, "training"),
        ((train_end + val_end) / 2, "validation"),
        ((val_end + n) / 2, "test"),
    ]:
        top.text(x, 1.55, label, ha="center", fontsize=9)
    top.set(ylim=(-1.8, 1.9), yticks=[], ylabel="value")
    top.set_title(
        "The series, split by time; the scaling statistics come from training only",
        loc="left",
        fontsize=10,
    )

    # The first four windows, a gap (None), and the last window, which ends with the
    # test period.
    rows = [val_end - look + k for k in (0, 1, 2, 3)] + [None, n - look - hor]
    for row, start in enumerate(rows):
        y = len(rows) - row
        if start is None:
            bottom.text(val_end + 10, y, "…  one window per step  …", va="center")
            continue
        bottom.barh(y, look, left=start, height=0.6, color=BLUE, alpha=0.8)
        bottom.barh(y, hor, left=start + look, height=0.6, color=ORANGE, alpha=0.9)
    bottom.axvline(val_end, color=GRAY, ls="--", lw=1)
    handles = [
        Patch(color=BLUE, alpha=0.8, label="look-back $L$ (given)"),
        Patch(color=ORANGE, alpha=0.9, label="horizon $H$ (scored)"),
    ]
    bottom.legend(handles=handles, loc="lower left", frameon=False)
    bottom.set(yticks=[], xlabel="time step", ylim=(0, len(rows) + 0.8))
    bottom.set_title(
        "Test windows: the origin moves one step at a time; the look-back may reach "
        "back before the test period",
        loc="left",
        fontsize=10,
    )
    save(fig, "forecast-rolling-windows")


def forecast_error_horizon() -> None:
    """A toy forecaster scored as a benchmark does: one linear map from the last 96
    steps to the next 720, fitted by least squares on the training part of a
    standardized synthetic series (a daily and a weekly rhythm, a slowly wandering
    level, noise). Its squared error per step ahead, and the MSE (mean squared error)
    averaged over the first H steps, for the horizons 96, 192, 336 and 720.
    """
    rng = np.random.default_rng(3)
    n = 12000
    t = np.arange(n)
    level = np.zeros(n)
    shocks = rng.standard_normal(n)
    for i in range(1, n):
        level[i] = 0.995 * level[i - 1] + 0.15 * shocks[i]
    season = np.sin(2 * np.pi * t / 24) + 0.5 * np.sin(2 * np.pi * t / 168)
    x = season + level + 0.3 * rng.standard_normal(n)
    n_train, n_test = int(0.7 * n), int(0.2 * n)
    z = (x - x[:n_train].mean()) / x[:n_train].std()  # training statistics only
    look, h_max = 96, 720

    def windows(first, end, h):
        starts = np.arange(first, end - look - h + 1)
        inputs = np.stack([z[s : s + look] for s in starts])
        targets = np.stack([z[s + look : s + look + h] for s in starts])
        return np.hstack([inputs, np.ones((len(starts), 1))]), targets

    x_tr, y_tr = windows(0, n_train, h_max)
    weights, *_ = np.linalg.lstsq(x_tr, y_tr, rcond=None)

    horizons = [96, 192, 336, 720]
    results = {}
    for h in horizons:
        x_te, y_te = windows(n - n_test - look, n, h)  # look-back may start earlier
        err = x_te @ weights[:, :h] - y_te
        results[h] = ((err**2).mean(), np.abs(err).mean(), len(x_te), err)
    per_step = (results[720][3] ** 2).mean(axis=0)

    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.2), width_ratios=[1.6, 1])
    left.plot(np.arange(1, h_max + 1), per_step, color=GRAY, lw=0.8, label="per step")
    colors = [BLUE, GREEN, ORANGE, RED]
    for h, c in zip(horizons, colors, strict=True):
        mse = results[h][0]
        left.hlines(mse, 1, h, color=c, lw=2.2, label=f"MSE, H = {h}: {mse:.3f}")
        left.axvline(h, color=c, lw=0.6, ls=":")
    left.set(
        xlabel="steps ahead",
        ylabel="squared error (standardized units)",
        xlim=(0, h_max + 10),
        ylim=(0, None),
    )
    left.legend(loc="lower right", fontsize=8.5, frameon=False)
    left.set_title(
        "Error per step ahead, and the average over each horizon",
        loc="left",
        fontsize=10,
    )

    x_one, y_one = windows(n - n_test - look, n, h_max)
    k = 400
    past = x_one[k, :look]
    fc = x_one[k] @ weights
    right.plot(np.arange(-look, 0), past, color=BLUE, lw=1, label="look-back (96)")
    right.plot(np.arange(h_max), y_one[k], color=GRAY, lw=0.8, label="what happened")
    right.plot(np.arange(h_max), fc, color=ORANGE, lw=1.4, label="forecast")
    right.axvline(0, color=GRAY, ls="--", lw=0.8)
    right.set(xlabel="step (0 = forecast origin)", ylabel="standardized value")
    right.legend(loc="upper right", fontsize=8.5, frameon=False)
    right.set_title("One test window, H = 720", loc="left", fontsize=10)
    save(fig, "forecast-error-horizon")
    for h in horizons:
        mse, mae, count, _ = results[h]
        print(f"  H={h}: MSE {mse:.3f}, MAE {mae:.3f}, {count} test windows")


# --- Point adjustment ---------------------------------------------------------------


def stretches(labels: np.ndarray) -> list[tuple[int, int]]:
    """The anomalous stretches of a 0/1 label array, as (first, last) steps."""
    out, i, n = [], 0, len(labels)
    while i < n:
        if labels[i]:
            j = i
            while j < n and labels[j]:
                j += 1
            out.append((i, j - 1))
            i = j
        else:
            i += 1
    return out


def adjust(labels: np.ndarray, flags: np.ndarray) -> np.ndarray:
    """Point adjustment: a stretch with at least one flag is flagged whole."""
    flags = flags.copy()
    for a, b in stretches(labels):
        if flags[a : b + 1].any():
            flags[a : b + 1] = True
    return flags


def f1(labels: np.ndarray, flags: np.ndarray) -> float:
    tp = np.sum(labels & flags)
    fp = np.sum(~labels & flags)
    fn = np.sum(labels & ~flags)
    return 0.0 if tp == 0 else 2 * tp / (2 * tp + fp + fn)


def pa_example() -> None:
    """The worked example of point adjustment: 20 steps, two anomalous stretches
    (steps 4-11 and 15-16), three flags (steps 9, 13 and 16)."""
    n = 20
    labels = np.zeros(n, dtype=bool)
    labels[4:12] = True
    labels[15:17] = True
    flags = np.zeros(n, dtype=bool)
    flags[[9, 13, 16]] = True
    adjusted = adjust(labels, flags)

    fig, ax = plt.subplots(figsize=(10, 3.2))
    rows = [
        ("real class", labels, RED),
        ("flags", flags, BLUE),
        ("after adjustment", adjusted, BLUE),
    ]
    for r, (name, row, color) in enumerate(rows):
        y = len(rows) - 1 - r
        for i in range(n):
            face = color if row[i] else "white"
            added = r == 2 and row[i] and not flags[i]
            ax.add_patch(
                plt.Rectangle(
                    (i, y + 0.1),
                    0.9,
                    0.8,
                    facecolor=face,
                    alpha=0.45 if added else 0.85,
                    edgecolor=GRAY,
                    hatch="//" if added else None,
                )
            )
        ax.text(-0.4, y + 0.5, name, ha="right", va="center")
    for i in range(n):
        ax.text(i + 0.45, -0.25, str(i), ha="center", fontsize=8, color=GRAY)
    ax.text(
        n + 0.3,
        1.5,
        f"point-wise: tp 2, fp 1, fn 8 → F1 {f1(labels, flags):.2f}",
        va="center",
    )
    ax.text(
        n + 0.3,
        0.5,
        f"adjusted: tp 10, fp 1, fn 0 → F1 {f1(labels, adjusted):.2f}",
        va="center",
    )
    ax.set(xlim=(-5.5, n + 12), ylim=(-0.6, 3.1))
    ax.axis("off")
    ax.set_title(
        "Point adjustment: one flag in a stretch counts as the whole stretch found",
        loc="left",
        fontsize=10,
    )
    save(fig, "pa-example")


def pa_random() -> None:
    """F1 with and without point adjustment for a detector whose scores are pure
    noise (uniform at random), on 20,000 steps with 5% anomalous, cut into stretches
    of 10, 100 or 1,000 steps. The threshold is swept from flagging nothing to
    flagging everything."""
    rng = np.random.default_rng(11)
    n, share = 20000, 0.05
    flagged_share = np.logspace(-4, 0, 161)  # 0.01% to 100% of the steps
    fig, ax = plt.subplots(figsize=(9, 4.2))
    styles = {10: ":", 100: "--", 1000: "-"}
    best = {}
    for length, ls in styles.items():
        labels = np.zeros(n, dtype=bool)
        count = int(n * share / length)
        for s in np.linspace(500, n - 500 - length, count).astype(int):
            labels[s : s + length] = True
        score = rng.uniform(size=n)
        point, adj = [], []
        for q in flagged_share:
            flags = score >= 1 - q
            point.append(f1(labels, flags))
            adj.append(f1(labels, adjust(labels, flags)))
        best[length] = (max(point), max(adj))
        ax.plot(
            flagged_share * 100,
            adj,
            color=RED,
            ls=ls,
            label=f"adjusted, stretches of {length:,}: best {max(adj):.2f}",
        )
        if length == 1000:
            ax.plot(
                flagged_share * 100,
                point,
                color=BLUE,
                label=f"point-wise, no adjustment: best {max(point):.2f}",
            )
    ax.set(
        xlabel="share of steps flagged (%), as the threshold goes down",
        ylabel="F1",
        ylim=(0, 1.02),
        xscale="log",
    )
    ax.set_xticks([0.01, 0.1, 1, 10, 100], ["0.01", "0.1", "1", "10", "100"])
    ax.legend(loc="upper right", fontsize=8.5, frameon=False)
    ax.set_title(
        "Random scores, 5% of steps anomalous: F1 with and without adjustment",
        loc="left",
        fontsize=10,
    )
    save(fig, "pa-random")
    for length, (p, a) in best.items():
        print(f"  stretches of {length}: best F1 {p:.3f}, best adjusted F1 {a:.3f}")


# --- VUS ----------------------------------------------------------------------------


def buffered(labels: np.ndarray, ell: int) -> np.ndarray:
    """The label with a buffer of total length `ell` around each stretch: ell // 2
    steps on each side, valued sqrt(1 - d / ell) at distance d (Paparrizos et al.,
    2022, Eq. 13)."""
    out = labels.astype(float)
    n = len(out)
    for a, b in stretches(labels):
        for d in range(1, ell // 2 + 1):
            v = np.sqrt(1 - d / ell)
            if b + d < n:
                out[b + d] += v
            if a - d >= 0:
                out[a - d] += v
    return np.minimum(out, 1.0)


def widened(labels: np.ndarray, ell: int) -> list[tuple[int, int]]:
    """The stretches widened by their buffers, merged where they touch."""
    half, n, out = ell // 2, len(labels), []
    for a, b in stretches(labels):
        lo, hi = max(a - half, 0), min(b + half, n - 1)
        if out and lo <= out[-1][1] + 1:
            out[-1] = (out[-1][0], hi)
        else:
            out.append((lo, hi))
    return out


def range_auc(labels: np.ndarray, score: np.ndarray, ell: int) -> tuple[float, float]:
    """Range-AUC-ROC and range-AUC-PR for one buffer length (Paparrizos et al.,
    2022, Eqs. 13-16): true positives weighted by the buffered label, positives
    counted as the average of the plain and the buffered label, recall multiplied by
    the share of stretches with at least one flag; every distinct score is a
    threshold."""
    lab = buffered(labels, ell)
    pos = (labels.sum() + lab.sum()) / 2
    neg = len(labels) - pos
    regions = widened(labels, ell)
    tpr, fpr, prec = [0.0], [0.0], [1.0]
    for thr in np.unique(score)[::-1]:
        flags = score >= thr
        tp = np.sum(lab * flags)
        found = np.mean([flags[a : b + 1].any() for a, b in regions])
        tpr.append(min(tp / pos, 1.0) * found)
        fpr.append((flags.sum() - tp) / neg)
        prec.append(tp / flags.sum())
    tpr, fpr, prec = np.array([*tpr, 1.0]), np.array([*fpr, 1.0]), np.array(prec)
    roc = np.sum(np.diff(fpr) * (tpr[1:] + tpr[:-1]) / 2)
    pr = np.sum(np.diff(tpr[:-1]) * prec[1:])
    return float(roc), float(pr)


def point_ap(labels: np.ndarray, score: np.ndarray) -> float:
    """Plain average precision: every step on its own, no buffer."""
    order = np.argsort(-score, kind="stable")
    hits = labels[order].astype(float)
    tp = np.cumsum(hits)
    precision = tp / np.arange(1, len(hits) + 1)
    recall = tp / hits.sum()
    return float(np.sum(np.diff(np.r_[0.0, recall]) * precision))


def vus_detectors() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """A 600-step series with two anomalous stretches (150-179 and 400-419), and two
    detectors: A peaks on the stretches, B peaks 12 steps early. Both add the same
    amount of noise."""
    rng = np.random.default_rng(5)
    n = 600
    t = np.arange(n)
    labels = np.zeros(n, dtype=bool)
    spans = [(150, 179), (400, 419)]
    for a, b in spans:
        labels[a : b + 1] = True

    def bump(shift: float) -> np.ndarray:
        out = np.zeros(n)
        for a, b in spans:
            mid, half = (a + b) / 2 + shift, (b - a) / 2
            out += np.exp(-0.5 * ((t - mid) / (0.8 * half)) ** 2)
        return out

    on_time = bump(0) + 0.15 * rng.standard_normal(n)
    early = bump(-12) + 0.15 * rng.standard_normal(n)
    return labels, on_time, early


def vus_buffer() -> None:
    """Left: the buffered label of the worked example (a stretch of steps 8-11,
    buffer length 4). Right: the label of the toy series with a buffer of 40, and the
    scores of the two detectors."""
    small = np.zeros(20, dtype=bool)
    small[8:12] = True
    lab4 = buffered(small, 4)
    labels, on_time, early = vus_detectors()
    lab40 = buffered(labels, 40)

    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 3.8), width_ratios=[1, 1.6])
    left.bar(np.arange(20), small.astype(float), color=RED, alpha=0.8, label="label")
    extra = np.where(small, 0, lab4)
    left.bar(
        np.arange(20),
        extra,
        color=ORANGE,
        alpha=0.8,
        hatch="//",
        label="buffer",
    )
    for i in np.flatnonzero(extra):
        left.text(i, extra[i] + 0.03, f"{extra[i]:.2f}", ha="center", fontsize=8)
    left.set(
        xlabel="time step", ylabel="label value", ylim=(0, 1.25), xticks=[0, 5, 10, 15]
    )
    left.legend(loc="upper right", fontsize=8.5, frameon=False)
    left.set_title("Buffer length 4: two steps each side", loc="left", fontsize=10)

    t = np.arange(len(labels))
    right.fill_between(t, 0, lab40 * 1.6, color=ORANGE, alpha=0.15, step="mid")
    right.fill_between(t, 0, labels * 1.6, color=RED, alpha=0.2, step="mid")
    right.plot(t, on_time, color=BLUE, lw=0.9, label="detector A: on time")
    right.plot(t, early, color=GREEN, lw=0.9, label="detector B: 12 steps early")
    right.set(xlabel="time step", ylabel="anomaly score", yticks=[], xlim=(100, 470))
    right.legend(loc="upper center", fontsize=8.5, frameon=False)
    right.set_title(
        "Two stretches (red), buffer length 40 (orange), two detectors",
        loc="left",
        fontsize=10,
    )
    save(fig, "vus-buffer")


def vus_by_buffer() -> None:
    """Range-AUC-PR and range-AUC-ROC of the two detectors for every buffer length
    from 0 to 40; VUS is their average over the buffer lengths."""
    labels, on_time, early = vus_detectors()
    ells = np.arange(0, 41)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    printed = []
    for name, score, color in [("A", on_time, BLUE), ("B", early, GREEN)]:
        values = np.array([range_auc(labels, score, ell) for ell in ells])
        roc, pr = values[:, 0], values[:, 1]
        ap = point_ap(labels, score)
        printed.append((name, ap, pr.mean(), roc.mean()))
        for ax, curve, vus in [(axes[0], pr, pr.mean()), (axes[1], roc, roc.mean())]:
            ax.plot(ells, curve, color=color, lw=1.6, label=f"detector {name}")
            ax.hlines(vus, 0, 40, color=color, ls="--", lw=1)
            ax.text(40.5, vus, f"VUS {vus:.2f}", color=color, va="center", fontsize=9)
        axes[0].scatter([0], [ap], color=color, marker="o", zorder=3, s=25)
        axes[0].annotate(
            f"plain AUPRC {ap:.2f}",
            (0, ap),
            xytext=(4, ap - 0.06),
            color=color,
            fontsize=8.5,
        )
    axes[0].set(xlabel="buffer length", ylabel="range-AUC-PR", ylim=(0.3, 1.02))
    axes[0].set_title("Precision-recall, per buffer length", loc="left", fontsize=10)
    axes[1].set(xlabel="buffer length", ylabel="range-AUC-ROC", ylim=(0.3, 1.02))
    axes[1].set_title("ROC, per buffer length", loc="left", fontsize=10)
    for ax in axes:
        ax.set_xlim(-1, 47)
        ax.legend(loc="lower right", fontsize=8.5, frameon=False)
    save(fig, "vus-by-buffer")
    for name, ap, vus_pr, vus_roc in printed:
        print(f"  {name}: AUPRC {ap:.3f}, VUS-PR {vus_pr:.3f}, VUS-ROC {vus_roc:.3f}")


# --- Model selection in time series -------------------------------------------------


def ts_validation_options() -> None:
    """Two ways to hold out validation data before the test period: the last block
    of the training period, or several blocks at rolling origins, each scored by a
    model trained only on what comes before it."""
    fig, ax = plt.subplots(figsize=(10, 4.0))

    def bar(y, start, end, color, alpha=0.85, hatch=None):
        ax.add_patch(
            plt.Rectangle(
                (start, y),
                end - start,
                0.6,
                facecolor=color,
                alpha=alpha,
                edgecolor="white",
                hatch=hatch,
            )
        )

    y = 5.2
    bar(y, 0, 80, BLUE, 0.35)
    bar(y, 80, 100, GREEN)
    bar(y, 100, 120, ORANGE)
    ax.text(-1, y + 0.3, "last block", ha="right", va="center")
    ax.text(0, y + 0.95, "A. One validation block: the end of the training period")
    ax.text(90, y + 0.3, "validation", ha="center", va="center", fontsize=8.5)
    ax.text(110, y + 0.3, "test", ha="center", va="center", fontsize=8.5)
    ax.text(40, y + 0.3, "training", ha="center", va="center", fontsize=8.5)

    ax.text(0, 4.15, "B. Several validation blocks at rolling origins")
    for i, origin in enumerate([60, 70, 80, 90]):
        y = 3.3 - i * 0.8
        bar(y, 0, origin, BLUE, 0.35)
        bar(y, origin, origin + 10, GREEN)
        bar(y, origin + 10, 100, GRAY, 0.12)
        bar(y, 100, 120, ORANGE, 0.25, hatch="//")
        ax.text(-1, y + 0.3, f"origin {i + 1}", ha="right", va="center")
    ax.text(
        121.5,
        2.1,
        "test: never used\nto choose",
        va="center",
        fontsize=8.5,
    )
    ax.text(
        121.5,
        3.6,
        "gray: not used\nat this origin",
        va="center",
        fontsize=8.5,
        color=GRAY,
    )
    ax.set(xlim=(-14, 135), ylim=(0.0, 6.5))
    ax.axis("off")
    ax.text(60, 0.2, "time →", ha="center", color=GRAY)
    save(fig, "ts-validation-options")


def ses_errors(y: np.ndarray, alpha: float) -> np.ndarray:
    """One-step errors of simple exponential smoothing: the forecast of the next value
    is the current level, and the level moves a share alpha toward each new value."""
    level, errors = y[0], np.zeros(y.size)
    for t in range(1, y.size):
        errors[t] = y[t] - level
        level = alpha * y[t] + (1 - alpha) * level
    return errors


def ts_selection_drift() -> None:
    """Choosing the smoothing setting alpha of simple exponential smoothing on a short
    last block (steps 950-999) or on five blocks at rolling origins (steps 750-999),
    then scoring it on the test period (steps 1000-1199). In a stable series the
    longer validation chooses better; when the series changed shortly before the
    test, the last block, which alone sees the change, chooses better."""
    rng = np.random.default_rng(41)  # its own seed: the other figures don't change
    alphas = np.array([0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9])
    n, reps = 1200, 300
    scenarios = [
        ("Stable: the level wanders at one pace", 0.3, 0.3, 0),
        ("Changed at step 930: the level starts moving fast", 0.1, 1.0, 930),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 6.6))
    printed = []
    for col, (title, before, after, change) in enumerate(scenarios):
        regret = {"last": [], "origins": []}
        picks = {"last": [], "origins": []}
        for r in range(reps):
            pace = np.where(np.arange(n) < change, before, after)
            y = np.cumsum(rng.normal(0, 1, n) * pace) + rng.normal(0, 1, n)
            sq = np.array([ses_errors(y, a) ** 2 for a in alphas])
            test = sq[:, 1000:1200].mean(axis=1)
            for key, score in (
                ("last", sq[:, 950:1000].mean(axis=1)),
                ("origins", sq[:, 750:1000].mean(axis=1)),
            ):
                i = int(np.argmin(score))
                regret[key].append(test[i] / test.min() - 1)
                picks[key].append(i)
            if r == 0:
                top = axes[0, col]
                top.plot(np.arange(n), y, color="black", lw=0.6)
                top.axvspan(750, 950, color=GREEN, alpha=0.12)
                top.axvspan(950, 1000, color=GREEN, alpha=0.35)
                top.axvspan(1000, 1200, color=ORANGE, alpha=0.25)
                if change:
                    top.axvline(change, color=RED, ls="--", lw=1)
                top.set(xlabel="step", ylabel="value", xlim=(600, 1200))
                top.set_title(title, loc="left", fontsize=10)
        bottom = axes[1, col]
        width = 0.38
        for k, (key, color, label) in enumerate(
            [
                ("last", GREEN, "last block (50 steps)"),
                ("origins", BLUE, "rolling origins (5 \u00d7 50 steps)"),
            ]
        ):
            counts = np.bincount(picks[key], minlength=alphas.size) / reps
            bottom.bar(
                np.arange(alphas.size) + (k - 0.5) * width,
                counts,
                width,
                color=color,
                alpha=0.8,
                label=f"{label}: test error {np.mean(regret[key]):.1%} above best",
            )
            printed.append((title, key, np.mean(regret[key])))
        bottom.set(
            xticks=np.arange(alphas.size),
            xticklabels=[str(a) for a in alphas],
            xlabel="alpha chosen (share of each new value in the level)",
            ylabel=f"share of {reps} series",
            ylim=(0, 0.85),
        )
        bottom.legend(frameon=False, fontsize=8.5, loc="upper left")
    axes[0, 0].legend(
        handles=[
            Patch(color=GREEN, alpha=0.12, label="earlier origins"),
            Patch(color=GREEN, alpha=0.35, label="last block"),
            Patch(color=ORANGE, alpha=0.25, label="test"),
        ],
        frameon=False,
        fontsize=8,
        loc="lower left",
        ncol=3,
    )
    save(fig, "ts-selection-drift")
    for title, key, value in printed:
        print(f"  {title} | {key}: test error {value:.1%} above the best alpha")


def ts_threshold_pool() -> None:
    """A threshold set as a percentile of anomaly scores at an assumed anomaly ratio,
    with the percentile taken over the training scores only, or over the training
    and test scores together. The test period has drifted (its normal scores sit a
    little higher) and 4% of its steps are anomalous."""
    rng = np.random.default_rng(42)  # its own seed: the other figures don't change
    train = rng.normal(0, 1, 20000)
    n, share = 10000, 0.04
    labels = np.zeros(n, dtype=bool)
    for s in np.linspace(200, n - 300, int(n * share / 50)).astype(int):
        labels[s : s + 50] = True
    test = np.where(labels, rng.normal(3.0, 1, n), rng.normal(0.4, 1.1, n))
    ratios = np.array([0.1, 0.25, 0.5, 1, 2, 3, 4, 5, 6, 8, 10, 15])
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for name, pool, color in [
        ("percentile of training scores only", train, BLUE),
        ("percentile of training and test scores together", np.r_[train, test], RED),
    ]:
        values = np.array(
            [f1(labels, test > np.percentile(pool, 100 - r)) for r in ratios]
        )
        ax.plot(ratios, values, "o-", color=color, label=name)
        b = int(np.argmax(values))
        ax.annotate(
            f"best: {values[b]:.2f} at {ratios[b]:g}%",
            (ratios[b], values[b]),
            xytext=(0, 8),
            textcoords="offset points",
            ha="center",
            fontsize=8.5,
            color=color,
        )
        at_true = values[list(ratios).index(4)]
        print(f"  {name}: F1 {np.round(values, 3)}; at 4%: {at_true:.3f}")
    ax.axvline(share * 100, color=GRAY, ls="--", lw=1)
    ax.text(
        share * 100 * 1.05,
        0.05,
        "true share of anomalous\ntest steps (4%)",
        fontsize=8.5,
        color=GRAY,
    )
    ax.set(
        xscale="log",
        xlabel="assumed anomaly ratio (%)",
        ylabel="point-wise F1 on the test period",
        ylim=(0, 0.75),
    )
    ax.set_xticks(ratios, [f"{r:g}" for r in ratios])
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    ax.set_title(
        "The same scores, judged at different assumed anomaly ratios",
        loc="left",
        fontsize=10,
    )
    save(fig, "ts-threshold-pool")


def ts_double_optimism() -> None:
    """Two detectors on test series of 20,000 steps, 5% anomalous in stretches of
    100 steps: one with random scores, one weak but real. F1 with the threshold chosen
    on a separate labeled validation series, or chosen as the best on the test series
    itself, each with and without point adjustment; averages of 20 repeats."""
    rng = np.random.default_rng(43)  # its own seed: the other figures don't change

    def make_labels(n=20000, share=0.05, length=100):
        labels = np.zeros(n, dtype=bool)
        for s in np.linspace(300, n - 300 - length, int(n * share / length)).astype(
            int
        ):
            labels[s : s + length] = True
        return labels

    def best_threshold(labels, scores, grid, adjusted):
        def score(t):
            flags = scores > t
            return f1(labels, adjust(labels, flags) if adjusted else flags)

        values = [score(t) for t in grid]
        return grid[int(np.argmax(values))], max(values)

    labels = make_labels()  # same layout for validation and test series
    detectors = [
        ("random scores", lambda: rng.uniform(size=labels.size)),
        ("weak detector", lambda: rng.normal(0, 1, labels.size) + 0.5 * labels),
    ]
    qs = np.linspace(0, 1, 201)
    protocols = [
        "point-wise,\nthreshold from validation",
        "point-wise,\nbest threshold on test",
        "adjusted,\nthreshold from validation",
        "adjusted,\nbest threshold on test",
    ]
    fig, ax = plt.subplots(figsize=(10, 4.4))
    width = 0.38
    for d, (name, make) in enumerate(detectors):
        runs = []
        for _ in range(20):
            val, test = make(), make()
            # candidate thresholds from the validation scores only, so the
            # validated protocols never see the test scores; the oracle searches
            # a grid built from the test scores
            val_grid = np.quantile(val, qs)
            test_grid = np.quantile(test, qs)
            t_pw, _ = best_threshold(labels, val, val_grid, adjusted=False)
            t_pa, _ = best_threshold(labels, val, val_grid, adjusted=True)
            runs.append(
                [
                    f1(labels, test > t_pw),
                    best_threshold(labels, test, test_grid, adjusted=False)[1],
                    f1(labels, adjust(labels, test > t_pa)),
                    best_threshold(labels, test, test_grid, adjusted=True)[1],
                ]
            )
        values = np.mean(runs, axis=0)
        xs = np.arange(len(protocols)) + (d - 0.5) * width
        bars = ax.bar(xs, values, width, color=[GRAY, BLUE][d], label=name)
        ax.bar_label(bars, fmt="%.2f", fontsize=8.5, padding=2)
        print(f"  {name}: " + ", ".join(f"{v:.3f}" for v in values))
    ax.set_xticks(np.arange(len(protocols)), protocols, fontsize=9)
    ax.set(ylabel="F1 on the test series (average of 20)", ylim=(0, 1.1))
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.set_title(
        "Same scores, four protocols: adjustment and a test-chosen threshold add up",
        loc="left",
        fontsize=10,
    )
    save(fig, "ts-double-optimism")


if __name__ == "__main__":
    forecast_rolling_windows()
    forecast_error_horizon()
    pa_example()
    pa_random()
    vus_buffer()
    vus_by_buffer()
    ts_validation_options()
    ts_selection_drift()
    ts_threshold_pool()
    ts_double_optimism()
