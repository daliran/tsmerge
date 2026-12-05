"""Measure the candidate datasets and draw the figures of the dataset docs.

usage (from the repository root; matplotlib is in the project's dev dependencies):
    uv run python docs/research/method/datasets/assets/make_figures.py \
        [names] [--numbers]

    names      datasets to process: ett, weather, traffic, exchange-rate, psm, smd,
               swat (default: all of them)
    --numbers  print the measurements the docs report instead of drawing

The figures are written here, named <dataset>-<figure>.png; one script draws them
all, so every dataset is drawn the same way.

The data are the Time-Series-Library's copy on Hugging Face at a pinned revision. A
missing file is downloaded into outputs/datasets/raw/ (git-ignored), so the first run
needs internet and about 1 GB of disk. Every number and figure comes from those files:
the same command always gives the same output. The PNGs are committed; rerun the
script after changing a figure, and commit both.

SMD's per-machine figures use its original release (the OmniAnomaly repository, pinned
below): the copy concatenates the 28 machines in an order that can't be undone.
"""

import csv
import sys
import urllib.request
from datetime import datetime
from itertools import pairwise
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
RAW = REPO / "outputs" / "datasets" / "raw"
REVISION = "2b66e59ee19dac8f6f19fb5d4997f289fdfea357"
URL = f"https://huggingface.co/datasets/thuml/Time-Series-Library/resolve/{REVISION}"
SMD_COMMIT = "7fb0e0acf89ea49908896bcc9f9e80fcfff6baf4"
SMD_URL = (
    "https://raw.githubusercontent.com/NetManAIOps/OmniAnomaly/"
    f"{SMD_COMMIT}/ServerMachineDataset"
)
SMD_MACHINES = [
    f"machine-{a}-{b}" for a, n in ((1, 8), (2, 9), (3, 11)) for b in range(1, n + 1)
]
MISSING_CODE = -9999.0
BLOCKS = 5
DAY_WEEK_H = {"day": 24, "week": 168}
DAY_WEEK_15 = {"day": 96, "week": 672}
DAY_WEEK_10 = {"day": 144, "week": 1008}

BLUE, ORANGE, GREEN, GRAY, RED = "#1f77b4", "#ff7f0e", "#2ca02c", "#7f7f7f", "#d62728"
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


# --- Data ---------------------------------------------------------------------------


def fetch(rel: str) -> Path:
    """The local copy of one file of the dataset copy, downloaded if missing."""
    path = RAW / rel
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        print(f"downloading {rel}", file=sys.stderr)
        tmp = path.with_suffix(path.suffix + ".part")
        urllib.request.urlretrieve(f"{URL}/{rel}", tmp)
        tmp.rename(path)
    return path


def parse_date(text: str) -> datetime:
    """ISO dates, or `1990/1/1 0:00` as in the Exchange rate file."""
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        return datetime.strptime(text, "%Y/%m/%d %H:%M")


def smd_machine(machine: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """One machine of SMD's original release: train, test, test labels."""
    parts = []
    for kind in ("train", "test", "test_label"):
        path = RAW / "SMD-original" / kind / f"{machine}.txt"
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            print(f"downloading SMD {kind}/{machine}", file=sys.stderr)
            urllib.request.urlretrieve(f"{SMD_URL}/{kind}/{machine}.txt", path)
        parts.append(np.loadtxt(path, delimiter=","))
    return parts[0], parts[1], parts[2].astype(int)


def read_dated_csv(rel: str) -> tuple[np.ndarray, list[str], np.ndarray]:
    """Timestamps, channel names and values of a forecasting file (`date` first)."""
    path = fetch(rel)
    with path.open(encoding="latin-1", newline="") as f:
        names = next(csv.reader(f))[1:]
    dates = np.array(
        [
            np.datetime64(parse_date(row[0]))
            for row in csv.reader(path.open(encoding="latin-1", newline=""))
            if row and row[0] != "date"
        ]
    )
    values = np.loadtxt(
        path,
        delimiter=",",
        skiprows=1,
        usecols=range(1, len(names) + 1),
        encoding="latin-1",
    )
    return dates, names, values


def read_plain_csv(rel: str) -> tuple[list[str], np.ndarray]:
    """Column names and values of a file without dates; empty cells become NaN."""
    path = fetch(rel)
    with path.open(newline="") as f:
        names = next(csv.reader(f))
    return names, np.genfromtxt(path, delimiter=",", skip_header=1)


# --- Measures -----------------------------------------------------------------------


def clean(x: np.ndarray) -> np.ndarray:
    """Values with the missing-value code turned into NaN."""
    return np.where(x == MISSING_CODE, np.nan, x)


def runs_of_ones(a: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Starts and lengths of the stretches of 1 in a 0/1 array."""
    d = np.diff(np.concatenate([[0], np.asarray(a, dtype=int), [0]]))
    starts, ends = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    return starts, ends - starts


def longest_flat(col: np.ndarray) -> int:
    same = np.concatenate([[False], col[1:] == col[:-1]])
    lengths = runs_of_ones(same)[1]
    return int(lengths.max()) + 1 if len(lengths) else 1


def acf(y: np.ndarray, max_lag: int) -> np.ndarray:
    """Autocorrelation at lags 0..max_lag, NaN removed, through the FFT."""
    y = y[~np.isnan(y)] - np.nanmean(y)
    n = len(y)
    f = np.fft.rfft(y, 2 * n)
    r = np.fft.irfft(f * np.conj(f))[: max_lag + 1]
    return r / r[0]


def acf_peaks(r: np.ndarray, k: int = 3) -> list[tuple[int, float]]:
    peaks = [
        (lag, float(r[lag]))
        for lag in range(2, len(r) - 1)
        if r[lag] > r[lag - 1] and r[lag] >= r[lag + 1] and r[lag] > 0.1
    ]
    return sorted(peaks, key=lambda p: -p[1])[:k]


def block_bounds(n: int) -> list[tuple[int, int]]:
    """The 5 equal blocks in time order, as (start, end) row ranges."""
    parts = np.array_split(np.arange(n), BLOCKS)
    return [(int(p[0]), int(p[-1]) + 1) for p in parts]


def block_table(x: np.ndarray, target: int | None) -> list[tuple]:
    """Per block: median and max |mean shift| over channels, median spread ratio and
    the target's signed shift, all in standard deviations of the whole series."""
    mu, sd = np.nanmean(x, axis=0), np.nanstd(x, axis=0, ddof=1)
    sd = np.where(sd == 0, np.nan, sd)
    rows = []
    for s, e in block_bounds(len(x)):
        part = x[s:e]
        shift = np.abs((np.nanmean(part, axis=0) - mu) / sd)
        ratio = np.nanstd(part, axis=0, ddof=1) / sd
        tgt = None if target is None else (np.nanmean(part[:, target]) - mu[target])
        tgt = None if tgt is None else tgt / sd[target]
        rows.append(
            (s, e - 1, np.nanmedian(shift), np.nanmax(shift), np.nanmedian(ratio), tgt)
        )
    return rows


def print_measures(
    name: str,
    x: np.ndarray,
    names: list[str],
    target: int | None,
    lags: dict[str, int] | None = None,
):
    v = x
    codes = (v == MISSING_CODE).sum(axis=0)
    x = clean(v)
    same_row = np.concatenate([[False], np.all(v[1:] == v[:-1], axis=1)])
    flats = sorted(
        ((longest_flat(v[:, j]), names[j]) for j in range(v.shape[1])), reverse=True
    )
    coded = {names[j]: int(c) for j, c in enumerate(codes) if c}
    print(f"- {name}: {len(v):,} rows x {v.shape[1]} channels")
    print(
        f"  - missing (NaN) cells {int(np.isnan(v).sum()):,}; "
        f"code {MISSING_CODE:g}: {coded}"
    )
    print(f"  - rows identical to the previous row: {int(same_row.sum()):,}")
    print(
        f"  - longest flat runs: {flats[:6]}; median over channels "
        f"{int(np.median([f for f, _ in flats]))}"
    )
    if v.shape[1] <= 40:
        print("  | channel | mean | std | min | max |\n  |---|---|---|---|---|")
        for j, c in enumerate(names):
            col = x[:, j]
            print(
                f"  | {c} | {np.nanmean(col):.4g} | {np.nanstd(col, ddof=1):.4g} | "
                f"{np.nanmin(col):.4g} | {np.nanmax(col):.4g} |"
            )
    if target is not None and lags:
        r = acf(x[:, target], 2 * max(lags.values()))
        at = ", ".join(f"{k} (lag {v}) {r[v]:.3f}" for k, v in lags.items())
        peaks = [(lag, round(val, 3)) for lag, val in acf_peaks(r)]
        print(f"  - target autocorrelation: {at}; top peaks {peaks}")
    print("  | block | rows | median shift | max shift | median spread | target |")
    for b, (s, e, med, mx, ratio, tgt) in enumerate(block_table(x, target), 1):
        t = "" if tgt is None else f"{tgt:+.2f}"
        print(f"  | {b} | {s:,}-{e:,} | {med:.2f} | {mx:.2f} | {ratio:.2f} | {t} |")


def print_split_shift(x: np.ndarray, names: list[str], borders: list[int]) -> None:
    """Each channel's mean over TSLib's test part against its training part, in
    training standard deviations, and the share of test values above the training
    maximum."""
    x = clean(x)
    tr, te = x[: borders[1]], x[borders[2] : borders[3]]
    sd = np.nanstd(tr, axis=0, ddof=1)
    shift = (np.nanmean(te, axis=0) - np.nanmean(tr, axis=0)) / np.where(
        sd == 0, np.nan, sd
    )
    above = np.nanmean(te > np.nanmax(tr, axis=0), axis=0)
    order = np.argsort(-np.abs(np.nan_to_num(shift)))[:5]
    largest = [
        (names[j], round(float(shift[j]), 2), round(float(above[j]), 2)) for j in order
    ]
    print(
        f"  - TSLib test against train: median |shift| "
        f"{np.nanmedian(np.abs(shift)):.2f}; channels beyond 1: "
        f"{int(np.sum(np.abs(shift) > 1))}; largest {largest} (name, shift, share of "
        "test values above the training maximum)"
    )


def print_labels(name: str, labels: np.ndarray):
    _, lengths = runs_of_ones(labels)
    print(
        f"  - {name}: {int(labels.sum()):,} of {len(labels):,} anomalous "
        f"({100 * labels.mean():.2f}%), {len(lengths)} stretches"
    )
    if len(lengths):
        print(
            f"    lengths: min {lengths.min()}, median {int(np.median(lengths))}, "
            f"max {lengths.max()} ({100 * lengths.max() / labels.sum():.1f}% of the "
            f"anomalous points); share per third "
            f"{[round(100 * t.mean(), 2) for t in np.array_split(labels, 3)]}"
        )


# --- Figures ------------------------------------------------------------------------


def save(fig, dataset: str, name: str) -> None:
    fig.savefig(HERE / f"{dataset}-{name}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {dataset}-{name}.png")


def shade_splits(ax, t, borders: list[int]) -> None:
    """Shade TSLib's train, validation and test parts; leave an unused tail white."""
    colors = [(BLUE, 0.07), (GREEN, 0.10), (ORANGE, 0.12)]
    for (s, e), (c, a) in zip(pairwise(borders), colors, strict=True):
        ax.axvspan(t[s], t[min(e, len(t)) - 1], color=c, alpha=a, lw=0)


def split_legend(unused: bool) -> list:
    items = [
        Patch(color=BLUE, alpha=0.25, label="TSLib train"),
        Patch(color=GREEN, alpha=0.3, label="TSLib validation"),
        Patch(color=ORANGE, alpha=0.35, label="TSLib test"),
    ]
    if unused:
        items.append(Patch(facecolor="white", edgecolor=GRAY, label="unused by TSLib"))
    return items


def band(ax, t, y: np.ndarray, steps: int, lw: float = 1.0) -> None:
    """Per stretch of `steps` values: the 5th to 95th percentile as a gray band and
    the mean as a blue line. Reads better than every raw value, which smears."""
    n = len(y) // steps * steps
    chunks = y[:n].reshape(-1, steps)
    with np.errstate(all="ignore"):
        lo, hi = np.nanpercentile(chunks, [5, 95], axis=1)
        mean = np.nanmean(chunks, axis=1)
    x = t[:n:steps]
    ax.fill_between(x, lo, hi, color=GRAY, alpha=0.35, lw=0, step="post")
    ax.plot(x, mean, color=BLUE, lw=lw, drawstyle="steps-post")


def band_legend(mean_label: str) -> list:
    return [
        Patch(color=GRAY, alpha=0.45, label=f"5th to 95th percentile per {mean_label}"),
        Line2D([], [], color=BLUE, label=f"mean per {mean_label}"),
    ]


def target(dataset: str, panels: list[tuple], ylabel: str, borders, title: str):
    """The target over time, one panel per series: TSLib's split shaded, and per
    stretch of time its range (5th to 95th percentile) and mean.

    panels: (label, timestamps, target values, steps per stretch, stretch's name)."""
    fig, axes = plt.subplots(
        len(panels), 1, figsize=(11, 2.4 * len(panels)), sharex=True, squeeze=False
    )
    for ax, (label, t, y, steps, _) in zip(axes[:, 0], panels, strict=True):
        shade_splits(ax, t, borders)
        band(ax, t, y, steps, lw=1.2)
        ax.set_ylabel(ylabel)
        ax.set_title(label, loc="left", fontsize=10)
    axes[0, 0].legend(
        handles=[
            *split_legend(borders[-1] < len(panels[0][2])),
            *band_legend(panels[0][4]),
        ],
        loc="upper left",
        bbox_to_anchor=(1.0, 1.0),
        frameon=False,
        fontsize=9,
    )
    fig.suptitle(title, x=0.01, ha="left", fontweight="bold")
    fig.tight_layout()
    save(fig, dataset, "target")


def features(
    dataset: str,
    columns: list[tuple],
    names: list[str],
    steps: int,
    mean_label: str,
    borders: list[int],
    title: str,
    summary: tuple | None = None,
):
    """Every input channel over the whole series, one panel each, drawn like the
    target figure; one column of panels per series. `summary`, for datasets with too
    many channels to draw, adds a first panel summarizing all of them.

    columns: (label, timestamps, values with one column per name).
    summary: (name, timestamps, median, low, high), one value per stretch."""
    extra = summary is not None
    rows, cols = len(names) + extra, len(columns)
    fig, axes = plt.subplots(
        rows, cols, figsize=(11, 0.95 * rows + 1.0), sharex="col", squeeze=False
    )
    if summary is not None:
        name, ts, med, lo, hi = summary
        ax = axes[0, 0]
        shade_splits(ax, columns[0][1], borders)
        ax.fill_between(ts, lo, hi, color=PURPLE, alpha=0.35, lw=0, step="post")
        ax.plot(ts, med, color=PURPLE, lw=0.9, drawstyle="steps-post")
        ax.set_ylabel(name, rotation=0, ha="right", va="center", fontsize=8)
        ax.tick_params(axis="both", labelsize=7)
    for c, (label, t, x) in enumerate(columns):
        for j in range(len(names)):
            ax = axes[j + extra, c]
            shade_splits(ax, t, borders)
            band(ax, t, x[:, j], steps, lw=0.9)
            ax.tick_params(axis="both", labelsize=7)
            ax.xaxis.set_major_locator(MaxNLocator(5 if cols == 1 else 3))
            if c == 0:
                ax.set_ylabel(names[j], rotation=0, ha="right", va="center", fontsize=8)
            if j == 0 and cols > 1:
                ax.set_title(label, loc="left", fontsize=10)
    axes[0, -1].legend(
        handles=[
            *split_legend(borders[-1] < len(columns[0][2])),
            *band_legend(mean_label),
            *(
                [
                    Patch(color=PURPLE, alpha=0.45, label="all sensors: 10th to 90th"),
                    Line2D([], [], color=PURPLE, label="all sensors: median"),
                ]
                if extra
                else []
            ),
        ],
        loc="upper left",
        bbox_to_anchor=(1.0, 1.0),
        frameon=False,
        fontsize=8,
    )
    fig.suptitle(title, x=0.01, ha="left", fontweight="bold")
    height = fig.get_size_inches()[1]
    fig.tight_layout(h_pad=0.3, rect=(0, 0, 1, 1 - 0.35 / height))
    save(fig, dataset, "features")


def ad_features(
    dataset: str,
    train: np.ndarray,
    test: np.ndarray,
    labels: np.ndarray,
    names: list[str],
    title: str,
    cols: int = 3,
):
    """Anomaly detection: every channel over the training file and then the test
    file, by row number, one panel each; TSLib's validation part (the last 20% of
    train, also trained on) and the labeled anomalies shaded."""
    x = np.vstack([train, test])
    idx = np.arange(len(x))
    n_tr = len(train)
    starts, lengths = runs_of_ones(labels)
    steps = max(1, len(x) // 1000)
    rows = -(-len(names) // cols)
    fig, axes = plt.subplots(
        rows, cols, figsize=(14, 0.9 * rows + 1.2), sharex=True, squeeze=False
    )
    for j, ax in enumerate(axes.flat):
        if j >= len(names):
            ax.set_axis_off()
            continue
        ax.axvspan(0, int(n_tr * 0.8), color=BLUE, alpha=0.07, lw=0)
        ax.axvspan(int(n_tr * 0.8), n_tr, color=GREEN, alpha=0.10, lw=0)
        ax.axvspan(n_tr, len(x), color=ORANGE, alpha=0.08, lw=0)
        if j < cols:
            for pos, text in [
                (n_tr / 2, "training file"),
                (n_tr + len(test) / 2, "test file"),
            ]:
                ax.text(
                    pos,
                    1.02,
                    text,
                    transform=ax.get_xaxis_transform(),
                    ha="center",
                    va="bottom",
                    fontsize=7,
                    color="black",
                )
        for s, n in zip(starts, lengths, strict=True):
            ax.axvspan(n_tr + s, n_tr + s + n, color=RED, alpha=0.3, lw=0)
        band(ax, idx, x[:, j], steps, lw=0.8)
        ax.axvline(n_tr, color="black", lw=0.8)
        ax.set_title(
            names[j].strip(), loc="left", fontsize=8, pad=10 if j < cols else 2
        )
        ax.tick_params(axis="both", labelsize=6)
    fig.legend(
        handles=[
            Patch(color=BLUE, alpha=0.25, label="training file (TSLib train)"),
            Patch(color=GREEN, alpha=0.3, label="TSLib validation: last 20% of train"),
            Patch(color=ORANGE, alpha=0.25, label="test file (TSLib test)"),
            Patch(color=RED, alpha=0.4, label="labeled anomaly"),
            Line2D([], [], color="black", lw=0.8, label="start of the test file"),
            *band_legend(f"{steps:,} rows"),
        ],
        loc="upper left",
        bbox_to_anchor=(0.01, 1 - 0.55 / fig.get_size_inches()[1]),
        ncol=4,
        frameon=False,
        fontsize=8,
    )
    fig.suptitle(title, x=0.01, ha="left", fontweight="bold")
    height = fig.get_size_inches()[1]
    fig.tight_layout(h_pad=0.4, rect=(0, 0, 1, 1 - 0.75 / height))
    save(fig, dataset, "features")


# --- Datasets -----------------------------------------------------------------------


ETT_NAMES = {
    "HUFL": "HUFL\nhigh useful load",
    "HULL": "HULL\nhigh useless load",
    "MUFL": "MUFL\nmiddle useful load",
    "MULL": "MULL\nmiddle useless load",
    "LUFL": "LUFL\nlow useful load",
    "LULL": "LULL\nlow useless load",
}


def custom_split(n: int) -> list[int]:
    """TSLib's borders for every forecasting dataset but ETT: 70/10/20
    (data_loader.py lines 272-276)."""
    return [0, int(n * 0.7), n - int(n * 0.2), n]


def ett(numbers: bool) -> None:
    """ETT: the hourly files only; the 15-minute files are the same measurements."""
    data = {k: read_dated_csv(f"ETT-small/ETTh{k}.csv") for k in ("1", "2")}
    month = 30 * 24
    borders = [0, 12 * month, 16 * month, 20 * month]  # data_loader.py lines 63-64
    if numbers:
        for k, (_, names, x) in data.items():
            print_measures(f"ETTh{k}", x, names, names.index("OT"), DAY_WEEK_H)
            print_split_shift(x, names, borders)
        for k in ("1", "2"):
            _, names, x = read_dated_csv(f"ETT-small/ETTm{k}.csv")
            print_measures(f"ETTm{k}", x, names, names.index("OT"), DAY_WEEK_15)
        return
    tr = {"1": "Transformer 1 (ETTh1)", "2": "Transformer 2 (ETTh2)"}
    target(
        "ett",
        [(tr[k], t, x[:, -1], 24, "day") for k, (t, _, x) in data.items()],
        "oil temperature",
        borders,
        "ETT: the target, oil temperature, hourly, with TSLib's split",
    )
    names = data["1"][1][:-1]
    features(
        "ett",
        [(tr[k], t, x[:, :-1]) for k, (t, _, x) in data.items()],
        [ETT_NAMES[c] for c in names],
        24,
        "day",
        borders,
        "ETT: the six input channels (loads), hourly, with TSLib's split",
    )


def weather(numbers: bool) -> None:
    t, names, raw = read_dated_csv("weather/weather.csv")
    x = clean(raw)
    borders = custom_split(len(x))
    if numbers:
        print_measures("Weather", raw, names, names.index("OT"), DAY_WEEK_10)
        print_split_shift(raw, names, borders)
        return
    # The copy's header holds a broken encoding of the units' special characters.
    bad = "\u00ef\u00bf\u00bd"
    names = [c.replace(bad + "mol", "\u00b5mol").replace(bad, "\u00b2") for c in names]
    target(
        "weather",
        [("Jena, 2020, every 10 minutes", t, x[:, -1], 144, "day")],
        "CO2 (ppm)",
        borders,
        "Weather: the target, CO2 concentration, with TSLib's split",
    )
    features(
        "weather",
        [("", t, x[:, :-1])],
        names[:-1],
        144,
        "day",
        borders,
        "Weather: the 20 input channels, every 10 minutes, with TSLib's split",
    )


def traffic(numbers: bool) -> None:
    t, names, x = read_dated_csv("traffic/traffic.csv")
    borders = custom_split(len(x))
    if numbers:
        print_measures("Traffic", x, names, names.index("OT"), DAY_WEEK_H)
        print_split_shift(x, names, borders)
        return
    target(
        "traffic",
        [("San Francisco Bay Area, hourly", t, x[:, -1], 24, "day")],
        "occupancy (0 to 1)",
        borders,
        "Traffic: the target, the last sensor's occupancy, with TSLib's split",
    )
    show = list(range(0, 861, 120))  # a fixed sample: sensors 0, 120 ... 840
    # All 861 input sensors at once: each sensor's daily mean, then per day the
    # median and the 10th to 90th percentile across sensors.
    days = len(x) // 24
    daily = x[: days * 24, :-1].reshape(days, 24, -1).mean(axis=1)
    lo, med, hi = np.percentile(daily, [10, 50, 90], axis=1)
    summary = ("all 861 sensors\n(daily means)", t[: days * 24 : 24], med, lo, hi)
    features(
        "traffic",
        [("", t, x[:, show])],
        [f"sensor {names[j]}" for j in show],
        24,
        "day",
        borders,
        "Traffic: all 861 input sensors summarized, then 8 of them (one in 120), "
        "with TSLib's split",
        summary=summary,
    )


def exchange_rate(numbers: bool) -> None:
    _, names, x = read_dated_csv("exchange_rate/exchange_rate.csv")
    borders = custom_split(len(x))
    if numbers:
        lags = {"week": 7, "month": 30, "year": 365}
        print_measures("Exchange rate", x, names, names.index("OT"), lags)
        print_split_shift(x, names, borders)
        return
    idx = np.arange(len(x))
    target(
        "exchange-rate",
        [
            (
                "8 exchange rates, daily (row number: the copy's dates are invented)",
                idx,
                x[:, -1],
                30,
                "30 days",
            )
        ],
        "rate",
        borders,
        "Exchange rate: the target, OT, with TSLib's split",
    )
    features(
        "exchange-rate",
        [("", idx, x[:, :-1])],
        [f"column {c}" for c in names[:-1]],
        30,
        "30 days",
        borders,
        "Exchange rate: the 7 input columns, by row number, with TSLib's split",
    )


def psm(numbers: bool) -> None:
    names, tr = read_plain_csv("PSM/train.csv")
    _, te = read_plain_csv("PSM/test.csv")
    _, lab = read_plain_csv("PSM/test_label.csv")
    labels = lab[:, 1].astype(int)
    if not numbers:
        ad_features(
            "psm",
            tr[:, 1:],
            te[:, 1:],
            labels,
            names[1:],
            "PSM: the 25 server metrics, training file then test file, by minute",
        )
        return
    print_measures("PSM train", tr[:, 1:], names[1:], None)
    print_measures("PSM test", te[:, 1:], names[1:], None)
    print_labels("PSM test labels", labels)


def smd_outside(tr: np.ndarray, te: np.ndarray, lab: np.ndarray) -> float:
    """Share of normal test rows with a channel outside its training range."""
    out = (te > tr.max(axis=0)) | (te < tr.min(axis=0))
    return float(out[lab == 0].any(axis=1).mean())


def smd_machines() -> None:
    """Per machine: the anomalous share of the test file, and the share of normal
    test rows with a channel outside its training range."""
    anom, outside = [], []
    for m in SMD_MACHINES:
        tr, te, lab = smd_machine(m)
        anom.append(100 * lab.mean())
        outside.append(100 * smd_outside(tr, te, lab))
    names = [m.removeprefix("machine-") for m in SMD_MACHINES]
    fig, axes = plt.subplots(2, 1, figsize=(11, 5), sharex=True)
    for ax, values, color, label in [
        (axes[0], anom, RED, "anomalous points in the test file (%)"),
        (axes[1], outside, BLUE, "normal test rows outside\nthe training range (%)"),
    ]:
        ax.bar(names, values, color=color, alpha=0.75, width=0.7)
        ax.set_ylabel(label, fontsize=8)
        ax.tick_params(axis="both", labelsize=8)
    axes[1].set_xlabel("machine")
    fig.suptitle(
        "SMD: the 28 machines differ in how many anomalies they hold and in how far "
        "their normal behavior moves in test",
        x=0.01,
        ha="left",
        fontweight="bold",
        fontsize=10,
    )
    fig.tight_layout()
    save(fig, "smd", "machines")


def smd(numbers: bool) -> None:
    if not numbers:
        tr, te, lab = smd_machine(SMD_MACHINES[0])
        ad_features(
            "smd",
            tr,
            te,
            lab,
            [f"channel {j}" for j in range(tr.shape[1])],
            "SMD, machine 1-1: the 38 channels, training file then test file, by row",
        )
        smd_machines()
        return
    tr = np.load(fetch("SMD/SMD_train.npy")).astype(float)
    te = np.load(fetch("SMD/SMD_test.npy")).astype(float)
    lab = np.load(fetch("SMD/SMD_test_label.npy")).astype(int)
    names = [str(j) for j in range(tr.shape[1])]
    print_measures("SMD train (the copy: 28 machines concatenated)", tr, names, None)
    print_measures("SMD test (the copy)", te, names, None)
    print_labels("SMD test labels", lab)
    print("  | machine | train | test | anomalous % | normal test rows outside |")
    for m in SMD_MACHINES:
        mtr, mte, mlab = smd_machine(m)
        print(
            f"  | {m} | {len(mtr):,} | {len(mte):,} | {100 * mlab.mean():.2f} | "
            f"{100 * smd_outside(mtr, mte, mlab):.2f} |"
        )


def swat(numbers: bool) -> None:
    names, tr = read_plain_csv("SWaT/swat_train2.csv")
    _, te = read_plain_csv("SWaT/swat2.csv")
    if not numbers:
        ad_features(
            "swat",
            tr[:, :-1],
            te[:, :-1],
            te[:, -1].astype(int),
            names[:-1],
            "SWaT: the 51 sensors and actuators, training file then test file, "
            "by row number",
        )
        return
    print_measures("SWaT train", tr[:, :-1], names[:-1], None)
    print_measures("SWaT test", te[:, :-1], names[:-1], None)
    print_labels("SWaT train labels", tr[:, -1].astype(int))
    print_labels("SWaT test labels", te[:, -1].astype(int))


DATASETS = {
    "ett": ett,
    "weather": weather,
    "traffic": traffic,
    "exchange-rate": exchange_rate,
    "psm": psm,
    "smd": smd,
    "swat": swat,
}


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    numbers = "--numbers" in sys.argv[1:]
    unknown = [a for a in args if a not in DATASETS]
    if unknown:
        sys.exit(f"unknown dataset(s): {unknown}; choose from {list(DATASETS)}")
    for name in args or list(DATASETS):
        DATASETS[name](numbers)


if __name__ == "__main__":
    main()
